#!/usr/bin/env python3
"""Genera dashboards/capstone.json (tablero «Capstone — Servicio y defensa SDN»).

    python gen_dashboard.py
"""
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
DS = {"type": "prometheus", "uid": "prom"}
_id = [0]


def panel(titulo, exprs, x, y, w=12, h=8, unidad="short", umbral=None, desc="", tipo="timeseries",
          max_=None, stack=False):
    _id[0] += 1
    p = {
        "id": _id[0], "type": tipo, "title": titulo, "description": desc, "datasource": DS,
        "gridPos": {"x": x, "y": y, "w": w, "h": h},
        "targets": [{"refId": chr(65 + i), "expr": e, "legendFormat": l, "datasource": DS}
                    for i, (e, l) in enumerate(exprs)],
        "fieldConfig": {"defaults": {"unit": unidad, "custom": {
            "lineWidth": 2, "fillOpacity": 10, "showPoints": "never",
            "stacking": {"mode": "normal" if stack else "none"}}}, "overrides": []},
        "options": {"legend": {"displayMode": "list", "placement": "bottom"},
                    "tooltip": {"mode": "multi"}},
    }
    if max_ is not None:
        p["fieldConfig"]["defaults"]["max"] = max_
    if umbral is not None:
        p["fieldConfig"]["defaults"]["thresholds"] = {"mode": "absolute", "steps": [
            {"color": "green", "value": None}, {"color": "red", "value": umbral}]}
        p["fieldConfig"]["defaults"]["custom"]["thresholdsStyle"] = {"mode": "line+area"}
    return p


def fila(titulo, y):
    _id[0] += 1
    return {"id": _id[0], "type": "row", "title": titulo, "collapsed": False,
            "gridPos": {"x": 0, "y": y, "w": 24, "h": 1}, "panels": []}


paneles = [
    fila("Servicio web (lo que sufre el ataque)", 0),
    panel("Workers de Apache ocupados (máx. 150)",
          [('apache_workers{state="busy"}', "{{servidor}}")], 0, 1, umbral=150, max_=160,
          desc="Slowloris ocupa todos los workers con peticiones que nunca terminan."),
    panel("Tiempo de respuesta visto por los abonados",
          [("capstone_usuario_tiempo_respuesta_segundos", "{{usuario}} → {{destino}}")], 12, 1,
          unidad="s", umbral=5, desc="Rol usuario/lento de capstone-host; timeout a los 10 s."),
    panel("Workers leyendo la petición (scoreboard «R»)",
          [('apache_scoreboard{state="read"}', "{{servidor}}")], 0, 9,
          desc="Conexiones atascadas en la lectura de cabeceras: la huella de Slowloris en el servidor."),
    panel("Caudal servido por Apache (monitor volumétrico)",
          [("rate(apache_sent_kilobytes_total[30s]) * 8", "{{servidor}}")], 12, 9, unidad="Kbits",
          desc="Un DoS lento casi no mueve tráfico: un monitor de caudal no lo ve."),
    panel("Disponibilidad desde el DC (blackbox, timeout 5 s)",
          [("probe_success", "{{servidor}}")], 0, 17, max_=1.1),
    panel("Peticiones fallidas de los abonados (por s)",
          [('sum by (usuario) (rate(capstone_usuario_peticiones_total{resultado!="ok"}[30s]))',
            "{{usuario}}")], 12, 17),
    fila("Detector SDN (flujos OpenFlow de ONOS)", 25),
    panel("Conexiones con firma low-and-slow por origen",
          [("detector_conexiones_lentas", "{{origen}}"), ("detector_umbral_n", "umbral N")],
          0, 26, desc="Vivas, más de D s, menos de R B/s y sin respuesta del servidor."),
    panel("Conexiones vivas hacia el servicio web por origen",
          [("detector_conexiones_vivas", "{{origen}}")], 12, 26),
    panel("Orígenes bloqueados por ACL en ONOS",
          [("detector_bloqueado", "{{origen}}")], 0, 34, max_=1.1),
    panel("Flujos web en ONOS y duración del ciclo del detector",
          [("detector_flujos_web", "flujos cliente→web"),
           ("detector_duracion_ciclo_segundos * 100", "ciclo (s × 100)")], 12, 34),
    fila("Núcleo IP/MPLS (SNMPv3)", 42),
    panel("Tráfico saliente por enlace del anillo",
          [('rate(ifHCOutOctets{job="snmp-nucleo",ifDescr=~"GigabitEthernet(1|2)/0"}[1m]) * 8',
            "{{router}} {{ifName}}")], 0, 43, unidad="bps",
          desc="PE-DC Gi2/0 y PE-Sur Gi1/0 son el tramo estrecho (shaping a 2 Mbit/s)."),
    panel("Estado de los enlaces del anillo (1 = up, 2 = down)",
          [('ifOperStatus{job="snmp-nucleo",ifDescr=~"GigabitEthernet(1|2)/0"}', "{{router}} {{ifName}}")],
          12, 43, max_=2.2),
    panel("Túneles RSVP-TE del video (1 = up, 2 = down)",
          [('ifOperStatus{job="snmp-nucleo",ifDescr=~"Tunnel[01]"}', "{{router}} {{ifDescr}}")],
          0, 51, max_=2.2),
    panel("Tráfico saliente por los túneles",
          [('rate(ifHCOutOctets{job="snmp-nucleo",ifDescr=~"Tunnel[01]"}[1m]) * 8', "{{router}} {{ifDescr}}")],
          12, 51, unidad="bps"),
]

dash = {
    "uid": "capstone", "title": "Capstone — Servicio y defensa SDN contra DoS lento",
    "tags": ["capstone"], "timezone": "browser", "refresh": "5s", "schemaVersion": 39,
    "time": {"from": "now-15m", "to": "now"}, "panels": paneles,
}
os.makedirs(os.path.join(AQUI, "dashboards"), exist_ok=True)
with open(os.path.join(AQUI, "dashboards", "capstone.json"), "w", encoding="utf-8") as f:
    json.dump(dash, f, ensure_ascii=False, indent=1)
print("dashboards/capstone.json:", len(paneles), "paneles")
