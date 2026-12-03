r"""Genera el deck autocontenido de la sustentación del Capstone.

    python expo/build.py          (desde proyecto_capstone/, o desde cualquier carpeta)

- expo/presentacion.html: imágenes embebidas en JPEG base64 y autores solo con nombre de pila
  (archivo limpio, se puede versionar).
- privado/entregables/expo/presentacion.html: la misma, con la portada completa (apellidos,
  nombres y código, leídos de privado/integrantes.json). Solo si ese archivo existe.

Marcadores en presentacion.src.html: {{IMG:clave}} (ver IMAGENES) y {{AUTORES}}.
"""
import base64
import io
import os
import pathlib
import re
import sys

from PIL import Image

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(RAIZ / "tools"))
import integrantes  # noqa: E402  (datos personales en privado/, fuera del repo)

CAP = RAIZ / "informe_instalacion"
IMAGENES = {
    "topo": RAIZ / "figuras" / "topologia_final.png",
    "gns3": CAP / "capturas_doc" / "40.1_gns3_topologia_capstone_hibrida.png",
    "e2det": CAP / "capturas_raw" / "42_grafica_detector_e2.png",
    "e4": CAP / "capturas_raw" / "41_grafica_impacto_e2_e4_e4b.png",
    "s1": CAP / "capturas_doc" / "59_s1_falla_enlace_tunel.png",
    "grafana": CAP / "capturas_doc" / "45_grafana_fila_detector.png",
}
ANCHO_MAX = 1700  # px: nítido en un proyector 1080p sin inflar el archivo
PILA = "Gerson · Juan David · Tiaggo"


def img(m):
    im = Image.open(IMAGENES[m.group(1)]).convert("RGB")
    if im.width > ANCHO_MAX:
        im = im.resize((ANCHO_MAX, round(im.height * ANCHO_MAX / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=86, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def main():
    src = (AQUI / "presentacion.src.html").read_text(encoding="utf-8")
    html = re.sub(r"\{\{IMG:(\w+)\}\}", img, src)
    assert "{{IMG:" not in html

    (AQUI / "presentacion.html").write_text(html.replace("{{AUTORES}}", PILA), encoding="utf-8")
    print("ok ->", AQUI / "presentacion.html")

    if os.path.exists(os.path.join(integrantes.PRIVADO, "integrantes.json")):
        filas = [f"{n} · {c}" if c else n for n, c in integrantes.cargar(", ")]
        completo = html.replace("{{AUTORES}}", "<br>".join(filas))
        out = integrantes.salida("expo", "presentacion.html")
        pathlib.Path(out).write_text(completo, encoding="utf-8")
        print("ok ->", out, "(portada completa, solo en privado/)")


if __name__ == "__main__":
    main()
