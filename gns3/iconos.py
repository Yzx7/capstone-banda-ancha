#!/usr/bin/env python3
"""Íconos personalizados de «Capstone-Hibrida» (mismo estilo que la tarea de ONOS).

    python iconos.py            # reduce, sube y asigna los íconos; luego re-rotula
    python iconos.py --listar   # muestra qué ícono toca a cada nodo y cuáles faltan

Los originales (PNG grandes, fondo transparente) van en `iconos_originales/`; los prompts para
generar los que faltan, en `iconos_prompts.md`. Un nodo cuyo ícono aún no existe conserva el
genérico de GNS3. Cada ícono se reduce a la altura de `ALTO` (un PNG de 1024 px saldría gigante
en el lienzo), se sube al servidor como `cap_<nombre>.png` y se asigna manteniendo el centro del
nodo. Después corre `rotular.py`, que recoloca rótulos y dibujos según el tamaño nuevo.
Si la GUI tenía el proyecto abierto, cerrarlo y reabrirlo para ver los cambios.
"""
import io
import os
import subprocess
import sys

import requests
from PIL import Image, ImageFilter

from build_project import API, j, nodos, proyecto

AQUI = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(AQUI, "iconos_originales")

# archivo original → altura en el lienzo (px)
ALTO = {
    "ONOS_2.7.0.png": 72,
    "OPEN_VSWITCH.png": 40,
    "UBUNTU_20.04_SERVER.png": 62,
    "ROUTER_C7200.png": 52,
    "SWITCH_IOSVL2.png": 40,
    "NMS_UBUNTU_22.04.png": 72,
    "SERVIDOR_WEB_APACHE.png": 72,
    "SERVIDOR_VIDEO.png": 72,
    "ATACANTE_SLOWLORIS.png": 62,
    "ATACANTE_L2.png": 62,
    "USUARIO_LENTO.png": 62,
    "CLIENTE_VIDEO.png": 62,
}

# nodo → (ícono preferido, respaldo mientras el preferido no exista)
# Los routers del núcleo se quedan con el ícono por defecto de GNS3 (decisión de Gerson, 2026-12-08).
NODO = {
    "ONOS": ("ONOS_2.7.0.png", None),
    "acc-N": ("OPEN_VSWITCH.png", None),
    "dc-1": ("OPEN_VSWITCH.png", None),
    "dc-2": ("OPEN_VSWITCH.png", None),
    "sw-Sur": ("SWITCH_IOSVL2.png", None),
    "NMS": ("NMS_UBUNTU_22.04.png", None),
    "usu-N1": ("UBUNTU_20.04_SERVER.png", None),
    "usu-N2": ("UBUNTU_20.04_SERVER.png", None),
    "vid-N": ("CLIENTE_VIDEO.png", "UBUNTU_20.04_SERVER.png"),
    "usu-S1": ("UBUNTU_20.04_SERVER.png", None),
    "lento-S": ("USUARIO_LENTO.png", "UBUNTU_20.04_SERVER.png"),
    "atk-N": ("ATACANTE_SLOWLORIS.png", "UBUNTU_20.04_SERVER.png"),
    "atk-L2": ("ATACANTE_L2.png", "UBUNTU_20.04_SERVER.png"),
    "web-1": ("SERVIDOR_WEB_APACHE.png", "UBUNTU_20.04_SERVER.png"),
    "web-2": ("SERVIDOR_WEB_APACHE.png", "UBUNTU_20.04_SERVER.png"),
    "srv-video": ("SERVIDOR_VIDEO.png", "UBUNTU_20.04_SERVER.png"),
}


def elegir(nombre):
    pref, resp = NODO[nombre]
    for f in (pref, resp):
        if f and os.path.exists(os.path.join(ORIG, f)):
            return f
    return None


def subir(f):
    """Reduce el original a ALTO[f] px de alto, recorta el margen transparente y lo sube."""
    im = Image.open(os.path.join(ORIG, f)).convert("RGBA")
    # la erosión borra los puntitos sueltos del fondo (p. ej. el ícono de ONOS) antes de medir
    mascara = im.getchannel("A").point(lambda a: 255 if a > 64 else 0)
    caja = mascara.filter(ImageFilter.MinFilter(9)).getbbox()
    if caja:
        im = im.crop(caja)
    alto = ALTO.get(f, 64)
    im = im.resize((max(1, round(im.width * alto / im.height)), alto), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    sid = "cap_" + f
    j(requests.post(f"{API}/symbols/{sid}/raw", data=buf.getvalue()))
    return sid, im.size


def main():
    pid = proyecto()
    ns = nodos(pid)
    if "--listar" in sys.argv:
        for nombre in NODO:
            pref = NODO[nombre][0]
            usa = elegir(nombre) or "(genérico de GNS3)"
            falta = "" if usa == pref else f"   ← falta {pref}"
            print(f"{nombre:10} {usa}{falta}")
        return
    subidos = {}
    for nombre, n in ns.items():
        if nombre not in NODO:
            continue
        f = elegir(nombre)
        if not f:
            continue
        if f not in subidos:
            subidos[f] = subir(f)
            print(f"subido {subidos[f][0]} {subidos[f][1][0]}x{subidos[f][1][1]}")
        sid, (w, h) = subidos[f]
        cx, cy = n["x"] + n["width"] / 2, n["y"] + n["height"] / 2
        # nombre centrado sobre el ícono (≈ 7 px por carácter con la fuente por defecto)
        label = dict(n["label"], x=round(w / 2 - len(nombre) * 3.5), y=-22)
        j(requests.put(f"{API}/projects/{pid}/nodes/{n['node_id']}",
                       json={"symbol": sid, "x": round(cx - w / 2), "y": round(cy - h / 2),
                             "label": label}))
        print(f"  {nombre:10} → {sid}")
    subprocess.run([sys.executable, os.path.join(AQUI, "rotular.py")], check=True)


if __name__ == "__main__":
    main()
