"""Integrantes del grupo para las portadas, leídos de privado/integrantes.json.

Ese archivo no se versiona (datos personales). Sin él, las portadas salen con
marcadores genéricos para que los scripts sigan funcionando en un clon público.
Con CAPSTONE_PUBLICO=1 se ignora aunque exista (lo usa tools/informes_publicos.py).
"""
import json
import os

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PRIVADO = os.path.join(RAIZ, "privado")
ENTREGABLES = os.path.join(PRIVADO, "entregables")


def cargar(sep=", "):
    """Lista de (\"Apellidos<sep>Nombres\", código)."""
    ruta = os.path.join(PRIVADO, "integrantes.json")
    if os.environ.get("CAPSTONE_PUBLICO") == "1" or not os.path.exists(ruta):
        return [(f"Integrante {i}", "") for i in (1, 2, 3)]
    with open(ruta, encoding="utf-8") as f:
        return [(f"{p['apellidos']}{sep}{p['nombres']}", p.get("codigo", "")) for p in json.load(f)]


def salida(*partes):
    """Ruta dentro de privado/entregables/, creando la carpeta."""
    ruta = os.path.join(ENTREGABLES, *partes)
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    return ruta
