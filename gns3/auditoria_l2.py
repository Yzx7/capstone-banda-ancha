#!/usr/bin/env python3
"""Auditoría de Capa 2 de la zona Sur (Capa 3 del Capstone).

    python auditoria_l2.py base        # sw-Sur sin endurecer: los ataques deberían funcionar
    python auditoria_l2.py endurecido  # tras `build_project.py capa3`: los controles los frenan

Por cada ataque (A0–A4) lanzado desde atk-L2 toma evidencia antes / durante / después en el
sw-Sur, en la víctima (usu-S1) y en el gateway (PE-Sur), y decide si el ataque tuvo efecto.
Deja la tabla control → evidencia → resultado en ../resultados/auditoria_l2_<modo>.{json,md}
y la salida cruda de cada `show` en ../resultados/auditoria_l2_<modo>.log.

Orden: A0, A1, A3, A4 y al final A2 (BPDU Guard deja Gi0/3 en err-disable 30 s).
"""
import json
import os
import re
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import build_project as bp  # noqa: E402

MODO = sys.argv[1] if len(sys.argv) > 1 else "endurecido"
RES = os.path.join(AQUI, "..", "resultados")
PID = bp.proyecto()
NS = bp.nodos(PID)
LOG = []
VLAN = 10 if MODO == "endurecido" else 1


def c(nodo):
    return f"GNS3.{nodo}.{PID}"


def sw(*cmds, espera=1.5):
    arg = " ".join("'" + x + "'" for x in ("", "enable", "terminal length 0") + cmds)
    out = bp.ssh(f"consola {NS['sw-Sur']['console']} {arg} --espera {espera}")
    LOG.append(out)
    return out


def router(*cmds):
    arg = " ".join("'" + x + "'" for x in ("enable",) + cmds)
    out = bp.ssh(f"consola {NS['PE-Sur']['console']} {arg} --espera 1.5")
    LOG.append(out)
    return out


def dx(nodo, cmd, fondo=False):
    q = cmd.replace("'", "'\\''")
    out = bp.ssh(f"docker exec {'-d ' if fondo else ''}{c(nodo)} sh -c '{q}'")
    LOG.append(f"[{nodo}]$ {cmd}\n{out}")
    return out


def num(patron, texto, defecto=0):
    m = re.search(patron, texto)
    return int(m.group(1)) if m else defecto


def mac_de(ip, texto):
    m = re.search(re.escape(ip) + r"\s+\S+\s+([0-9a-f]{4}\.[0-9a-f]{4}\.[0-9a-f]{4})", texto)
    return m.group(1) if m else None


def neigh(nodo, ip):
    m = re.search(r"lladdr ([0-9a-f:]{17})", dx(nodo, f"ping -c1 -W1 {ip} >/dev/null; ip neigh show {ip}"))
    return bp.mac_cisco(m.group(1)) if m else None


def lanzar(ataque, extra, nombre):
    dx("atk-L2", f"ataque-l2 {ataque} {extra} > /tmp/{nombre}.log 2>&1", fondo=True)


def esperar_log(nombre, max_s=120):
    for _ in range(max_s // 2):
        out = dx("atk-L2", f"cat /tmp/{nombre}.log")
        if '"ataque"' in out:
            return json.loads(out.strip().splitlines()[-1])
        time.sleep(2)
    return {}


MAC_ATK = bp.mac_cisco(NS["atk-L2"]["properties"]["mac_address"])
MAC_V = bp.mac_cisco(NS["usu-S1"]["properties"]["mac_address"])
FILAS = []


def fila(id_, ataque, control, evidencia, efecto):
    ok = not efecto
    FILAS.append({"id": id_, "ataque": ataque, "control": control, "evidencia": evidencia,
                  "efecto": efecto, "resultado": "FRENADO" if ok else "VULNERABLE"})
    print(f"  {id_} {'FRENADO   ' if ok else 'VULNERABLE'} {evidencia}")


# --------------------------------------------------------------------- V0 / A0
def v0():
    out = dx("usu-S1", "curl -s -o /dev/null -m 10 -w '%{http_code} %{time_total}' http://172.20.100.10/; echo").strip()
    print(f"  V0 usu-S1 -> web-1: HTTP {out}")
    FILAS.append({"id": "V0", "ataque": "— (verificación)", "control": "conectividad del abonado",
                  "evidencia": f"usu-S1 → web-1 cruzando el núcleo: HTTP {out.split()[0] if out else '—'}",
                  "efecto": not out.startswith("200"),
                  "resultado": "OK" if out.startswith("200") else "FALLA"})


def a0():
    # el atacante se pone una IP del plano de gestión y prueba llegar a ONOS directo por L2
    dx("atk-L2", "ip addr add 132.1.2.250/24 dev eth0 2>/dev/null; true")
    out = dx("atk-L2", "curl -s -m 6 -o /dev/null -w '%{http_code}' -u onos:rocks "
                       "http://132.1.2.1:8181/onos/v1/devices; echo; ping -c2 -W1 132.1.2.1 | tail -2")
    dx("atk-L2", "ip addr del 132.1.2.250/24 dev eth0 2>/dev/null; true")
    codigo = out.strip().splitlines()[0] if out.strip() else "000"
    llega = codigo == "200" or " 0% packet loss" in out
    fila("A0", "Salto al plano de gestión (IP 132.1.2.250 en atk-L2 → API de ONOS)",
         "VLAN 10 (datos) separada de la VLAN 99 (gestión)",
         f"API REST de ONOS desde atk-L2: HTTP {codigo}", llega)


# ------------------------------------------------------------------------ A1
def a1():
    gw_real = bp.mac_cisco(bp.macs_sur(NS)["172.20.2.1"])
    antes = sw("show ip arp inspection statistics vlan 10")
    drop0 = num(r"\n\s*10\s+\d+\s+(\d+)", antes)
    lanzar("arp", "--segundos 16", "a1")
    time.sleep(8)
    gw_en_v = neigh("usu-S1", "172.20.2.1")
    v_en_gw = mac_de("172.20.2.11", router("show ip arp 172.20.2.11"))
    r = esperar_log("a1")
    desp = sw("show ip arp inspection statistics vlan 10", "show ip arp inspection log")
    drop1 = num(r"\n\s*10\s+\d+\s+(\d+)", desp)
    envenenado = gw_en_v == MAC_ATK or v_en_gw == MAC_ATK
    fila("A1", "ARP spoofing / MiTM (Scapy, %d respuestas falsas)" % r.get("tramas", 0),
         "Dynamic ARP Inspection + ACL ARP estática",
         f"usu-S1 ve al GW en {gw_en_v} (real {gw_real}); PE-Sur ve a usu-S1 en {v_en_gw}; "
         f"descartes DAI {drop0}→{drop1}", envenenado)
    # limpia cachés envenenadas para no arrastrar el efecto
    dx("usu-S1", "ip neigh flush 172.20.2.1")
    router("clear arp-cache")


# ------------------------------------------------------------------------ A3
def a3():
    lanzar("lldp", "--segundos 10", "a3")
    esperar_log("a3")
    out = sw("show lldp neighbors")
    falso = "CORE-FALSO" in out
    fila("A3", "Inyección LLDP (vecino falso «CORE-FALSO»)",
         "LLDP solo en el uplink (no lldp transmit/receive en acceso)",
         "show lldp neighbors " + ("muestra CORE-FALSO en Gi0/3" if falso else "sin vecino falso"),
         falso)


# ------------------------------------------------------------------------ A4
def a4():
    antes = sw("show mac address-table count", f"show port-security interface Gi0/3")
    m0 = sum(int(x) for x in re.findall(r"Dynamic Address Count\s*:\s*(\d+)", antes))
    v0_ = num(r"Security Violation Count\s*:\s*(\d+)", antes)
    lanzar("macflood", "--tramas 3000", "a4")
    r = esperar_log("a4", 180)
    desp = sw("show mac address-table count", "show port-security interface Gi0/3")
    m1 = sum(int(x) for x in re.findall(r"Dynamic Address Count\s*:\s*(\d+)", desp))
    v1 = num(r"Security Violation Count\s*:\s*(\d+)", desp)
    fila("A4", "MAC flooding (%d MAC de origen aleatorias)" % r.get("tramas", 0),
         "port-security (máx. 1 MAC sticky, violación restrict)",
         f"MAC dinámicas en la tabla {m0}→{m1}; violaciones de port-security {v0_}→{v1}",
         m1 - m0 > 100)


# ------------------------------------------------------------------------ A2
def a2():
    antes = sw(f"show spanning-tree vlan {VLAN} | include Root|Address|Priority")
    lanzar("bpdu", "--segundos 12", "a2")
    time.sleep(7)
    dur = sw(f"show spanning-tree vlan {VLAN}", "show interfaces status err-disabled")
    esperar_log("a2")
    raiz_atk = re.search(r"Root ID\s+Priority\s+0\b", dur) and MAC_ATK in dur.split("Bridge ID")[0]
    errdis = re.search(r"Gi0/3.*err-disabled", dur)
    fila("A2", "BPDU de prioridad 0 (root falso, script de la Tarea 03)",
         "BPDU Guard + PortFast en acceso; Root Guard en el uplink",
         ("el atacante quedó como raíz de STP" if raiz_atk else "la raíz sigue siendo sw-Sur")
         + ("; Gi0/3 en err-disabled (bpduguard)" if errdis else "; Gi0/3 sigue arriba"),
         bool(raiz_atk))
    if errdis:
        print("  esperando la recuperación automática de Gi0/3 (errdisable recovery 30 s)...")
        for _ in range(30):
            time.sleep(5)
            if "connected" in sw("show interfaces Gi0/3 status"):
                print("  Gi0/3 de nuevo arriba")
                FILAS[-1]["evidencia"] += "; se recupera solo a los ~30 s"
                break


def main():
    print(f"Auditoría L2 · modo {MODO} · VLAN de acceso {VLAN}")
    v0()
    a0()
    a1()
    a3()
    a4()
    a2()
    base = os.path.join(RES, f"auditoria_l2_{MODO}")
    json.dump({"modo": MODO, "fecha": time.strftime("%Y-%m-%d %H:%M"), "filas": FILAS},
              open(base + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write(f"# Auditoría L2 de la zona Sur — {MODO} ({time.strftime('%Y-%m-%d %H:%M')})\n\n")
        f.write("| # | Ataque | Control | Evidencia | Resultado |\n|---|---|---|---|---|\n")
        for r in FILAS:
            f.write(f"| {r['id']} | {r['ataque']} | {r['control']} | {r['evidencia']} | **{r['resultado']}** |\n")
    open(base + ".log", "w", encoding="utf-8").write("\n\n".join(LOG))
    print(f"→ {base}.md")


if __name__ == "__main__":
    main()
