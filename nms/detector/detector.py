#!/usr/bin/env python3
"""Detector y mitigador de DoS lentos (low-and-slow) sobre los flujos OpenFlow de ONOS.

Idea: con `fwd` configurado por conexión (IP + puertos), cada conexión TCP de un cliente
a un servidor web es un flujo con contadores propios. Un ataque tipo Slowloris abre
muchas conexiones que (a) viven mucho, (b) siguen vivas porque mandan una cabecera
cada pocos segundos, (c) llevan poquísimos bytes y (d) el servidor no les responde nada,
porque la petición nunca termina. Un usuario normal abre conexiones cortas; un usuario
con mala conexión (lento-S) tiene pocas conexiones largas pero SÍ recibe datos.

Ciclo (cada T s):
  1. GET /onos/v1/flows -> flujos cliente->servidor (TCP_DST = puerto web) y su
     flujo de vuelta (TCP_SRC = puerto web). Se deduplican entre switches.
  2. Un flujo está VIVO si sus bytes crecieron en los últimos VIVO s (un flujo de
     una conexión ya cerrada sigue en el switch hasta su idle timeout, pero quieto).
  3. Un flujo es LENTO si: vivo, su último incremento de bytes ocurrió con la
     conexión ya mayor de D s (sigue goteando datos), bytes/life < R B/s y la
     vuelta lleva < RESP bytes (el servidor nunca respondió).
  4. Origen con >= N flujos lentos -> POST /onos/v1/acl/rules {srcIp, DENY}.
     ONOS instala la regla de descarte en el switch de borde del atacante.
Métricas en :9101, cada decisión en eventos.jsonl y, si GRABAR está definido, cada
ciclo de flujos en ese archivo (para reproducir el barrido de umbrales: replay.py).

Variables de entorno (valores por defecto): ONOS=132.1.2.1 T=5 VIVO=25 D=20 R=50
RESP=2000 N=40 PUERTO=80 MODO=bloquear|observar BLANCA="ip1,ip2" GRABAR=

    detector.py                     # servicio
    detector.py --desbloquear IP    # borra la regla ACL de esa IP
    detector.py --estado            # lista reglas ACL activas
"""
import json
import os
import sys
import time

import requests

E = os.environ.get
ONOS = f"http://{E('ONOS', '132.1.2.1')}:8181/onos/v1"
AUTH = (E("ONOS_USER", "onos"), E("ONOS_PASS", "rocks"))
PARAMS = {"T": float(E("T", "5")), "VIVO": float(E("VIVO", "25")), "D": float(E("D", "20")),
          "R": float(E("R", "50")), "RESP": int(E("RESP", "2000")), "N": int(E("N", "40"))}
PUERTO = int(E("PUERTO", "80"))
MODO = E("MODO", "bloquear")
BLANCA = {ip for ip in E("BLANCA", "").split(",") if ip}
LOG = E("LOG", "/var/log/detector/eventos.jsonl")
GRABAR = E("GRABAR", "")


# ------------------------------------------------------------ lógica pura

def evaluar(memoria, ida, vuelta, ahora, p):
    """Un ciclo del detector. memoria: {clave: (bytes, t_cambio, edad_cambio)} (se
    actualiza). ida: {clave: (life, bytes)}, vuelta: {clave: bytes}.
    Devuelve (lentos, vivos) por origen."""
    lentos, vivos = {}, {}
    for k, (life, b) in ida.items():
        prev = memoria.get(k)
        if prev is None:
            # flujo nuevo: si ya era viejo al verlo por primera vez (arranque del
            # detector) no se sabe cuándo mandó su último byte -> no cuenta como vivo
            memoria[k] = (b, ahora, life) if life <= 2 * p["T"] else (b, float("-inf"), -1)
        elif b > prev[0]:
            memoria[k] = (b, ahora, life)    # bytes, instante y edad del último incremento
        _, t_cambio, edad_cambio = memoria[k]
        if ahora - t_cambio > p["VIVO"]:
            continue                         # cerrado o inactivo
        src = k[0]
        vivos[src] = vivos.get(src, 0) + 1
        # firma low-and-slow: SIGUE mandando bytes con la conexión ya vieja (>= D s),
        # a muy baja tasa y sin que el servidor le haya respondido nada
        if (edad_cambio >= p["D"] and b / max(life, 1) < p["R"]
                and vuelta.get(k, 0) < p["RESP"]):
            lentos[src] = lentos.get(src, 0) + 1
    for k in list(memoria):
        if k not in ida:
            del memoria[k]
    return lentos, vivos


def campos(flujo):
    c = {}
    for x in flujo["selector"]["criteria"]:
        if x["type"] in ("IPV4_SRC", "IPV4_DST"):
            c[x["type"]] = x["ip"].split("/")[0]
        elif x["type"] in ("TCP_SRC", "TCP_DST"):
            c[x["type"]] = x["tcpPort"]
    return c


def separar(flujos):
    """Flujos de ONOS -> ida {(src, dst, sport, dport): (life, bytes)}, vuelta {clave: bytes}.
    Deduplica la misma conexión vista en varios switches (se queda con el máximo)."""
    ida, vuelta = {}, {}
    for f in flujos:
        c = campos(f)
        if len(c) < 4:
            continue
        if c["TCP_DST"] == PUERTO:
            k = (c["IPV4_SRC"], c["IPV4_DST"], c["TCP_SRC"], c["TCP_DST"])
            viejo = ida.get(k, (0, 0))
            ida[k] = (max(viejo[0], f["life"]), max(viejo[1], f["bytes"]))
        elif c["TCP_SRC"] == PUERTO:          # vuelta: servidor -> cliente
            k = (c["IPV4_DST"], c["IPV4_SRC"], c["TCP_DST"], c["TCP_SRC"])
            vuelta[k] = max(vuelta.get(k, 0), f["bytes"])
    return ida, vuelta


# ------------------------------------------------------------ servicio

def evento(tipo, **datos):
    datos = {"t": round(time.time(), 3), "hora": time.strftime("%H:%M:%S"), "evento": tipo, **datos}
    print(json.dumps(datos), flush=True)
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a") as f:
        f.write(json.dumps(datos) + "\n")


def reglas_acl():
    return requests.get(f"{ONOS}/acl/rules", auth=AUTH, timeout=10).json().get("aclRules", [])


def bloquear(ip):
    return requests.post(f"{ONOS}/acl/rules", auth=AUTH, timeout=10,
                         json={"srcIp": f"{ip}/32", "action": "DENY"}).status_code


def desbloquear(ip):
    for regla in reglas_acl():
        if regla.get("srcIp") == f"{ip}/32":
            r = requests.delete(f"{ONOS}/acl/rules/{regla['id']}", auth=AUTH, timeout=10)
            print(f"regla {regla['id']} ({ip}) borrada: HTTP {r.status_code}")
            evento("desbloqueo", origen=ip)
            return
    print(f"no hay regla para {ip}")


def servicio():
    from prometheus_client import Counter, Gauge, start_http_server
    g_lentos = Gauge("detector_conexiones_lentas", "Flujos con la firma low-and-slow", ["origen"])
    g_vivos = Gauge("detector_conexiones_vivas", "Flujos vivos hacia el servicio web", ["origen"])
    g_bloq = Gauge("detector_bloqueado", "1 si el origen está bloqueado por ACL", ["origen"])
    c_bloq = Counter("detector_bloqueos", "Bloqueos aplicados")
    g_flujos = Gauge("detector_flujos_web", "Flujos cliente->servidor web vistos en ONOS")
    g_ciclo = Gauge("detector_duracion_ciclo_segundos", "Duración de la última consulta a ONOS")
    g_umbral = Gauge("detector_umbral_n", "Umbral N de flujos lentos para bloquear")
    g_modo = Gauge("detector_modo_bloquear", "1 = bloquea, 0 = solo observa")

    p, T, N = PARAMS, PARAMS["T"], PARAMS["N"]
    start_http_server(9101)
    g_umbral.set(N)
    g_modo.set(1 if MODO == "bloquear" else 0)
    evento("inicio", **p, modo=MODO, blanca=sorted(BLANCA))
    memoria, sospechosos, vistos = {}, set(), set()
    bloqueados = {r["srcIp"].split("/")[0] for r in reglas_acl() if r.get("srcIp")}
    grab = open(GRABAR, "a") if GRABAR else None
    while True:
        t0 = time.time()
        try:
            flujos = requests.get(f"{ONOS}/flows", auth=AUTH, timeout=10).json()["flows"]
        except requests.RequestException as e:
            evento("error_onos", detalle=str(e))
            time.sleep(T)
            continue
        ahora = time.time()
        ida, vuelta = separar(flujos)
        if grab:
            grab.write(json.dumps([round(ahora, 2), [[*k, l, b, vuelta.get(k, 0)]
                                                     for k, (l, b) in ida.items()]]) + "\n")
            grab.flush()
        lentos, vivos = evaluar(memoria, ida, vuelta, ahora, p)

        g_flujos.set(len(ida))
        vistos |= set(vivos) | set(lentos)
        for src in vistos:
            g_lentos.labels(src).set(lentos.get(src, 0))
            g_vivos.labels(src).set(vivos.get(src, 0))
            g_bloq.labels(src).set(1 if src in bloqueados and MODO == "bloquear" else 0)

        for src, n in lentos.items():
            if src not in sospechosos and src not in bloqueados:
                sospechosos.add(src)
                evento("sospecha", origen=src, lentos=n, vivos=vivos.get(src, 0))
            if n >= N and src not in bloqueados:
                if src in BLANCA:
                    evento("en_lista_blanca", origen=src, lentos=n)
                    continue
                bloqueados.add(src)
                if MODO == "bloquear":
                    code = bloquear(src)
                    c_bloq.inc()
                    evento("bloqueo", origen=src, lentos=n, vivos=vivos.get(src, 0), http=code)
                else:
                    evento("detectado_sin_bloqueo", origen=src, lentos=n, vivos=vivos.get(src, 0))
        # cada ~30 s: si alguien borró la regla a mano, el origen vuelve a vigilarse
        if MODO == "bloquear" and int(ahora) % 30 < T:
            vigentes = {r["srcIp"].split("/")[0] for r in reglas_acl() if r.get("srcIp")}
            for src in bloqueados - vigentes:
                bloqueados.discard(src)
                sospechosos.discard(src)
        g_ciclo.set(time.time() - t0)
        time.sleep(max(0, T - (time.time() - t0)))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--desbloquear":
        desbloquear(sys.argv[2])
    elif len(sys.argv) > 1 and sys.argv[1] == "--estado":
        print(json.dumps(reglas_acl(), indent=1))
    else:
        servicio()
