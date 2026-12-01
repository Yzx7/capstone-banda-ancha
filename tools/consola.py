#!/usr/bin/env python3
"""Envía comandos a la consola telnet de un nodo GNS3 e imprime la transcripción.

    python3 consola.py PUERTO "comando 1" "comando 2" ... [--espera 2] [--host 127.0.0.1]

Se ejecuta dentro de la GNS3 VM. Tras cada comando espera a que la consola deje de
escribir (`--espera` segundos sin datos nuevos, máximo 60 s por comando).
"""
import argparse
import re
import socket
import time

IAC = re.compile(rb"\xff[\xfb-\xfe].|\xff[\xf0-\xfa]")


def leer(s, quieto):
    datos, ultimo, inicio = b"", time.time(), time.time()
    s.settimeout(0.3)
    while time.time() - ultimo < quieto and time.time() - inicio < 60:
        try:
            b = s.recv(65536)
            if not b:
                break
            datos += b
            ultimo = time.time()
        except socket.timeout:
            pass
    return IAC.sub(b"", datos).decode("utf-8", "replace").replace("\r", "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("puerto", type=int)
    ap.add_argument("cmds", nargs="*")
    ap.add_argument("--espera", type=float, default=2.0)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--previo", action="store_true", help="mostrar lo que ya había en pantalla")
    a = ap.parse_args()
    s = socket.create_connection((a.host, a.puerto), timeout=5)
    basura = leer(s, 1.5)           # scrollback / negociación
    s.sendall(b"\r")
    salida = (basura if a.previo else "") + leer(s, a.espera)
    out = [salida.split("\n")[-1]]  # deja solo el prompt actual
    for c in a.cmds:
        s.sendall(c.encode() + b"\r")
        out.append(leer(s, a.espera))
    s.close()
    print("".join(out).rstrip())


if __name__ == "__main__":
    main()
