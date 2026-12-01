#!/usr/bin/env python3
"""Exportador mínimo de Apache mod_status para Prometheus (:9117).

Lee http://<servidor>/server-status?auto de cada servidor y publica, con la
etiqueta servidor=<nombre>:
  apache_up                      1 si respondió
  apache_workers{state}          busy | idle
  apache_scoreboard{state}       read (R), write (W), keepalive (K), waiting (_), ...
  apache_sent_kilobytes_total    Total kBytes
  apache_accesses_total          Total Accesses
Variable SERVIDORES="web-1=172.20.100.10,web-2=172.20.100.11".
"""
import os
import time

import requests
from prometheus_client import REGISTRY, start_http_server
from prometheus_client.core import CounterMetricFamily, GaugeMetricFamily

SERV = dict(s.split("=") for s in os.environ.get(
    "SERVIDORES", "web-1=172.20.100.10,web-2=172.20.100.11").split(","))
SCORE = {"_": "waiting", "S": "starting", "R": "read", "W": "write", "K": "keepalive",
         "D": "dns", "C": "closing", "L": "logging", "G": "graceful", "I": "idle_cleanup",
         ".": "open_slot"}


class Colector:
    def collect(self):
        up = GaugeMetricFamily("apache_up", "mod_status respondió", labels=["servidor"])
        wk = GaugeMetricFamily("apache_workers", "Workers por estado", labels=["servidor", "state"])
        sb = GaugeMetricFamily("apache_scoreboard", "Scoreboard por estado", labels=["servidor", "state"])
        kb = CounterMetricFamily("apache_sent_kilobytes", "kB enviados", labels=["servidor"])
        ac = CounterMetricFamily("apache_accesses", "Peticiones atendidas", labels=["servidor"])
        for nombre, ip in SERV.items():
            try:
                txt = requests.get(f"http://{ip}/server-status?auto", timeout=3).text
            except requests.RequestException:
                up.add_metric([nombre], 0)
                continue
            d = dict(l.split(": ", 1) for l in txt.splitlines() if ": " in l)
            up.add_metric([nombre], 1)
            wk.add_metric([nombre, "busy"], float(d.get("BusyWorkers", 0)))
            wk.add_metric([nombre, "idle"], float(d.get("IdleWorkers", 0)))
            tabla = d.get("Scoreboard", "")
            for c, estado in SCORE.items():
                sb.add_metric([nombre, estado], tabla.count(c))
            kb.add_metric([nombre], float(d.get("Total kBytes", 0)))
            ac.add_metric([nombre], float(d.get("Total Accesses", 0)))
        yield from (up, wk, sb, kb, ac)


if __name__ == "__main__":
    REGISTRY.register(Colector())
    start_http_server(9117)
    while True:
        time.sleep(3600)
