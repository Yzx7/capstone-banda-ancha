#!/usr/bin/env python3
"""Ejecuta comandos por SSH y guarda una captura tipo terminal con la salida REAL.

    python term.py NN_nombre HOST "cmd1" ["cmd2" ...] [--prompt 'gns3@gns3vm:~$'] [--cols 110]
                   [--max-lineas 60] [--solo-render]

- Cada comando se ejecuta por separado (`ssh HOST cmd`) y se dibuja como
  `prompt cmd` + su salida, igual que se vería en una consola.
- Deja en ../informe_instalacion/capturas_raw/:  NN_nombre.png  y  NN_nombre.txt (crudo).
- `--solo-render` vuelve a dibujar el PNG desde el .txt (para retocar estilo sin
  volver a ejecutar nada).
"""
import argparse
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(AQUI, "..", "informe_instalacion", "capturas_raw")
RUIDO_SSH = re.compile(r"^\*\* (WARNING: connection is not using a post-quantum|This session may be vulnerable|The server may need to be upgraded).*\n?", re.M)
SEP = "\n\x00CMD\x00 "
ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07|\r")

FONDO = (48, 10, 36)          # aubergine de la terminal de Ubuntu
TEXTO = (238, 238, 236)
VERDE = (138, 226, 52)
AZUL = (114, 159, 207)
BARRA = (44, 44, 44)
TITULO = (220, 220, 220)

PROMPTS = {
    "gns3-capstone": "gns3@gns3vm:~$",
    "proxmox": "root@proxmox:~#",
}


def fuente(tam):
    for f in ("C:/Windows/Fonts/consola.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default()


def fuente_negrita(tam):
    f = "C:/Windows/Fonts/consolab.ttf"
    return ImageFont.truetype(f, tam) if os.path.exists(f) else fuente(tam)


def ejecutar(host, cmd):
    r = subprocess.run(["ssh", "-o", "ConnectTimeout=20", host, cmd],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return RUIDO_SSH.sub("", ANSI.sub("", (r.stdout or "") + (r.stderr or ""))).rstrip("\n"), r.returncode


def envolver(linea, cols):
    linea = linea.expandtabs(8)
    if not linea:
        return [""]
    return [linea[i:i + cols] for i in range(0, len(linea), cols)]


def render(bloques, prompt, salida_png, cols=110, max_lineas=0, marcar=()):
    """bloques = [(cmd, salida)]; marcar = regex: recuadro rojo sobre las líneas que coinciden"""
    tam = 17
    f, fb = fuente(tam), fuente_negrita(tam)
    ancho_c = f.getbbox("M")[2]
    alto_l = int(tam * 1.32)

    # líneas con color: lista de [(texto, color, negrita)]
    lineas = []
    user, _, resto = prompt.partition(":")
    for cmd, out in bloques:
        primera = True
        for trozo in envolver(f"{prompt} {cmd}", cols):
            if primera:
                lineas.append([(user + ":", VERDE, True), (resto, AZUL, True),
                               (trozo[len(prompt):], TEXTO, False)])
                primera = False
            else:
                lineas.append([(trozo, TEXTO, False)])
        out_l = []
        for l in out.split("\n") if out else []:
            out_l += envolver(l, cols)
        if max_lineas and len(out_l) > max_lineas:
            corte = max_lineas // 2
            out_l = out_l[:corte] + [f"[... {len(out_l) - max_lineas} líneas omitidas ...]"] + out_l[-(max_lineas - corte):]
        lineas += [[(l, TEXTO, False)] for l in out_l]
    lineas.append([(user + ":", VERDE, True), (resto, AZUL, True), (" ", TEXTO, False)])

    ancho_txt = max(sum(len(t) for t, _, _ in l) for l in lineas)
    ancho = max(ancho_txt, 80) * ancho_c + 2 * 14
    barra = 34
    alto = barra + len(lineas) * alto_l + 2 * 12
    img = Image.new("RGB", (ancho, alto), FONDO)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, ancho, barra], fill=BARRA)
    titulo = prompt.rstrip("$# ").strip()
    tf = fuente_negrita(15)
    tw = d.textlength(titulo, font=tf)
    d.text(((ancho - tw) / 2, 8), titulo, font=tf, fill=TITULO)
    for i, c in enumerate([(237, 106, 94), (245, 191, 79), (98, 197, 84)]):
        x = ancho - 24 - i * 24
        d.ellipse([x - 7, barra / 2 - 7, x + 7, barra / 2 + 7], fill=c)
    y = barra + 12
    for l in lineas:
        x = 14
        for t, col, neg in l:
            d.text((x, y), t, font=fb if neg else f, fill=col)
            x += len(t) * ancho_c
        y += alto_l
    # recuadros rojos (estilo de las guías del docente) sobre tramos contiguos marcados
    pats = [re.compile(m) for m in marcar]
    marc = [any(p.search("".join(t for t, _, _ in l)) for p in pats) for l in lineas]
    i = 0
    while i < len(lineas):
        if not marc[i]:
            i += 1
            continue
        k = i
        while k + 1 < len(lineas) and marc[k + 1]:
            k += 1
        largo = max(sum(len(t) for t, _, _ in lineas[n]) for n in range(i, k + 1))
        x0, x1 = 6, 14 + largo * ancho_c + 8
        y0, y1 = barra + 12 + i * alto_l - 3, barra + 12 + (k + 1) * alto_l + 1
        d.rounded_rectangle([x0, y0, x1, y1], radius=8, outline=(220, 30, 30), width=3)
        i = k + 1
    img.save(salida_png)


def leer_txt(txt):
    """Devuelve (prompt, bloques) de una captura guardada."""
    crudo = RUIDO_SSH.sub("", open(txt, encoding="utf-8").read())
    prompt = crudo.split("\n", 1)[0].split(" prompt=", 1)[1]
    bloques = []
    for b in crudo.split(SEP)[1:]:
        cmd, _, out = b.partition("\n")
        bloques.append((cmd, out.rstrip("\n")))
    return prompt, bloques


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("nombre")
    ap.add_argument("host")
    ap.add_argument("cmds", nargs="*")
    ap.add_argument("--prompt")
    ap.add_argument("--cols", type=int, default=110)
    ap.add_argument("--max-lineas", type=int, default=0)
    ap.add_argument("--solo-render", action="store_true")
    a = ap.parse_args()
    os.makedirs(RAW, exist_ok=True)
    prompt = a.prompt or PROMPTS.get(a.host, f"{a.host}$")
    txt = os.path.join(RAW, a.nombre + ".txt")
    png = os.path.join(RAW, a.nombre + ".png")
    sep = SEP
    if a.solo_render:
        prompt0, bloques = leer_txt(txt)
        prompt = a.prompt or prompt0
    else:
        bloques, codigos = [], []
        for c in a.cmds:
            out, rc = ejecutar(a.host, c)
            bloques.append((c, out))
            codigos.append(rc)
            print(f"$ {c}\n{out}\n[rc={rc}]\n")
        with open(txt, "w", encoding="utf-8") as fh:
            fh.write(f"# host={a.host} prompt={prompt}")
            for c, out in bloques:
                fh.write(f"{sep}{c}\n{out}\n")
    render(bloques, prompt, png, a.cols, a.max_lineas)
    print("->", os.path.normpath(png))


if __name__ == "__main__":
    sys.exit(main())
