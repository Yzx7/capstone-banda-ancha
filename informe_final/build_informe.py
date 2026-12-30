r"""Compila informe.md -> privado/entregables/informe_final/"Informe final - Banda Ancha - Capstone.docx".

Reutiliza el pipeline del avance (../avance_01/build_informe.py: pandoc + reference-doc del Lab 01 +
python-docx para portada, títulos negros, tablas con encabezado gris y APA) cambiando solo la portada,
el título y la salida por variables de entorno. Las figuras se leen de ../informe_instalacion y ../figuras.
Uso (cwd = informe_final):  python build_informe.py
"""
import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'tools'))
import integrantes  # noqa: E402

env = dict(os.environ,
           INFORME_MD='informe.md',
           INFORME_OUT=os.environ.get('INFORME_OUT') or integrantes.salida(
               'informe_final', 'Informe final - Banda Ancha - Capstone.docx'),
           INFORME_PORTADA='Informe final del Proyecto Integrador (Capstone)',
           INFORME_TITULO='Red de banda ancha híbrida MPLS + SDN con defensa|'
                          'automática ante ataques DoS lentos',
           INFORME_FECHA=os.environ.get('INFORME_FECHA', 'Diciembre de 2026'))
subprocess.run([sys.executable, os.path.join('..', 'avance_01', 'build_informe.py')], cwd=AQUI, env=env, check=True)
