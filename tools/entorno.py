"""Parámetros del entorno (dirección del servidor GNS3, etc.).

Orden: variable de entorno > privado/entorno.json (fuera del repo) > valor por defecto.
"""
import json
import os

_RUTA = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "privado", "entorno.json"))


def get(clave, defecto=None):
    if clave in os.environ:
        return os.environ[clave]
    if os.path.exists(_RUTA):
        with open(_RUTA, encoding="utf-8") as f:
            return json.load(f).get(clave, defecto)
    return defecto
