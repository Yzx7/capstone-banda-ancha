"""Genera en informes/ los PDF publicables: mismos informes, portada sin nombres ni códigos.

Los .docx intermedios quedan en .tmp/ (no se versiona). Las versiones con portada completa
siguen en privado/entregables/. Requiere Windows con Word, pandoc, python-docx y PowerShell.
Uso:  python tools/informes_publicos.py
"""
import os
import subprocess
import sys

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TMP = os.path.join(RAIZ, ".tmp", "informes_publicos")
OUT = os.path.join(RAIZ, "informes")

# (carpeta, script, variable con la ruta del .docx, nombre del PDF)
INFORMES = [
    ("avance_01", os.path.join("..", "avance_01", "build_informe.py"), "INFORME_OUT", "avance_01"),
    ("informe_final", "build_informe.py", "INFORME_OUT", "informe_final"),
    ("informe_instalacion", "guia_capstone.py", "SALIDA_DOCX", "guia_instalacion"),
]


def main():
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    for carpeta, script, variable, nombre in INFORMES:
        env = dict(os.environ, CAPSTONE_PUBLICO="1", PYTHONUTF8="1",
                   **{variable: os.path.join(TMP, nombre + ".docx")})
        subprocess.run([sys.executable, script], cwd=os.path.join(RAIZ, carpeta), env=env, check=True)

    ps1 = os.path.join(RAIZ, "tools", "docx_a_pdf.ps1")
    procesos = [subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1,
                                  os.path.join(TMP, nombre + ".docx"), os.path.join(OUT, nombre + ".pdf")],
                                 stdin=subprocess.DEVNULL)
                for *_, nombre in INFORMES]
    for p in procesos:
        if p.wait(timeout=90):
            sys.exit("Word no pudo exportar uno de los informes")
    for *_, nombre in INFORMES:
        print("OK -> informes/" + nombre + ".pdf")


if __name__ == "__main__":
    main()
