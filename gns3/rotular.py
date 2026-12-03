#!/usr/bin/env python3
"""Rotula «Capstone-Hibrida» al estilo de las topologías de Redes 2 (lienzo oscuro).

    python rotular.py          # borra TODOS los dibujos del proyecto y los redibuja

- Por enlace, al medio: el prefijo (cian) y el costo OSPF (rojo claro).
- Por interfaz, pegado al puerto: solo el host (.1, .2…), del color de su plano.
- Bajo cada equipo: dirección completa con máscara (hosts), Lo0 (routers), DPID (OVS).
- Zonas, título y leyenda en tonos claros. Todo horizontal.
Si la GUI tenía el proyecto abierto, hay que cerrarlo y reabrirlo para ver los cambios.
"""
import math
import re

import requests

from build_project import API, ZONAS, j, proyecto

# --- paleta para lienzo oscuro (tonos claros) -------------------------------
C_PREF = "#5BC8FF"     # prefijo de enlace y sufijo .x del plano de datos
C_LAN = "#4FC3F7"      # prefijo de una LAN de borde
C_HOST = "#A5D6A7"     # dirección completa de un host
C_GEST = "#DCE775"     # plano de gestión 132.1.2.0/24
C_OSPF = "#FF8A80"     # costo OSPF
C_LO = "#E0E0E0"       # loopback / router-id
C_DPID = "#CE93D8"     # datapath-id OpenFlow
C_TE = "#FFCC80"      # túneles RSVP-TE y restricciones de la Capa 2
C_L2 = "#EF9A9A"       # controles de Capa 2 de la zona Sur (Capa 3)
C_TIT = "#FFFFFF"
C_NOTA = "#BDBDBD"

# (A, B, prefijo, sufijo en A, sufijo en B, costo OSPF, plano)
ENLACES = [
    ("PE-Norte", "P1", "10.0.12.0/30", ".1", ".2", 10, "nucleo"),
    ("P1", "PE-DC", "10.0.23.0/30", ".1", ".2", 10, "nucleo"),
    ("PE-DC", "PE-Sur", "10.0.34.0/30", ".1", ".2", 5, "nucleo"),
    ("PE-Sur", "PE-Norte", "10.0.14.0/30", ".2", ".1", 5, "nucleo"),
    ("PE-Norte", "acc-N", "172.20.1.0/24", ".1", None, None, "lan"),
    ("PE-DC", "dc-1", "172.20.100.0/24", ".1", None, None, "lan"),
    ("PE-Sur", "sw-Sur", "172.20.2.0/24", ".1", None, None, "lan"),
    # gestión: sufijo en el extremo del equipo
    ("S-MGMT", "Cloud-MGMT", None, None, ".254", None, "gest"),
    ("S-MGMT", "ONOS", None, None, ".1", None, "gest"),
    ("S-MGMT", "NMS", None, None, ".5", None, "gest"),
    ("S-MGMT", "acc-N", None, None, ".11", None, "gest"),
    ("S-MGMT", "dc-1", None, None, ".12", None, "gest"),
    ("S-MGMT", "dc-2", None, None, ".13", None, "gest"),
    ("S-MGMT", "PE-Norte", None, None, ".21", None, "gest"),
    ("S-MGMT", "P1", None, None, ".22", None, "gest"),
    ("S-MGMT", "PE-DC", None, None, ".23", None, "gest"),
    ("S-MGMT", "PE-Sur", None, None, ".24", None, "gest"),
    ("S-MGMT", "sw-Sur", None, None, ".25", None, "gest"),
]

# líneas bajo cada equipo: (texto, color)
NODOS = {
    "PE-Norte": [("Lo0 10.255.255.1/32", C_LO)],
    "P1": [("Lo0 10.255.255.2/32", C_LO)],
    "PE-DC": [("Lo0 10.255.255.3/32", C_LO)],
    "PE-Sur": [("Lo0 10.255.255.4/32", C_LO)],
    "acc-N": [("of:…0a01", C_DPID)],
    "dc-1": [("of:…0dc1", C_DPID)],
    "dc-2": [("of:…0dc2", C_DPID)],
    "ONOS": [("132.1.2.1/24", C_GEST)],
    "NMS": [("eth0 132.1.2.5/24", C_GEST), ("eth1 172.20.100.5/24", C_HOST)],
    "S-MGMT": [("132.1.2.0/24", C_GEST)],
    "sw-Sur": [("VLAN 10 datos · VLAN 99 gestión (SVI .25)", C_GEST),
               ("DAI · BPDU Guard · Root Guard", C_L2), ("port-security · LLDP solo uplink", C_L2)],
    "usu-N1": [("172.20.1.11/24", C_HOST)], "usu-N2": [("172.20.1.12/24", C_HOST)],
    "vid-N": [("172.20.1.30/24", C_HOST)], "atk-N": [("172.20.1.66/24", C_HOST)],
    "web-1": [("172.20.100.10/24", C_HOST)], "web-2": [("172.20.100.11/24", C_HOST)],
    "srv-video": [("172.20.100.20/24", C_HOST)],
    "usu-S1": [("172.20.2.11/24", C_HOST)], "lento-S": [("172.20.2.12/24", C_HOST)],
    "atk-L2": [("172.20.2.66/24", C_HOST)],
}

# rótulos libres de la Capa 2: (nodo ancla o par de nodos, desplazamiento x, y, texto, color)
EXTRA = [
    ("P1", 0, 72, "Tunnel0/1 · RSVP-TE 1,5 Mbit/s", C_TE),
    ("P1", 0, 88, "(video, ruta explícita vía P1)", C_TE),
    (("PE-DC", "PE-Sur"), 70, 16, "2 Mbit/s (shaping)", C_TE),
    ("PE-Norte", -125, 64, "LDP + TE · MPLS en el anillo", C_TE),
]

# posición de la primera línea relativa al centro del nodo (por defecto: debajo)
POS = {"PE-Norte": (-125, 32), "PE-DC": (125, 32), "P1": (120, 0),
       "NMS": (100, -8), "ONOS": (-100, 0), "S-MGMT": (115, -24)}

TITULO = (-830, -760, [
    ("CAPSTONE — Red de banda ancha híbrida MPLS + SDN con defensa ante DoS lento", C_TIT, 16),
    ("Datos 172.20.0.0/16 por zona (gateway .1 = PE) · Núcleo /30 por enlace, Lo0 = router-id · "
     "Gestión 132.1.2.0/24 fuera de banda (gateway .254 = br-mgmt de la GNS3 VM)", C_NOTA, 11),
])
LEYENDA = [("prefijo / .host", C_PREF), ("LAN de borde", C_LAN), ("host/máscara", C_HOST),
           ("gestión", C_GEST), ("costo OSPF", C_OSPF), ("Lo0", C_LO), ("DPID OpenFlow", C_DPID), ("MPLS/TE", C_TE), ("controles L2", C_L2)]

ANCHO_CAR = 7.4      # px por carácter con TypeWriter 11 en negrita


def texto(pid, x, y, t, color, tam=11, centrado=True, z=5):
    w = int(len(t) * ANCHO_CAR * tam / 11) + 6
    h = int(tam * 1.6)
    if centrado:
        x, y = x - w / 2, y - h / 2
    t = t.replace("&", "&amp;").replace("<", "&lt;")
    svg = (f'<svg height="{h}" width="{w}"><text fill="{color}" fill-opacity="1.0" '
           f'font-family="TypeWriter" font-size="{tam}.0" font-weight="bold">{t}</text></svg>')
    j(requests.post(f"{API}/projects/{pid}/drawings",
                    json={"x": int(x), "y": int(y), "z": z, "svg": svg}))


def centro(n):
    return n["x"] + n["width"] / 2, n["y"] + n["height"] / 2


def main():
    pid = proyecto()
    for d in j(requests.get(f"{API}/projects/{pid}/drawings")):
        requests.delete(f"{API}/projects/{pid}/drawings/{d['drawing_id']}")
    ns = {n["name"]: n for n in j(requests.get(f"{API}/projects/{pid}/nodes"))}

    # zonas con borde y título claros
    for x, y, w, h, color, titulo in ZONAS:
        svg = (f'<svg width="{w}" height="{h}"><rect width="{w}" height="{h}" rx="18" '
               f'fill="{color}" fill-opacity="0.07" stroke="{color}" stroke-width="2" '
               f'stroke-dasharray="10 6"/></svg>')
        j(requests.post(f"{API}/projects/{pid}/drawings", json={"x": x, "y": y, "z": 0, "svg": svg}))
        texto(pid, x + 14, y + 8, titulo, color, tam=13, centrado=False, z=1)

    # título, nota y leyenda
    x0, y0, lineas = TITULO
    for i, (t, c, tam) in enumerate(lineas):
        texto(pid, x0, y0 + i * 26, t, c, tam=tam, centrado=False)
    x = x0
    for t, c in LEYENDA:
        texto(pid, x, y0 + 56, "■ " + t, c, centrado=False)
        x += int((len(t) + 4) * ANCHO_CAR)

    n_etq = 0
    for a, b, pref, sa, sb, costo, plano in ENLACES:
        (ax, ay), (bx, by) = centro(ns[a]), centro(ns[b])
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        px, py = -uy, ux                         # perpendicular
        if py < 0 or (abs(py) < 1e-6 and px < 0):  # que «arriba» sea siempre el mismo lado
            px, py = -px, -py
        mx, my = (ax + bx) / 2, (ay + by) / 2
        color_suf = C_GEST if plano == "gest" else C_PREF
        if pref:
            col = C_LAN if plano == "lan" else C_PREF
            texto(pid, mx - px * 13, my - py * 13, pref, col, tam=12 if plano == "lan" else 11)
            n_etq += 1
        if costo is not None:
            texto(pid, mx + px * 13, my + py * 13, f"OSPF {costo}", C_OSPF)
            n_etq += 1
        for nodo, suf, sentido in ((a, sa, 1), (b, sb, -1)):
            if not suf:
                continue
            cx, cy = centro(ns[nodo])
            r = max(ns[nodo]["width"], ns[nodo]["height"]) / 2 + 22
            texto(pid, cx + sentido * ux * r + px * 11, cy + sentido * uy * r + py * 11, suf, color_suf)
            n_etq += 1

    for nombre, lineas in NODOS.items():
        n = ns[nombre]
        cx, cy = centro(n)
        dx, dy = POS.get(nombre, (0, n["height"] / 2 + 12))
        for i, (t, c) in enumerate(lineas):
            texto(pid, cx + dx, cy + dy + i * 16, t, c)
            n_etq += 1

    for ancla, dx, dy, t, c in EXTRA:
        if isinstance(ancla, tuple):
            (ax, ay), (bx, by) = centro(ns[ancla[0]]), centro(ns[ancla[1]])
            cx, cy = (ax + bx) / 2, (ay + by) / 2
        else:
            cx, cy = centro(ns[ancla])
        texto(pid, cx + dx, cy + dy, t, c)
        n_etq += 1

    dib = j(requests.get(f"{API}/projects/{pid}/drawings"))
    malos = [d for d in dib if "<text" in d["svg"] and not re.search(r'fill="#[0-9A-Fa-f]{6}"', d["svg"])]
    print(f"{len(dib)} dibujos ({n_etq} rótulos de direcciones); con color inválido: {len(malos)}")


if __name__ == "__main__":
    main()
