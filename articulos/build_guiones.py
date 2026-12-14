"""Convierte B1/B2/B3_guion.md en PDF compacto con Typst (mismo estilo que expo/guion_completo.typ).

Uso (desde articulos/):  python build_guiones.py        -> B1_guion.pdf, B2_guion.pdf, B3_guion.pdf
                         python build_guiones.py B1_profunda/guion.md -> B1_profunda/guion.pdf
No resume nada: cada fila de la tabla pasa a ser una sección con su texto completo.
"""
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent

PREAMBULO = r'''// Generado por build_guiones.py a partir de {md}. No editar a mano.
#set document(title: "{titulo}")
#set page(paper: "a4", margin: (x: 0.75cm, y: 0.7cm), columns: 2,
  footer: context [#set text(6.5pt); {pie} #h(1fr) #counter(page).display("1 / 1", both: true)])
#set columns(gutter: 0.55cm)
#set text(font: ("Calibri", "Segoe UI"), size: 8.2pt, lang: "es", hyphenate: true)
#set par(justify: true, leading: 0.48em, spacing: 0.55em)
#show raw: set text(font: "Consolas", size: 7.4pt)
#show table: set par(justify: false)
#set heading(numbering: none)
#show heading: set text(fill: black)
#show heading.where(level: 1): it => block(above: 0.7em, below: 0.35em, width: 100%,
  fill: luma(225), inset: (x: 3pt, y: 2.5pt), text(size: 9.4pt, weight: "bold", it.body))
#show heading.where(level: 2): it => block(above: 0.6em, below: 0.3em, text(size: 8.9pt, weight: "bold", it.body))
#set list(spacing: 0.4em, indent: 0.2em, body-indent: 0.4em)
'''

ESPECIALES = re.compile(r'([\\#$@<>\[\]*_`~=+-])')


def esc(t: str) -> str:
    """Escapa texto plano para el modo markup de Typst."""
    t = ESPECIALES.sub(lambda m: '\\' + m.group(1), t)
    return t.replace('/', '\\/') if '//' in t else t


def comillas(t: str) -> str:
    """Pares de comillas dobles rectas -> «…» (lo que se dice tal cual)."""
    return re.sub(r'"([^"]*)"', r'«\1»', t)


def inline(t: str) -> str:
    """Markdown en línea (`code`, **negrita**, *cursiva*) -> Typst, escapando el resto."""
    out, i = [], 0
    patron = re.compile(r'`([^`]+)`|\*\*(.+?)\*\*|\*(.+?)\*')
    for m in patron.finditer(t):
        out.append(esc(comillas(t[i:m.start()])))
        if m.group(1) is not None:
            out.append('#raw("' + m.group(1).replace('\\', '\\\\').replace('"', '\\"') + '")')
        elif m.group(2) is not None:
            out.append('*' + inline(m.group(2)) + '*')
        else:
            out.append('_' + inline(m.group(3)) + '_')
        i = m.end()
    out.append(esc(comillas(t[i:])))
    return ''.join(out)


def bloques(lineas):
    """Agrupa líneas en párrafos / ítems de lista (une las continuaciones con sangría)."""
    items, actual = [], None
    for ln in lineas:
        if not ln.strip():
            if actual:
                items.append(actual)
            actual = None
        elif ln.startswith('- '):
            if actual:
                items.append(actual)
            actual = ['item', ln[2:].strip()]
        elif actual and (ln.startswith('  ') or actual[0] == 'par'):
            actual[1] += ' ' + ln.strip()
        else:
            if actual:
                items.append(actual)
            actual = ['par', ln.strip()]
    if actual:
        items.append(actual)
    return items


def convertir(md: Path) -> Path:
    texto = md.read_text(encoding='utf-8').splitlines()
    titulo = texto[0].lstrip('# ').strip()
    profunda = md.parent.name.endswith('_profunda')  # B1_profunda/guion.md
    letra = md.parent.name.split('_')[0] if profunda else md.stem.split('_')[0]  # B1, B2, B3
    tipo = 'Explicación en profundidad del artículo' if profunda else 'Resumen del artículo'
    cuerpo = texto[1:]

    # Separar: cabecera (antes de la tabla), tabla, secciones "## ..."
    cab, filas, secciones, sec = [], [], [], None
    for ln in cuerpo:
        if ln.startswith('## '):
            sec = [ln[3:].strip(), []]
            secciones.append(sec)
        elif ln.startswith('|'):
            # Las filas de láminas cuentan aunque estén dentro de una sección «## Bloque …».
            celdas = [c.strip() for c in ln.strip().strip('|').split('|')]
            if celdas[0] in ('#', '') or set(celdas[0]) <= set('-: '):
                continue
            filas.append(celdas)
        elif sec is not None:
            sec[1].append(ln)
        elif ln.strip() != '---':
            cab.append(ln)
    # Las secciones que solo envolvían la tabla (quedan vacías) no se repiten.
    secciones = [s for s in secciones if any(l.strip() and l.strip() != '---' for l in s[1])]

    out = [PREAMBULO.format(md=md.name, titulo=titulo.replace('"', "'"),
                            pie=f'Guion · {tipo} {letra} · Redes de Banda Ancha · Capstone')]
    intro = ' '.join(l.strip() for l in cab if l.strip())
    # Encabezado a todo el ancho
    out.append('#place(top, scope: "parent", float: true, clearance: 0.4em)[')
    out.append(f'  #align(center)[#text(size: 12.5pt, weight: "bold")[{inline(titulo)}]]')
    out.append('  #v(-0.2em)')
    out.append(f'  #text(size: 7.8pt)[{inline(intro)}]')
    # Tabla de tiempos (solo lámina y tiempo, para orientarse)
    out.append('  #table(columns: (auto, 1fr, auto) * 2, inset: (x: 3pt, y: 1.6pt), stroke: 0.4pt + luma(140),')
    out.append('    fill: (_, r) => if r == 0 { luma(220) },')
    out.append('    [*\\#*], [*Lámina*], [*Tiempo*], [*\\#*], [*Lámina*], [*Tiempo*],')
    mitad = (len(filas) + 1) // 2
    izq, der = filas[:mitad], filas[mitad:]
    for k in range(mitad):
        par = [izq[k]] + ([der[k]] if k < len(der) else [])
        celdas = []
        for f in par:
            celdas += [f'[{inline(f[0])}]', f'[{inline(f[1])}]', f'[{inline(f[2])}]']
        if len(par) == 1:
            celdas += ['[]', '[]', '[]']
        out.append('    ' + ', '.join(celdas) + ',')
    out.append('  )')
    out.append('  #text(size: 7.8pt)[*Cómo leer esto:* lo que va entre «comillas» se dice tal cual; '
               'lo demás son indicaciones para el que expone.]')
    out.append(']')
    out.append('')

    for f in filas:
        num, lam, tiempo, decir = f[0], f[1], f[2], ' | '.join(f[3:])
        out.append(f'= {inline(num)} · {inline(lam)} ({inline(tiempo)})')
        out.append('')
        out.append(inline(decir))
        out.append('')

    for nombre, lineas in secciones:
        out.append(f'= {inline(nombre)}')
        out.append('')
        for tipo, contenido in bloques(lineas):
            if tipo == 'item':
                out.append('- ' + inline(contenido))
            else:
                out.append('')
                out.append(inline(contenido))
                out.append('')
        out.append('')

    typ = md.with_suffix('.typ')
    typ.write_text('\n'.join(out), encoding='utf-8')
    return typ


def main():
    nombres = sys.argv[1:] or ['B1_guion.md', 'B2_guion.md', 'B3_guion.md']
    for n in nombres:
        typ = convertir(AQUI / n)
        subprocess.run(['typst', 'compile', typ.name], cwd=typ.parent, check=True)
        print('OK', typ.with_suffix('.pdf').name)


if __name__ == '__main__':
    main()
