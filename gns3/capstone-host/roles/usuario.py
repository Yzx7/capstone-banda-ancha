#!/usr/bin/env python3
"""ROL=usuario: abonado que navega contra los servidores web del DC.

Cada 1-4 s pide la portada de un servidor al azar (timeout 10 s) y publica en
:9200/metrics lo que vive el usuario:
  capstone_usuario_tiempo_respuesta_segundos{destino}   última petición
  capstone_usuario_peticiones_total{destino,resultado}  ok | timeout | error
Variables: DESTINOS (ips separadas por coma), PAUSA_MIN, PAUSA_MAX.
También deja cada petición en /var/log/capstone/usuario.csv.
"""
import os
import random
import time

import requests
from prometheus_client import Counter, Gauge, start_http_server

DESTINOS = os.environ.get("DESTINOS", "172.20.100.10,172.20.100.11").split(",")
PMIN = float(os.environ.get("PAUSA_MIN", "1"))
PMAX = float(os.environ.get("PAUSA_MAX", "4"))

T = Gauge("capstone_usuario_tiempo_respuesta_segundos", "Tiempo de la última petición", ["destino"])
N = Counter("capstone_usuario_peticiones", "Peticiones hechas", ["destino", "resultado"])

os.makedirs("/var/log/capstone", exist_ok=True)
start_http_server(9200)
with open("/var/log/capstone/usuario.csv", "a", buffering=1) as log:
    while True:
        d = random.choice(DESTINOS)
        t0 = time.time()
        try:
            r = requests.get(f"http://{d}/", timeout=10)
            res = "ok" if r.ok else "error"
        except requests.Timeout:
            res = "timeout"
        except requests.RequestException:
            res = "error"
        dt = time.time() - t0
        T.labels(d).set(dt)
        N.labels(d, res).inc()
        log.write(f"{t0:.0f},{d},{res},{dt:.3f}\n")
        time.sleep(random.uniform(PMIN, PMAX))
