#!/usr/bin/env python3
"""Crea (o recrea) las plantillas GNS3 del Capstone por la API REST del controlador.

    python3 crear_plantillas.py [http://127.0.0.1:80]

Se ejecuta dentro de la GNS3 VM (solo usa la librería estándar). Si una plantilla con
el mismo nombre ya existe, la borra y la vuelve a crear, así el resultado siempre
coincide con este archivo. Si el servidor tiene `auth = True`, toma el usuario y la
contraseña de las variables GNS3_USER y GNS3_PASS.
"""
import base64
import json
import os
import sys
import urllib.request

API = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:80") + "/v2"


def req(metodo, ruta, datos=None):
    cuerpo = json.dumps(datos).encode() if datos is not None else None
    r = urllib.request.Request(API + ruta, data=cuerpo, method=metodo,
                               headers={"Content-Type": "application/json"})
    if os.environ.get("GNS3_USER"):
        par = f"{os.environ['GNS3_USER']}:{os.environ.get('GNS3_PASS', '')}"
        r.add_header("Authorization", "Basic " + base64.b64encode(par.encode()).decode())
    with urllib.request.urlopen(r) as resp:
        txt = resp.read()
        return json.loads(txt) if txt else None


COMUN = {"compute_id": "local", "builtin": False}

PLANTILLAS = [
    # Núcleo MPLS: 4 routers. Gi0/0 = borde (IO-GE-E: la IO-FE pierde paquetes),
    # Gi1/0 y Gi2/0 = anillo, Gi3/0 = gestión fuera de banda.
    {"name": "C7200-PE", "template_type": "dynamips", "platform": "c7200",
     "image": "c7200-adventerprisek9-mz.124-24.T5.image", "npe": "npe-400", "midplane": "vxr",
     "ram": 256, "nvram": 512, "slot0": "C7200-IO-GE-E", "slot1": "PA-GE", "slot2": "PA-GE",
     "slot3": "PA-GE", "idlepc": "0x60210c60", "idlemax": 500, "idlesleep": 30,
     "mmap": True, "sparsemem": True, "exec_area": 64, "console_type": "telnet",
     "category": "router", "symbol": ":/symbols/router.svg", "default_name_format": "R{0}"},

    # Zona Sur: switch L2 legado que se audita.
    {"name": "IOSvL2", "template_type": "qemu", "platform": "x86_64",
     "hda_disk_image": "vios_l2-adventerprisek9-m.03.2017.qcow2", "hda_disk_interface": "virtio",
     "ram": 768, "cpus": 1, "adapters": 8, "adapter_type": "e1000",
     "port_name_format": "Gi{1}/{0}", "port_segment_size": 4,
     "options": "-machine type=pc-q35-4.2", "console_type": "telnet", "linked_clone": True,
     "on_close": "power_off", "category": "switch",
     "symbol": ":/symbols/classic/multilayer_switch.svg", "default_name_format": "sw-{0}"},

    # Dominio SDN: eth0 fuera del bridge OVS (gestión/OpenFlow), eth1..eth9 = datos.
    {"name": "OpenvSwitch-Mgmt", "template_type": "docker", "image": "gns3/openvswitch:latest",
     "adapters": 10, "environment": "MANAGEMENT_INTERFACE=1", "console_type": "telnet",
     "category": "switch", "symbol": ":/symbols/classic/multilayer_switch.svg",
     "default_name_format": "ovs-{0}"},

    # Controlador SDN.
    {"name": "ONOS-2.7.0", "template_type": "docker", "image": "onosproject/onos:2.7.0",
     "adapters": 1, "console_type": "telnet",
     "environment": "ONOS_APPS=gui,drivers,openflow,fwd,proxyarp,acl,hostprovider,lldpprovider\n"
                    "JAVA_OPTS=-Xms512m -Xmx2g",
     "category": "router", "symbol": ":/symbols/classic/server.svg",
     "default_name_format": "ONOS-{0}"},

    # Todos los hosts: el rol se fija con ROL=... en cada nodo.
    {"name": "capstone-host", "template_type": "docker", "image": "capstone-host:1.1",
     "adapters": 1, "environment": "ROL=usuario", "console_type": "telnet",
     "category": "guest", "symbol": ":/symbols/classic/computer.svg",
     "default_name_format": "host-{0}"},

    # NMS: Ubuntu 22.04 + Docker compose. ens3 = gestión, ens4 = datos (DC).
    {"name": "NMS-Ubuntu-22.04", "template_type": "qemu", "platform": "x86_64",
     "hda_disk_image": "ubuntu-22.04-server-cloudimg-amd64.img", "hda_disk_interface": "virtio",
     "cdrom_image": "seed-nms.iso", "ram": 2048, "cpus": 2, "adapters": 2,
     "adapter_type": "virtio-net-pci", "port_name_format": "eth{0}", "options": "-nographic",
     "console_type": "telnet", "linked_clone": True, "on_close": "power_off",
     "category": "guest", "symbol": ":/symbols/classic/server.svg",
     "default_name_format": "NMS"},
]


def main():
    existentes = {t["name"]: t["template_id"] for t in req("GET", "/templates")}
    for p in PLANTILLAS:
        if p["name"] in existentes:
            req("DELETE", f"/templates/{existentes[p['name']]}")
        t = req("POST", "/templates", {**COMUN, **p})
        print(f"{t['template_type']:8} {t['name']:18} {t['template_id']}")


if __name__ == "__main__":
    main()
