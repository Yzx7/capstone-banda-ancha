#!/usr/bin/env python3
"""Construye el proyecto GNS3 «Capstone-Hibrida» (Capa 1: núcleo IP + SDN + zona Sur base).

    python build_project.py crear      # borra si existe y crea nodos, enlaces, configs y zonas
    python build_project.py arrancar   # abre el proyecto, arranca todo y reaplica sdn() a ONOS
    python build_project.py sdn        # configura los 3 OVS contra ONOS y el fwd de ONOS
    python build_project.py estado     # lista nodos, estado y consola
    python build_project.py capa2      # MPLS LDP + RSVP-TE + SNMPv3 en caliente + startup-config
    python build_project.py capa3      # sw-Sur endurecido (VLAN, DAI, BPDU Guard, port-security, LLDP)
    python build_project.py apagar     # verifica startup = running, apaga el NMS y cierra el proyecto

Qué persiste al apagar: startup-config de los routers (archivo del proyecto), conf.db de los
OVS (volumen del proyecto), disco del NMS. Qué NO: el estado de ONOS (sin volumen) → lo
reaplica `arrancar`; cambios en caliente en los hosts (p. ej. Timeout de Apache).

Corre desde la PC contra el servidor GNS3 remoto; los pasos dentro de contenedores
van por `ssh gns3-capstone docker exec ...`.
"""
import os
import json
import re
import subprocess
import sys
import time

import requests

sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import entorno  # noqa: E402

# URL del servidor GNS3: variable GNS3_API o privado/entorno.json
API = entorno.get("GNS3_API", "http://10.99.0.8/v2")
PROYECTO = "Capstone-Hibrida"
ONOS = "132.1.2.1"
ONOS_AUTH = ("onos", "rocks")

# ---------------------------------------------------------------- inventario

# nombre: (plantilla, x, y, extra)
NODOS = {
    # gestión
    "Cloud-MGMT": ("cloud", -60, -560, {}),
    "S-MGMT": ("Ethernet switch", -30, -450, {}),
    "ONOS": ("ONOS-2.7.0", -560, -470, {}),
    "NMS": ("NMS-Ubuntu-22.04", 720, -240, {}),
    # núcleo
    "PE-Norte": ("C7200-PE", -230, -40, {}),
    "P1": ("C7200-PE", -30, -250, {}),
    "PE-DC": ("C7200-PE", 180, -40, {}),
    "PE-Sur": ("C7200-PE", -30, 150, {}),
    # Norte (SDN)
    "acc-N": ("OpenvSwitch-Mgmt", -620, -70, {}),
    "usu-N1": ("capstone-host", -780, -270, {"ROL": "usuario"}),
    "usu-N2": ("capstone-host", -670, -270, {"ROL": "usuario"}),
    "vid-N": ("capstone-host", -560, -270, {"ROL": "video-cli"}),
    "atk-N": ("capstone-host", -450, -270, {"ROL": "atacante"}),
    # DC (SDN)
    "dc-1": ("OpenvSwitch-Mgmt", 590, -40, {}),
    "dc-2": ("OpenvSwitch-Mgmt", 590, 170, {}),
    "web-1": ("capstone-host", 460, -240, {"ROL": "web"}),
    "web-2": ("capstone-host", 590, -240, {"ROL": "web"}),
    "srv-video": ("capstone-host", 590, 320, {"ROL": "video-srv"}),
    # Sur (L2 legada; se endurece en la Capa 3)
    "sw-Sur": ("IOSvL2", -620, 210, {}),
    "usu-S1": ("capstone-host", -760, 380, {"ROL": "usuario"}),
    "lento-S": ("capstone-host", -620, 380, {"ROL": "lento"}),
    "atk-L2": ("capstone-host", -480, 380, {"ROL": "atacante-l2"}),
}

# (nodo, ip/máscara, gateway) del plano de datos y de gestión de los contenedores
IP_DOCKER = {
    "usu-N1": ("172.20.1.11/24", "172.20.1.1"), "usu-N2": ("172.20.1.12/24", "172.20.1.1"),
    "vid-N": ("172.20.1.30/24", "172.20.1.1"), "atk-N": ("172.20.1.66/24", "172.20.1.1"),
    "web-1": ("172.20.100.10/24", "172.20.100.1"), "web-2": ("172.20.100.11/24", "172.20.100.1"),
    "srv-video": ("172.20.100.20/24", "172.20.100.1"),
    "usu-S1": ("172.20.2.11/24", "172.20.2.1"), "lento-S": ("172.20.2.12/24", "172.20.2.1"),
    "atk-L2": ("172.20.2.66/24", "172.20.2.1"),
    # OVS y ONOS: eth0 = gestión
    "ONOS": ("132.1.2.1/24", "132.1.2.254"),
    "acc-N": ("132.1.2.11/24", "132.1.2.254"), "dc-1": ("132.1.2.12/24", "132.1.2.254"),
    "dc-2": ("132.1.2.13/24", "132.1.2.254"),
}

ENLACES = [
    # gestión fuera de banda
    ("S-MGMT", "Ethernet0", "Cloud-MGMT", "br-mgmt"),
    ("S-MGMT", "Ethernet1", "ONOS", "eth0"),
    ("S-MGMT", "Ethernet2", "NMS", "eth0"),
    ("S-MGMT", "Ethernet3", "acc-N", "eth0"),
    ("S-MGMT", "Ethernet4", "dc-1", "eth0"),
    ("S-MGMT", "Ethernet5", "dc-2", "eth0"),
    ("S-MGMT", "Ethernet6", "PE-Norte", "GigabitEthernet3/0"),
    ("S-MGMT", "Ethernet7", "P1", "GigabitEthernet3/0"),
    ("S-MGMT", "Ethernet8", "PE-DC", "GigabitEthernet3/0"),
    ("S-MGMT", "Ethernet9", "PE-Sur", "GigabitEthernet3/0"),
    ("S-MGMT", "Ethernet10", "sw-Sur", "Gi1/0"),
    # anillo del núcleo
    ("PE-Norte", "GigabitEthernet1/0", "P1", "GigabitEthernet1/0"),
    ("P1", "GigabitEthernet2/0", "PE-DC", "GigabitEthernet1/0"),
    ("PE-DC", "GigabitEthernet2/0", "PE-Sur", "GigabitEthernet1/0"),
    ("PE-Sur", "GigabitEthernet2/0", "PE-Norte", "GigabitEthernet2/0"),
    # Norte
    ("acc-N", "eth1", "PE-Norte", "GigabitEthernet0/0"),
    ("acc-N", "eth2", "usu-N1", "eth0"), ("acc-N", "eth3", "usu-N2", "eth0"),
    ("acc-N", "eth4", "vid-N", "eth0"), ("acc-N", "eth5", "atk-N", "eth0"),
    # DC
    ("dc-1", "eth1", "PE-DC", "GigabitEthernet0/0"),
    ("dc-1", "eth2", "web-1", "eth0"), ("dc-1", "eth3", "web-2", "eth0"),
    ("dc-1", "eth4", "NMS", "eth1"),
    ("dc-1", "eth5", "dc-2", "eth1"), ("dc-1", "eth6", "dc-2", "eth2"),
    ("dc-2", "eth3", "srv-video", "eth0"),
    # Sur
    ("sw-Sur", "Gi0/0", "PE-Sur", "GigabitEthernet0/0"),
    ("sw-Sur", "Gi0/1", "usu-S1", "eth0"), ("sw-Sur", "Gi0/2", "lento-S", "eth0"),
    ("sw-Sur", "Gi0/3", "atk-L2", "eth0"),
]

# routers: loopback, (if, ip, máscara) y redes OSPF
ROUTERS = {
    "PE-Norte": ("10.255.255.1", [("GigabitEthernet0/0", "172.20.1.1", "255.255.255.0"),
                                  ("GigabitEthernet1/0", "10.0.12.1", "255.255.255.252"),
                                  ("GigabitEthernet2/0", "10.0.14.1", "255.255.255.252"),
                                  ("GigabitEthernet3/0", "132.1.2.21", "255.255.255.0")]),
    "P1": ("10.255.255.2", [("GigabitEthernet1/0", "10.0.12.2", "255.255.255.252"),
                            ("GigabitEthernet2/0", "10.0.23.1", "255.255.255.252"),
                            ("GigabitEthernet3/0", "132.1.2.22", "255.255.255.0")]),
    "PE-DC": ("10.255.255.3", [("GigabitEthernet0/0", "172.20.100.1", "255.255.255.0"),
                               ("GigabitEthernet1/0", "10.0.23.2", "255.255.255.252"),
                               ("GigabitEthernet2/0", "10.0.34.1", "255.255.255.252"),
                               ("GigabitEthernet3/0", "132.1.2.23", "255.255.255.0")]),
    "PE-Sur": ("10.255.255.4", [("GigabitEthernet0/0", "172.20.2.1", "255.255.255.0"),
                                ("GigabitEthernet1/0", "10.0.34.2", "255.255.255.252"),
                                ("GigabitEthernet2/0", "10.0.14.2", "255.255.255.252"),
                                ("GigabitEthernet3/0", "132.1.2.24", "255.255.255.0")]),
}

# zonas dibujadas (x, y, ancho, alto, color, título)
# tonos claros: el lienzo de GNS3 de Gerson está en modo oscuro
ZONAS = [
    (-830, -600, 1810, 190, "#81C784", "PLANO DE GESTIÓN Y CONTROL (fuera de banda) · 132.1.2.0/24"),
    (-830, -390, 520, 420, "#64B5F6", "ZONA NORTE (SDN) · 172.20.1.0/24"),
    (-830, 60, 520, 440, "#B39DDB", "ZONA SUR (L2 legada) · 172.20.2.0/24"),
    (-290, -390, 640, 640, "#FFB74D", "NÚCLEO IP/MPLS · OSPF área 0"),
    (380, -390, 600, 890, "#64B5F6", "CENTRO DE DATOS (SDN) · 172.20.100.0/24"),
]


# ----------------------------------------------------------------- utilidades

def j(r):
    if not r.ok:
        raise RuntimeError(f"{r.status_code} {r.request.method} {r.url}: {r.text[:300]}")
    return r.json() if r.content else None


def proyecto(crear=False):
    for p in j(requests.get(f"{API}/projects")):
        if p["name"] == PROYECTO:
            return p["project_id"]
    if not crear:
        sys.exit("no existe el proyecto; corre: build_project.py crear")
    return None


def nodos(pid):
    return {n["name"]: n for n in j(requests.get(f"{API}/projects/{pid}/nodes"))}


def ssh(cmd):
    r = subprocess.run(["ssh", "gns3-capstone", cmd], capture_output=True, text=True)
    return "\n".join(l for l in (r.stdout + r.stderr).strip().splitlines() if not l.startswith("** "))


def config_router(nombre, lo, ifs):
    l = [f"hostname {nombre}", "no ip domain-lookup", "ip cef",
         "service timestamps log datetime msec", "!",
         "ip access-list extended PROTEGE-GESTION",
         " remark los abonados no llegan al plano de gestion",
         " deny   ip any 132.1.2.0 0.0.0.255", " permit ip any any", "!",
         "interface Loopback0", f" ip address {lo} 255.255.255.255", "!"]
    for nom, ip, m in ifs:
        l += [f"interface {nom}", f" ip address {ip} {m}"]
        if nom.endswith("3/0"):
            l += [" description GESTION fuera de banda (S-MGMT)"]
        elif nom.endswith("0/0"):
            l += [" description BORDE hacia la zona", " ip access-group PROTEGE-GESTION in"]
        else:
            l += [" description ANILLO del nucleo"]
        l += [" no shutdown", "!"]
    l += ["router ospf 1", f" router-id {lo}", f" network {lo} 0.0.0.0 area 0"]
    for nom, ip, m in ifs:
        if nom.endswith("3/0"):
            continue                      # la gestión no entra a OSPF
        wild = ".".join(str(255 - int(o)) for o in m.split("."))
        net = ".".join(str(int(a) & int(b)) for a, b in zip(ip.split("."), m.split(".")))
        l.append(f" network {net} {wild} area 0")
        if nom.endswith("0/0"):
            l.append(f" passive-interface {nom}")
    if CAPA >= 2:
        l += ["!"] + config_capa2(nombre)
    l += ["!", "line con 0", " exec-timeout 0 0", " logging synchronous", "!", "end", ""]
    return "\n".join(l)


# ------------------------------------------------------------------- Capa 2
CAPA = 2          # 1 = solo OSPF · 2 = + MPLS LDP, RSVP-TE y SNMPv3

# costo OSPF por interfaz del anillo: el IGP prefiere PE-Norte -> PE-Sur -> PE-DC (5+5)
# frente a la ruta por P1 (10+10). Así el tráfico normal (y el ataque) va por el tramo
# estrecho R3-R4, y la ruta por P1 queda libre para el túnel del video.
COSTOS = {("PE-Norte", "GigabitEthernet1/0"): 10, ("P1", "GigabitEthernet1/0"): 10,
          ("P1", "GigabitEthernet2/0"): 10, ("PE-DC", "GigabitEthernet1/0"): 10,
          ("PE-Norte", "GigabitEthernet2/0"): 5, ("PE-Sur", "GigabitEthernet2/0"): 5,
          ("PE-Sur", "GigabitEthernet1/0"): 5, ("PE-DC", "GigabitEthernet2/0"): 5}
# tramo estrecho PE-DC <-> PE-Sur: shaping a 2 Mbit/s en ambos sentidos
ESTRECHO = {("PE-DC", "GigabitEthernet2/0"), ("PE-Sur", "GigabitEthernet1/0")}
# túneles RSVP-TE del video: (interfaz, destino, saltos explícitos vía P1, /32 que lo usa)
TUNELES = {
    "PE-Norte": ("Tunnel0", "10.255.255.3", ["10.0.12.2", "10.0.23.2"], "172.20.100.20",
                 "VIDEO PE-Norte -> PE-DC (srv-video) via P1"),
    "PE-DC": ("Tunnel1", "10.255.255.1", ["10.0.23.1", "10.0.12.1"], "172.20.1.30",
              "VIDEO PE-DC -> PE-Norte (vid-N) via P1"),
}
SNMP_USER, SNMP_PASS = "nms", "Capstone2026!"
ENGINE = {"PE-Norte": 1, "P1": 2, "PE-DC": 3, "PE-Sur": 4}


def engine_id(nombre):
    return f"80000009030000000000010{ENGINE[nombre]}"


def config_capa2(nombre):
    lo, ifs = ROUTERS[nombre]
    l = ["mpls label protocol ldp", "mpls traffic-eng tunnels", "mpls ldp router-id Loopback0 force", "!",
         "policy-map ESTRECHO-2M", " class class-default", "  shape average 2000000", "!"]
    for nom, _, _ in ifs:
        if (nombre, nom) not in COSTOS:
            continue
        l += [f"interface {nom}", f" ip ospf cost {COSTOS[(nombre, nom)]}", " mpls ip",
              " mpls traffic-eng tunnels"]
        if (nombre, nom) in ESTRECHO:
            l += [" description ANILLO - TRAMO ESTRECHO 2 Mbit/s", " bandwidth 2000",
                  " ip rsvp bandwidth 2000 2000", " service-policy output ESTRECHO-2M"]
        else:
            l += [" ip rsvp bandwidth 100000 100000"]
        l += ["!"]
    l += ["router ospf 1", " mpls traffic-eng router-id Loopback0", " mpls traffic-eng area 0", "!"]
    if nombre in TUNELES:
        tun, dest, saltos, dst32, desc = TUNELES[nombre]
        l += ["ip explicit-path name VIA-P1 enable"] + [f" next-address {s}" for s in saltos] + ["!"]
        l += [f"interface {tun}", f" description {desc}", " ip unnumbered Loopback0",
              f" tunnel destination {dest}", " tunnel mode mpls traffic-eng",
              " tunnel mpls traffic-eng priority 1 1", " tunnel mpls traffic-eng bandwidth 1500",
              " tunnel mpls traffic-eng path-option 1 explicit name VIA-P1",
              " tunnel mpls traffic-eng path-option 2 dynamic", "!",
              f"ip route {dst32} 255.255.255.255 {tun}", "!"]
    l += ["access-list 99 permit 132.1.2.5",
          f"snmp-server engineID local {engine_id(nombre)}",
          "snmp-server group CAPSTONE v3 priv access 99",
          f"snmp-server user {SNMP_USER} CAPSTONE v3 auth sha {SNMP_PASS} priv aes 128 {SNMP_PASS}",
          "snmp-server ifindex persist", "snmp-server trap-source GigabitEthernet3/0",
          "snmp-server enable traps snmp linkdown linkup",
          f"snmp-server host 132.1.2.5 version 3 priv {SNMP_USER}"]
    return l


def capa2():
    """Aplica la Capa 2 en caliente por consola y reescribe el startup-config completo."""
    pid = proyecto()
    ns = nodos(pid)
    for nombre in ROUTERS:
        cmds = ["enable", "configure terminal", "no logging console"]
        cmds += [c for c in config_capa2(nombre) if c != "!"]
        cmds += ["logging console", "end", "write memory"]
        arg = " ".join("'" + c.replace("'", "") + "'" for c in cmds)
        out = ssh(f"consola {ns[nombre]['console']} {arg} --espera 0.7")
        errores = [x for x in out.splitlines() if "%" in x and "Invalid" in x or "% Incomplete" in x]
        print(f"{nombre}: {len(cmds)} comandos, errores: {errores or 'ninguno'}")
        lo, ifs = ROUTERS[nombre]
        did = ns[nombre]["properties"]["dynamips_id"]
        j(requests.post(f"{API}/projects/{pid}/nodes/{ns[nombre]['node_id']}/files/"
                        f"configs/i{did}_startup-config.cfg", data=config_router(nombre, lo, ifs)))


# ------------------------------------------------------------------- Capa 3
# sw-Sur (IOSvL2): zona L2 legada, endurecida y auditada. Tabla 3.4 del PLAN.
SUR_GW = ("172.20.2.1", "PE-Sur", "GigabitEthernet0/0")
SUR_ACCESO = {"GigabitEthernet0/1": "usu-S1", "GigabitEthernet0/2": "lento-S",
              "GigabitEthernet0/3": "atk-L2"}
SUR_MGMT = ("132.1.2.25", "255.255.255.0", "132.1.2.254")


def mac_cisco(mac):
    h = mac.replace(":", "").replace(".", "").lower()
    return f"{h[0:4]}.{h[4:8]}.{h[8:12]}"


def config_sw_sur(macs):
    """macs = {ip: mac} de los equipos legítimos de la VLAN 10 (ACL estática de DAI)."""
    ip_m, mask, gw = SUR_MGMT
    l = ["hostname sw-Sur", "no ip domain-lookup", "service timestamps log datetime msec",
         "vlan 10", " name SUR-DATOS", "vlan 99", " name GESTION", "exit",
         # STP: el switch es la raíz de todas sus VLAN
         "spanning-tree mode rapid-pvst", "spanning-tree vlan 1,10,99 priority 4096",
         # DAI con ACL estática: no hay DHCP, así que no hay tabla de snooping
         "arp access-list ARP-SUR"]
    l += [f" permit ip host {ip} mac host {mac_cisco(m)}" for ip, m in macs.items()]
    l += ["exit", "ip arp inspection vlan 10", "ip arp inspection filter ARP-SUR vlan 10 static",
          "ip arp inspection validate src-mac dst-mac ip",
          "errdisable recovery cause bpduguard", "errdisable recovery cause psecure-violation",
          "errdisable recovery cause arp-inspection", "errdisable recovery interval 30",
          "lldp run",
          "interface GigabitEthernet0/0", " description UPLINK a PE-Sur Gi0/0",
          " switchport mode access", " switchport access vlan 10", " switchport nonegotiate",
          " ip arp inspection trust", " spanning-tree guard root", " no shutdown"]
    for puerto, host in SUR_ACCESO.items():
        l += [f"interface {puerto}", f" description ACCESO {host}",
              " switchport mode access", " switchport access vlan 10", " switchport nonegotiate",
              " switchport port-security maximum 1", " switchport port-security mac-address sticky",
              " switchport port-security violation restrict", " switchport port-security",
              " spanning-tree portfast edge", " spanning-tree bpduguard enable",
              " no lldp transmit", " no lldp receive", " no cdp enable",
              " ip arp inspection limit rate 15",   # storm-control: IOSvL2 no lo emula
              " no shutdown"]
    l += ["interface GigabitEthernet1/0", " description GESTION fuera de banda (S-MGMT)",
          " switchport mode access", " switchport access vlan 99", " switchport nonegotiate",
          " no lldp transmit", " no lldp receive", " no cdp enable", " no shutdown",
          "interface range GigabitEthernet1/1 - 3", " description SIN USO",
          " switchport mode access", " switchport access vlan 999", " shutdown",
          "interface Vlan1", " shutdown",
          "interface Vlan99", " description GESTION", f" ip address {ip_m} {mask}", " no shutdown",
          "exit", f"ip default-gateway {gw}",
          "access-list 99 permit 132.1.2.5",
          "snmp-server engineID local 800000090300000000000105",
          "snmp-server group CAPSTONE v3 priv access 99",
          f"snmp-server user {SNMP_USER} CAPSTONE v3 auth sha {SNMP_PASS} priv aes 128 {SNMP_PASS}",
          "snmp-server ifindex persist", "snmp-server trap-source Vlan99",
          "snmp-server enable traps snmp linkdown linkup",
          # IOSvL2 no trae los traps port-security/errdisable: los eventos de BPDU Guard,
          # port-security y DAI llegan al NMS como traps de syslog (nivel warnings o más grave)
          "snmp-server enable traps bridge newroot topologychange",
          "snmp-server enable traps stpx root-inconsistency",
          "snmp-server enable traps syslog", "logging history warnings",
          f"snmp-server host 132.1.2.5 version 3 priv {SNMP_USER}",
          "line con 0", " exec-timeout 0 0", " logging synchronous"]
    return l


def macs_sur(ns):
    """IP -> MAC de los legítimos de la VLAN 10: hosts (propiedad fija del nodo Docker en
    GNS3) y el gateway (leída en vivo del router)."""
    macs = {}
    gw_ip, gw_router, gw_if = SUR_GW
    out = ssh(f"consola {ns[gw_router]['console']} 'enable' 'show interfaces {gw_if} | i bia' --espera 1.5")
    import re
    m = re.search(r"address is ([0-9a-f.]{14})", out)
    if not m:
        sys.exit(f"no pude leer la MAC de {gw_router} {gw_if}:\n{out}")
    macs[gw_ip] = m.group(1)
    for host in SUR_ACCESO.values():
        macs[IP_DOCKER[host][0].split("/")[0]] = ns[host]["properties"]["mac_address"]
    return macs


def capa3():
    """Endurece el sw-Sur en caliente por consola y lo guarda (write memory en su NVRAM)."""
    pid = proyecto()
    ns = nodos(pid)
    macs = macs_sur(ns)
    for ip, m in macs.items():
        print(f"  ARP-SUR {ip:13} {mac_cisco(m)}")
    cmds = ["", "enable", "configure terminal", "no logging console", "no snmp-server enable traps"]
    cmds += config_sw_sur(macs)
    cmds += ["logging console", "end", "write memory"]
    arg = " ".join("'" + c.replace("'", "") + "'" for c in cmds)
    out = ssh(f"consola {ns['sw-Sur']['console']} {arg} --espera 1")
    errores = [x for x in out.splitlines() if x.lstrip().startswith("%") and
               ("Invalid" in x or "Incomplete" in x or "not supported" in x or "Ambiguous" in x)]
    contexto = []
    lines = out.splitlines()
    for i, x in enumerate(lines):
        if x in errores:
            contexto.append(" | ".join(lines[max(0, i - 2):i + 1]))
    print(f"sw-Sur: {len(cmds)} comandos, errores: {len(errores)}")
    for c in contexto:
        print("   ", c)


def interfaces_docker(ip, gw):
    dir_, pref = ip.split("/")
    mask = ".".join(str((0xffffffff << (32 - int(pref)) >> s) & 255) for s in (24, 16, 8, 0))
    return (f"auto eth0\niface eth0 inet static\n\taddress {dir_}\n\tnetmask {mask}\n"
            f"\tgateway {gw}\n\tup echo nameserver 1.1.1.1 > /etc/resolv.conf\n")


# ------------------------------------------------------------------- comandos

def crear():
    viejo = proyecto(crear=True)
    if viejo:
        requests.post(f"{API}/projects/{viejo}/close")
        j(requests.delete(f"{API}/projects/{viejo}"))
        print("borrado el proyecto anterior")
    pid = j(requests.post(f"{API}/projects", json={
        "name": PROYECTO, "auto_close": False, "scene_width": 2000, "scene_height": 1300}))["project_id"]
    print("proyecto", pid)
    tpl = {t["name"]: t["template_id"] for t in j(requests.get(f"{API}/templates"))}

    # las zonas, el título y las direcciones las dibuja rotular.py al final

    for nombre, (plant, x, y, extra) in NODOS.items():
        if plant == "cloud":
            j(requests.post(f"{API}/projects/{pid}/nodes", json={
                "name": nombre, "node_type": "cloud", "compute_id": "local", "x": x, "y": y,
                "symbol": ":/symbols/classic/cloud.svg",
                "properties": {"ports_mapping": [{"interface": "br-mgmt", "name": "br-mgmt",
                                                  "port_number": 0, "type": "ethernet"}]}}))
            continue
        n = j(requests.post(f"{API}/projects/{pid}/templates/{tpl[plant]}",
                            json={"x": x, "y": y, "compute_id": "local"}))
        cambios = {"name": nombre}
        if plant == "Ethernet switch":       # 16 puertos de acceso en la VLAN 1
            cambios["properties"] = {"ports_mapping": [
                {"name": f"Ethernet{i}", "port_number": i, "type": "access", "vlan": 1,
                 "ethertype": ""} for i in range(16)]}
        if extra:                             # variables de entorno: ROL, etc.
            env = n["properties"].get("environment") or ""
            env = "\n".join([l for l in env.split("\n") if l and not l.startswith("ROL=")] +
                            [f"{k}={v}" for k, v in extra.items()])
            cambios["properties"] = {"environment": env}
        n = j(requests.put(f"{API}/projects/{pid}/nodes/{n['node_id']}", json=cambios))
        print(f"  + {nombre:10} {plant}")

    ns = nodos(pid)
    for a, pa, b, pb in ENLACES:
        def ext(nombre, puerto):
            p = next((p for p in ns[nombre]["ports"] if p["name"] == puerto), None)
            if not p:
                raise KeyError(f"{nombre} no tiene el puerto {puerto}: "
                               f"{[q['name'] for q in ns[nombre]['ports']]}")
            return {"node_id": ns[nombre]["node_id"], "adapter_number": p["adapter_number"],
                    "port_number": p["port_number"]}
        j(requests.post(f"{API}/projects/{pid}/links", json={"nodes": [ext(a, pa), ext(b, pb)]}))
    print(f"  {len(ENLACES)} enlaces")

    for nombre, (ip, gw) in IP_DOCKER.items():
        j(requests.post(f"{API}/projects/{pid}/nodes/{ns[nombre]['node_id']}/files/etc/network/interfaces",
                        data=interfaces_docker(ip, gw)))
    for nombre, (lo, ifs) in ROUTERS.items():
        did = ns[nombre]["properties"]["dynamips_id"]
        j(requests.post(f"{API}/projects/{pid}/nodes/{ns[nombre]['node_id']}/files/"
                        f"configs/i{did}_startup-config.cfg", data=config_router(nombre, lo, ifs)))
    print("  IPs de contenedores y startup-config de los 4 routers escritos")
    from rotular import main as rotular
    rotular()


def arrancar():
    pid = proyecto()
    requests.post(f"{API}/projects/{pid}/open", timeout=300)   # no falla si ya estaba abierto
    ns = nodos(pid)
    orden = ["S-MGMT", "Cloud-MGMT", "ONOS", "PE-Norte", "P1", "PE-DC", "PE-Sur", "sw-Sur",
             "acc-N", "dc-1", "dc-2", "NMS"]
    orden += [n for n in ns if n not in orden]
    for n in orden:
        j(requests.post(f"{API}/projects/{pid}/nodes/{ns[n]['node_id']}/start"))
        print("  start", n)
    # ONOS no tiene volumen: GNS3 recrea su contenedor al reabrir el proyecto y se pierde
    # la configuración de fwd. Se espera a que fwd esté activo y se reaplica sdn().
    print("  esperando a ONOS (fwd ACTIVE)...", end="", flush=True)
    for _ in range(60):
        if '"ACTIVE"' in ssh(f"curl -s -m 5 -u onos:rocks http://{ONOS}:8181/onos/v1/applications/"
                             "org.onosproject.fwd"):
            print(" listo")
            time.sleep(10)
            sdn()
            return
        print(".", end="", flush=True)
        time.sleep(10)
    print("\n  ONOS no respondió en 10 min: correr luego  build_project.py sdn")


def sdn():
    """OVS -> ONOS (OF1.3, fail-mode secure, DPID fijo) y fwd por conexión TCP."""
    pid = proyecto()
    dpid = {"acc-N": "0000000000000a01", "dc-1": "0000000000000dc1", "dc-2": "0000000000000dc2"}
    for n, d in dpid.items():
        c = f"GNS3.{n}.{pid}"
        print(n, ssh(f"docker exec {c} sh -c 'ovs-vsctl set bridge br0 protocols=OpenFlow13 "
                     f"other-config:datapath-id={d} && ovs-vsctl set-fail-mode br0 secure && "
                     f"ovs-vsctl set-controller br0 tcp:{ONOS}:6653 && ovs-vsctl get-controller br0'"))
    # fwd: un flujo por conexión (IP + puertos TCP/UDP) que dura 60 s sin tráfico,
    # más que el intervalo de cabeceras de Slowloris (10 s)
    cfg = {"matchIpv4Address": "true", "matchTcpUdpPorts": "true", "flowTimeout": "60"}
    print("fwd", ssh("curl -s -u onos:rocks -X POST -H 'Content-Type: application/json' "
                     f"-d '{json.dumps(cfg)}' "
                     f"http://{ONOS}:8181/onos/v1/configuration/org.onosproject.fwd.ReactiveForwarding "
                     "-w 'HTTP %{http_code}\n'"))


def estado():
    pid = proyecto()
    for n in sorted(nodos(pid).values(), key=lambda n: n["name"]):
        print(f"{n['name']:11} {n['node_type']:16} {n['status']:8} consola {n.get('console')}")


def apagar():
    """Apagado ordenado antes de apagar la GNS3 VM: verifica que el startup-config de cada
    router coincida con su running-config, apaga el NMS desde adentro (no a la fuerza),
    detiene los nodos y cierra el proyecto."""
    pid = proyecto()
    ns = nodos(pid)
    distintos = []
    ignorar = ("!", "Building", "Current configuration", "end", "ntp clock", "Last config")

    def lineas(t):
        return {l.rstrip() for l in t.splitlines()
                if l.strip() and not l.startswith(ignorar) and "#" not in l
                and not re.match(r"^\S+>", l)}          # eco del prompt en modo usuario

    for nombre in ROUTERS:
        n = ns[nombre]
        if n["status"] != "started":
            continue
        run = ssh(f"consola {n['console']} 'enable' 'terminal length 0' "
                  "'show running-config' --espera 3")
        # el archivo que GNS3 carga al arrancar el router
        guardado = requests.get(f"{API}/projects/{pid}/nodes/{n['node_id']}/files/configs/"
                                f"i{n['properties']['dynamips_id']}_startup-config.cfg").text
        falta = lineas(guardado) - lineas(run)
        sobra = lineas(run) - lineas(guardado)
        print(f"  {nombre}: startup vs running: faltan {len(falta)}, sobran {len(sobra)}")
        if falta or sobra:
            distintos.append((nombre, sorted(falta)[:10], sorted(sobra)[:10]))
    if distintos:
        for d in distintos:
            print("   ", d)
        sys.exit("hay cambios en caliente que no están en el startup-config: pasarlos a "
                 "config_router() (o volver a correr capa2) antes de apagar")
    if ns["NMS"]["status"] == "started":
        ssh("nms 'sudo poweroff'")
        for _ in range(36):
            if nodos(pid)["NMS"]["status"] != "started":
                break
            time.sleep(5)
    requests.post(f"{API}/projects/{pid}/nodes/stop", timeout=300)
    j(requests.post(f"{API}/projects/{pid}/close", timeout=120))
    print("  nodos detenidos y proyecto cerrado: ya se puede apagar la GNS3 VM")


if __name__ == "__main__":
    {"crear": crear, "arrancar": arrancar, "sdn": sdn, "estado": estado, "capa2": capa2,
     "capa3": capa3, "apagar": apagar}[sys.argv[1]]()
