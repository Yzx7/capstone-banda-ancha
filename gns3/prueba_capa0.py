#!/usr/bin/env python3
"""Capa 0 - verificación: un nodo de cada plantilla en el plano de gestión.

    python prueba_capa0.py            # crea (o recrea) el proyecto Capa0-Prueba y lo arranca
    python prueba_capa0.py --borrar   # lo borra

Topología: Cloud-MGMT (br-mgmt de la GNS3 VM, 132.1.2.254) -- S-MGMT -- un nodo por plantilla.
"""
import os
import sys
import time

import requests

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import entorno  # noqa: E402

# URL del servidor GNS3: variable GNS3_API o privado/entorno.json
API = entorno.get("GNS3_API", "http://10.99.0.8/v2")
PROYECTO = "Capa0-Prueba"
GW = "132.1.2.254"


def j(r):
    r.raise_for_status()
    return r.json() if r.content else None


def plantilla(nombre):
    return next(t["template_id"] for t in j(requests.get(f"{API}/templates")) if t["name"] == nombre)


def nodo(pid, tpl, nombre, x, y):
    n = j(requests.post(f"{API}/projects/{pid}/templates/{plantilla(tpl)}",
                        json={"x": x, "y": y, "compute_id": "local"}))
    return j(requests.put(f"{API}/projects/{pid}/nodes/{n['node_id']}", json={"name": nombre}))


def enlace(pid, a, pa, b, pb):
    """pa/pb = (adapter, port)"""
    j(requests.post(f"{API}/projects/{pid}/links", json={"nodes": [
        {"node_id": a["node_id"], "adapter_number": pa[0], "port_number": pa[1]},
        {"node_id": b["node_id"], "adapter_number": pb[0], "port_number": pb[1]}]}))


def interfaces_docker(pid, n, ip):
    txt = (f"auto eth0\niface eth0 inet static\n\taddress {ip}\n\tnetmask 255.255.255.0\n"
           f"\tgateway {GW}\n\tup echo nameserver 1.1.1.1 > /etc/resolv.conf\n")
    j(requests.post(f"{API}/projects/{pid}/nodes/{n['node_id']}/files/etc/network/interfaces",
                    data=txt))


def borrar():
    for p in j(requests.get(f"{API}/projects")):
        if p["name"] == PROYECTO:
            requests.post(f"{API}/projects/{p['project_id']}/close")
            j(requests.delete(f"{API}/projects/{p['project_id']}"))
            print("borrado", p["project_id"])


def main():
    borrar()
    if "--borrar" in sys.argv:
        return
    # auto_close False: si no, GNS3 cierra el proyecto (y apaga los nodos) cuando se
    # desconecta su último cliente, p. ej. al cerrar la web-ui o la GUI.
    pid = j(requests.post(f"{API}/projects", json={"name": PROYECTO,
                                                   "auto_close": False}))["project_id"]
    print("proyecto", pid)

    cloud = j(requests.post(f"{API}/projects/{pid}/nodes", json={
        "name": "Cloud-MGMT", "node_type": "cloud", "compute_id": "local", "x": -60, "y": -260,
        "properties": {"ports_mapping": [{"interface": "br-mgmt", "name": "br-mgmt",
                                          "port_number": 0, "type": "ethernet"}]}}))
    smgmt = nodo(pid, "Ethernet switch", "S-MGMT", -30, -100)

    r = nodo(pid, "C7200-PE", "R-prueba", -420, 60)
    sw = nodo(pid, "IOSvL2", "sw-prueba", -260, 140)
    ovs = nodo(pid, "OpenvSwitch-Mgmt", "ovs-prueba", -100, 180)
    onos = nodo(pid, "ONOS-2.7.0", "ONOS-1", 60, 180)
    host = nodo(pid, "capstone-host", "host-prueba", 220, 140)
    nms = nodo(pid, "NMS-Ubuntu-22.04", "NMS", 360, 60)

    enlace(pid, cloud, (0, 0), smgmt, (0, 0))
    enlace(pid, r, (3, 0), smgmt, (0, 1))      # Gi3/0 = gestión
    enlace(pid, sw, (0, 0), smgmt, (0, 2))     # Gi0/0
    for i, n in enumerate((ovs, onos, host, nms), start=3):
        enlace(pid, n, (0, 0), smgmt, (0, i))  # eth0

    interfaces_docker(pid, ovs, "132.1.2.11")
    interfaces_docker(pid, onos, "132.1.2.1")
    interfaces_docker(pid, host, "132.1.2.50")

    # Router: startup-config escrito por la API (más fiable que write memory en Dynamips)
    cfg = ("hostname R-prueba\nno ip domain-lookup\n"
           "interface GigabitEthernet3/0\n ip address 132.1.2.21 255.255.255.0\n no shutdown\n"
           f"ip route 0.0.0.0 0.0.0.0 {GW}\nline con 0\n logging synchronous\nend\n")
    did = r["properties"]["dynamips_id"]
    j(requests.post(f"{API}/projects/{pid}/nodes/{r['node_id']}/files/configs/i{did}_startup-config.cfg",
                    data=cfg))

    j(requests.post(f"{API}/projects/{pid}/nodes/start"))
    time.sleep(5)
    for n in j(requests.get(f"{API}/projects/{pid}/nodes")):
        print(f"{n['name']:12} {n['node_type']:15} {n['status']:8} consola {n.get('console')}")


if __name__ == "__main__":
    main()
