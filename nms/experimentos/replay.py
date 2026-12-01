#!/usr/bin/env python3
"""E5: reproduce el detector sobre los flujos grabados y barre los umbrales.

    replay.py flujos.jsonl --desde T0 --hasta T1 --atacante 172.20.1.66 --ataque T_INI

Para cada combinación de N (umbral de conexiones lentas), D (edad mínima) y T
(intervalo de sondeo, simulado tomando 1 de cada k muestras de 5 s) reporta:
  - tiempo de detección del atacante desde T_INI (o «no detecta»);
  - orígenes legítimos que habrían sido bloqueados (falsos positivos) y el máximo
    de conexiones lentas que llegó a marcar cualquier origen legítimo.
Usa exactamente la misma función evaluar() que el servicio.
"""
import argparse
import csv
import itertools
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "detector"))
from detector import evaluar  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("archivo")
ap.add_argument("--desde", type=float, default=0)
ap.add_argument("--hasta", type=float, default=1e12)
ap.add_argument("--atacante", default="172.20.1.66")
ap.add_argument("--ataque", type=float, required=True, help="instante de inicio del ataque")
ap.add_argument("--csv", default="")
a = ap.parse_args()

ciclos = []
for linea in open(a.archivo):
    t, filas = json.loads(linea)
    if a.desde <= t <= a.hasta:
        ida = {tuple(f[:4]): (f[4], f[5]) for f in filas}
        vuelta = {tuple(f[:4]): f[6] for f in filas}
        ciclos.append((t, ida, vuelta))
print(f"{len(ciclos)} ciclos grabados ({ciclos[-1][0] - ciclos[0][0]:.0f} s)")

resultados = []
for N, D, k in itertools.product([10, 20, 40, 80, 150], [10, 20, 40], [1, 2, 6]):
    p = {"T": 5.0 * k, "VIVO": 25.0, "D": float(D), "R": 50.0, "RESP": 2000, "N": N}
    memoria, deteccion, fp, max_legit = {}, None, set(), 0
    for i, (t, ida, vuelta) in enumerate(ciclos):
        if i % k:
            continue
        lentos, _ = evaluar(memoria, ida, vuelta, t, p)
        for src, n in lentos.items():
            if src == a.atacante:
                if n >= N and deteccion is None and t >= a.ataque:
                    deteccion = t - a.ataque
            else:
                max_legit = max(max_legit, n)
                if n >= N:
                    fp.add(src)
    resultados.append({"N": N, "D": D, "T": 5 * k,
                       "deteccion_s": round(deteccion, 1) if deteccion is not None else "",
                       "falsos_positivos": " ".join(sorted(fp)), "max_lentos_legitimo": max_legit})

print(f"{'N':>4} {'D':>4} {'T':>4} {'detección':>11} {'máx legítimo':>13}  falsos positivos")
for r in resultados:
    det = f"{r['deteccion_s']} s" if r["deteccion_s"] != "" else "no detecta"
    print(f"{r['N']:>4} {r['D']:>4} {r['T']:>4} {det:>11} {r['max_lentos_legitimo']:>13}  "
          f"{r['falsos_positivos'] or '-'}")
if a.csv:
    with open(a.csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(resultados[0]))
        w.writeheader()
        w.writerows(resultados)
    print("CSV:", a.csv)
