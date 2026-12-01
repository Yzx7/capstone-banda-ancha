#!/usr/bin/env python3
"""Gráficas de los experimentos (PNG para el informe): python graficas.py

  fig_e2_e4_e4b.png   impacto y recuperación: sin defensa vs detector (Timeout 60 / 20)
  fig_detector_e2.png señal del detector: atacante vs legítimos vs umbral
Eje x: segundos desde el inicio del ataque. Franja gris = ataque en curso.
"""
import csv
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, "..", "informe_instalacion", "capturas_raw")

# paleta categórica de referencia (dataviz), en orden fijo; textos en tintas neutras
AZUL, NARANJA, AQUA, AMARILLO = "#257de0", "#f47230", "#00b894", "#f2a600"
TXT, TXT2, GRILLA, FRANJA = "#191919", "#666666", "#e6e6e6", "#efefef"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#bdbdbd",
    "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2,
    "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlecolor": TXT,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRILLA, "grid.linewidth": 0.8, "legend.frameon": False,
    "lines.linewidth": 2,
})


def marcas():
    m = {}
    for l in open(os.path.join(AQUI, "marcas.jsonl")):
        d = json.loads(l)
        m.setdefault(d["exp"], {})[d["evento"]] = d["t"]
    return m


def eventos():
    return [json.loads(l) for l in open(os.path.join(AQUI, "eventos.jsonl"))]


def serie(exp, col, t_ataque):
    xs, ys = [], []
    for f in csv.DictReader(open(os.path.join(AQUI, f"{exp}.csv"))):
        if f.get(col, "") != "":
            xs.append(float(f["t"]) - t_ataque)
            ys.append(float(f[col]))
    return xs, ys


def peor(exp, cols, t_ataque):
    """máximo, en cada instante, entre varias columnas."""
    xs, ys = [], []
    for f in csv.DictReader(open(os.path.join(AQUI, f"{exp}.csv"))):
        v = [float(f[c]) for c in cols if f.get(c, "") != ""]
        if v:
            xs.append(float(f["t"]) - t_ataque)
            ys.append(max(v))
    return xs, ys


def ss(exp, t_ataque):
    xs, ys = [], []
    for l in open(os.path.join(AQUI, f"{exp}_ss.csv")):
        t, n = l.strip().split(",")
        if n:
            xs.append(float(t) - t_ataque)
            ys.append(int(n))
    return xs, ys


def bloqueo(exp_m):
    for e in eventos():
        if e["evento"] == "bloqueo" and exp_m["ataque_ini"] <= e["t"] <= exp_m["fin"]:
            return e["t"] - exp_m["ataque_ini"]
    return None


def adornar(ax, m, tb):
    ax.axvspan(0, m["ataque_fin"] - m["ataque_ini"], color=FRANJA, zorder=0)
    if tb is not None:
        ax.axvline(tb, color=TXT, lw=1, ls="--", zorder=3)
    ax.set_xlim(-60, m["fin"] - m["ataque_ini"])


def fig_impacto():
    M = marcas()
    exps = [("E2", "E2: sin defensa"), ("E4", "E4: detector + Timeout 60 s"),
            ("E4b", "E4b: detector + Timeout 20 s")]
    fig, axs = plt.subplots(2, 3, figsize=(11, 5.6), sharex="col", sharey="row")
    for j, (e, titulo) in enumerate(exps):
        m = M[e]
        t0 = m["ataque_ini"]
        tb = bloqueo(m)
        ax = axs[0][j]
        x, y = peor(e, ["t_respuesta:usu-N1", "t_respuesta:usu-N2", "t_respuesta:usu-S1"], t0)
        ax.plot(x, y, color=AZUL, label="peor abonado (usu-N1/N2/S1)")
        x, y = serie(e, "t_respuesta:lento-S", t0)
        ax.plot(x, y, color=NARANJA, label="lento-S (enlace malo)")
        ax.set_title(titulo, loc="left")
        adornar(ax, m, tb)
        if tb is not None:
            ax.annotate(f"bloqueo +{tb:.0f} s", (tb, 11.2), xytext=(4, 0), textcoords="offset points",
                        fontsize=8, color=TXT, va="center")
        ax.set_ylim(0, 12)
        ax = axs[1][j]
        x, y = ss(e, t0)
        ax.plot(x, y, color=AQUA, label="conexiones TCP abiertas en web-1:80")
        ax.axhline(150, color=TXT2, lw=1, ls=":")
        ax.text(m["fin"] - m["ataque_ini"] - 5, 156, "150 workers", ha="right", fontsize=8, color=TXT2)
        adornar(ax, m, tb)
        ax.set_xlabel("s desde el inicio del ataque")
        ax.set_ylim(0, 450)
    axs[0][0].set_ylabel("tiempo de respuesta (s)")
    axs[1][0].set_ylabel("conexiones")
    h1, l1 = axs[0][0].get_legend_handles_labels()
    h2, l2 = axs[1][0].get_legend_handles_labels()
    fig.legend(h1 + h2, l1 + l2, loc="lower center", ncol=3, fontsize=8.5)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(os.path.join(OUT, "41_grafica_impacto_e2_e4_e4b.png"), dpi=170)


def fig_detector():
    M = marcas()["E2"]
    t0 = M["ataque_ini"]
    filas = list(csv.DictReader(open(os.path.join(AQUI, "E2.csv"))))
    cols = [c for c in filas[0] if c.startswith("lentos:")]
    x, atk, leg = [], [], []
    for f in filas:
        x.append(float(f["t"]) - t0)
        atk.append(float(f.get("lentos:172.20.1.66") or 0))
        leg.append(max([float(f[c]) for c in cols if c != "lentos:172.20.1.66" and f[c] != ""] or [0]))
    det = next(e["t"] - t0 for e in eventos()
               if e["evento"] == "detectado_sin_bloqueo" and M["ataque_ini"] <= e["t"] <= M["fin"])
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.axvspan(0, M["ataque_fin"] - t0, color=FRANJA, zorder=0)
    ax.plot(x, atk, color=NARANJA, label="atk-N (172.20.1.66)")
    ax.plot(x, leg, color=AZUL, label="máximo entre los orígenes legítimos")
    for n, estilo in ((40, ":"), (80, "--")):
        ax.axhline(n, color=TXT2, lw=1, ls=estilo)
        ax.text(M["fin"] - t0 - 4, n + 6, f"N = {n}", ha="right", fontsize=8, color=TXT2)
    ax.axvline(det, color=TXT, lw=1, ls="--")
    ax.annotate(f"detectado a los {det:.0f} s", (det, 300), xytext=(5, 0),
                textcoords="offset points", fontsize=8, color=TXT)
    ax.set_xlim(-60, M["fin"] - t0)
    ax.set_xlabel("s desde el inicio del ataque")
    ax.set_ylabel("conexiones low-and-slow")
    ax.set_title("E2/E3: señal del detector (modo observar)", loc="left")
    ax.legend(loc="center right", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "42_grafica_detector_e2.png"), dpi=170)


if __name__ == "__main__":
    fig_impacto()
    fig_detector()
    print("gráficas en", os.path.normpath(OUT))
