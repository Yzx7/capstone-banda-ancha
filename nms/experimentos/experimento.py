#!/usr/bin/env python3
"""Marcas de tiempo y resumen de los experimentos E1–E5 (corre en el NMS).

    experimento.py marca E2 ataque_ini        # guarda (t, E2, ataque_ini)
    experimento.py resumen E2                 # tabla por fase + E2.csv + eventos del detector

Fases: inicio -> [ataque_ini -> ataque_fin] -> fin. Sin ataque (E1) solo inicio/fin.
El CSV trae una fila cada 5 s con las series clave, para graficar en el informe.
"""
import csv
import json
import os
import statistics as st
import sys
import time

import requests

DIR = os.path.expanduser("~/experimentos")
MARCAS = os.path.join(DIR, "marcas.jsonl")
PROM = "http://localhost:9090/api/v1/query_range"
EVENTOS = "/var/log/detector/eventos.jsonl"

SERIES = {
    "workers_ocupados": ('apache_workers{state="busy"}', "servidor"),
    "workers_leyendo": ('apache_scoreboard{state="read"}', "servidor"),
    "kbit_servidos": ("rate(apache_sent_kilobytes_total[30s]) * 8", "servidor"),
    "disponible_dc": ("probe_success", "servidor"),
    "t_respuesta": ("max by (usuario) (capstone_usuario_tiempo_respuesta_segundos)", "usuario"),
    "fallos_15s": ('sum by (usuario) (increase(capstone_usuario_peticiones_total{resultado!="ok"}[15s]))',
                   "usuario"),
    "peticiones_15s": ("sum by (usuario) (increase(capstone_usuario_peticiones_total[15s]))", "usuario"),
    "lentos": ("detector_conexiones_lentas", "origen"),
    "bloqueado": ("detector_bloqueado", "origen"),
}


def marca(exp, ev):
    os.makedirs(DIR, exist_ok=True)
    with open(MARCAS, "a") as f:
        f.write(json.dumps({"t": time.time(), "exp": exp, "evento": ev}) + "\n")
    print(f"{time.strftime('%H:%M:%S')} {exp} {ev}")


def marcas(exp):
    m = {}
    for l in open(MARCAS):
        d = json.loads(l)
        if d["exp"] == exp:
            m[d["evento"]] = d["t"]         # la última marca gana (repeticiones)
    return m


def rango(expr, t0, t1):
    r = requests.get(PROM, params={"query": expr, "start": t0, "end": t1, "step": 5}).json()
    return r["data"]["result"]


def resumen(exp):
    m = marcas(exp)
    t0, t1 = m["inicio"], m["fin"]
    fases = [("antes", t0, m.get("ataque_ini", t1))]
    if "ataque_ini" in m:
        fases += [("ataque", m["ataque_ini"], m["ataque_fin"]), ("despues", m["ataque_fin"], t1)]
    filas = {}                              # t -> {columna: valor}
    print(f"\n=== {exp}  ({time.strftime('%H:%M:%S', time.localtime(t0))} → "
          f"{time.strftime('%H:%M:%S', time.localtime(t1))}, {t1 - t0:.0f} s) ===")
    print(f"{'serie':16} {'etiqueta':14} " + " ".join(f"{f:>22}" for f, _, _ in fases))
    for nombre, (expr, etq) in SERIES.items():
        for s in rango(expr, t0, t1):
            lab = s["metric"].get(etq, "-")
            pts = [(float(t), float(v)) for t, v in s["values"]]
            for t, v in pts:
                filas.setdefault(t, {})[f"{nombre}:{lab}"] = v
            celdas = []
            for _, a, b in fases:
                v = [x for t, x in pts if a <= t <= b]
                celdas.append(f"med {st.median(v):7.2f} máx {max(v):7.2f}" if v else " " * 22)
            print(f"{nombre:16} {lab:14} " + " ".join(f"{c:>22}" for c in celdas))
    cols = sorted({c for f in filas.values() for c in f})
    with open(os.path.join(DIR, f"{exp}.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t", "seg"] + cols)
        for t in sorted(filas):
            w.writerow([t, round(t - t0, 1)] + [filas[t].get(c, "") for c in cols])
    print("\nmarcas:", {k: f"+{v - t0:.0f}s" for k, v in sorted(m.items(), key=lambda x: x[1])})
    if os.path.exists(EVENTOS):
        print("eventos del detector:")
        for l in open(EVENTOS):
            d = json.loads(l)
            if t0 <= d["t"] <= t1 and d["evento"] != "inicio":
                rel = d["t"] - m.get("ataque_ini", t0)
                print(f"  +{rel:6.1f}s desde el inicio del ataque  {json.dumps(d)}")
    print(f"CSV: {os.path.join(DIR, exp + '.csv')} ({len(filas)} filas)")


if __name__ == "__main__":
    if sys.argv[1] == "marca":
        marca(sys.argv[2], sys.argv[3])
    else:
        resumen(sys.argv[2])
