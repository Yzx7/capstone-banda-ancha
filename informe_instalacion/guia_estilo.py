#!/usr/bin/env python3
"""Estilo del documento: lo que hace que la guia se parezca a la del profesor.

Se imita la "Guia de Laboratorio: Escenarios Virtuales" de Daniel Diaz
Ataucuri: encabezado y pie en rojo con filete, cuerpo en Arial justificado,
titulos numerados (azul el de seccion, rojo el de subseccion), figuras
centradas con pie "Figura N.M ..." y bloques de comandos en monoespaciada
sobre fondo gris.

Este modulo solo construye piezas; el contenido esta en guia_nms.py.
"""
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

# --- paleta -----------------------------------------------------------------
ROJO = RGBColor(0xC0, 0x00, 0x00)        # filetes, indicadores y avisos
AZUL = RGBColor(0x1F, 0x4E, 0x79)        # SOLO la etiqueta de los recuadros de nota;
                                         # los titulos van en negro
NEGRO = RGBColor(0x1A, 0x1A, 0x1A)
GRIS_TXT = RGBColor(0x5A, 0x5A, 0x5A)
VERDE_COM = RGBColor(0x4A, 0x6B, 0x55)   # comentarios dentro del codigo

FONDO_CODIGO = "F2F2F2"
FONDO_CABECERA = "D9D9D9"
FONDO_AVISO = "FDF3E3"
FONDO_NOTA = "EEF3F8"

CUERPO = "Arial"
MONO = "Consolas"


# --- utilidades de bajo nivel ----------------------------------------------

def _sombrear(elemento, color_hex):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color_hex)
    elemento.append(shd)


def _borde(elemento, lado, color="C00000", ancho=8, estilo="single"):
    """Añade un borde a un parrafo (w:pBdr) creandolo si hace falta."""
    pbdr = elemento.find(qn("w:pBdr"))
    if pbdr is None:
        pbdr = OxmlElement("w:pBdr")
        # w:pBdr va despues de los elementos de formato de parrafo conocidos;
        # insertarlo al final del pPr funciona para lo que usamos aqui
        elemento.append(pbdr)
    b = OxmlElement(f"w:{lado}")
    b.set(qn("w:val"), estilo)
    b.set(qn("w:sz"), str(ancho))
    b.set(qn("w:space"), "4")
    b.set(qn("w:color"), color)
    pbdr.append(b)


def _campo(parrafo, instruccion):
    """Inserta un campo de Word (indice, numero de pagina...)."""
    r1 = parrafo.add_run()
    f1 = OxmlElement("w:fldChar")
    f1.set(qn("w:fldCharType"), "begin")
    r1._r.append(f1)
    r2 = parrafo.add_run()
    t = OxmlElement("w:instrText")
    t.set(qn("xml:space"), "preserve")
    t.text = instruccion
    r2._r.append(t)
    r3 = parrafo.add_run()
    f3 = OxmlElement("w:fldChar")
    f3.set(qn("w:fldCharType"), "separate")
    r3._r.append(f3)
    r4 = parrafo.add_run("1")
    r5 = parrafo.add_run()
    f5 = OxmlElement("w:fldChar")
    f5.set(qn("w:fldCharType"), "end")
    r5._r.append(f5)
    return r4


def _fuente(run, nombre=CUERPO, tam=11, negrita=False, cursiva=False,
            color=NEGRO):
    run.font.name = nombre
    run.font.size = Pt(tam)
    run.bold = negrita
    run.italic = cursiva
    run.font.color.rgb = color
    # Word usa una fuente distinta para los caracteres "complejos" si no se
    # fija tambien ahi; sin esto las tildes pueden salir en otra tipografia
    run._element.rPr.rFonts.set(qn("w:eastAsia"), nombre)
    run._element.rPr.rFonts.set(qn("w:cs"), nombre)


# --- texto enriquecido ------------------------------------------------------
#
# El texto del contenido admite marcas ligeras, para no tener que partir cada
# frase en trozos a mano:
#     **negrita**      resalta un termino
#     `monoespaciada`  comandos, ficheros y valores literales
#     *cursiva*        nombres de programa y menus

import re

_MARCAS = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\*[^*]+?\*)")


def escribir(parrafo, texto, tam=11, color=NEGRO):
    for trozo in _MARCAS.split(texto):
        if not trozo:
            continue
        if trozo.startswith("**") and trozo.endswith("**"):
            _fuente(parrafo.add_run(trozo[2:-2]), tam=tam, negrita=True,
                    color=color)
        elif trozo.startswith("`") and trozo.endswith("`"):
            _fuente(parrafo.add_run(trozo[1:-1]), nombre=MONO,
                    tam=tam - 1.2, color=color)
        elif trozo.startswith("*") and trozo.endswith("*"):
            _fuente(parrafo.add_run(trozo[1:-1]), tam=tam, cursiva=True,
                    color=color)
        else:
            _fuente(parrafo.add_run(trozo), tam=tam, color=color)


# --- bloques del documento --------------------------------------------------

def parrafo(doc, texto, tam=11, justificar=True, sangria=0.0, espacio=6):
    p = doc.add_paragraph()
    p.alignment = (WD_ALIGN_PARAGRAPH.JUSTIFY if justificar
                   else WD_ALIGN_PARAGRAPH.LEFT)
    p.paragraph_format.space_after = Pt(espacio)
    p.paragraph_format.space_before = Pt(0)
    if sangria:
        p.paragraph_format.left_indent = Cm(sangria)
    escribir(p, texto, tam=tam)
    return p


def vineta(doc, texto, tam=11, nivel=0):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.8 + 0.6 * nivel)
    p.paragraph_format.space_after = Pt(3)
    escribir(p, texto, tam=tam)
    return p


def numerada(doc, texto, tam=11):
    p = doc.add_paragraph(style="List Number")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.space_after = Pt(3)
    escribir(p, texto, tam=tam)
    return p


def capitulo(doc, numero, titulo, salto=True):
    """Titulo de capitulo: negro, a la izquierda y con aire arriba y abajo."""
    if salto:
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    _fuente(p.add_run(f"CAPÍTULO {numero}"), tam=12, negrita=True, color=NEGRO)
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.LEFT
    t.paragraph_format.space_after = Pt(20)
    _fuente(t.add_run(titulo.upper()), tam=17, negrita=True, color=NEGRO)
    _marcar_para_indice(t, titulo, nivel=1)
    return t


def seccion(doc, numero, titulo):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(8)
    _fuente(p.add_run(f"{numero}\t"), tam=12.5, negrita=True, color=NEGRO)
    _fuente(p.add_run(titulo), tam=12.5, negrita=True, color=NEGRO)
    _marcar_para_indice(p, f"{numero} {titulo}", nivel=2)
    return p


def subseccion(doc, numero, titulo):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    _fuente(p.add_run(f"{numero} {titulo}"), tam=11, negrita=True, color=NEGRO)
    _marcar_para_indice(p, f"{numero} {titulo}", nivel=3)
    return p


def _marcar_para_indice(parrafo, texto, nivel):
    """Marca el parrafo con un nivel de esquema para que el indice lo recoja."""
    ppr = parrafo._p.get_or_add_pPr()
    o = OxmlElement("w:outlineLvl")
    o.set(qn("w:val"), str(nivel - 1))
    ppr.append(o)
    k = OxmlElement("w:keepNext")
    ppr.append(k)


def codigo(doc, lineas, tam=8.8):
    """Bloque de comandos: monoespaciada sobre gris, con filete a la izquierda.

    Los comentarios (`#` en el shell, `!` en el IOS) van en otro color: en una
    guia son la mitad de la explicacion y conviene distinguirlos de lo que hay
    que teclear.
    """
    tabla = doc.add_table(rows=1, cols=1)
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    celda = tabla.cell(0, 0)
    _sombrear(celda._tc.get_or_add_tcPr(), FONDO_CODIGO)
    _bordes_tabla(tabla, color="D0D0D0")
    celda.paragraphs[0]._p.getparent().remove(celda.paragraphs[0]._p)
    for i, linea in enumerate(lineas):
        p = celda.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(3 if i == 0 else 0)
        p.paragraph_format.line_spacing = 1.0
        desnudo = linea.strip()
        es_comentario = desnudo.startswith("#") or desnudo.startswith("!")
        _fuente(p.add_run(linea if linea else " "), nombre=MONO, tam=tam,
                color=VERDE_COM if es_comentario else NEGRO,
                cursiva=es_comentario)
    ultimo = celda.paragraphs[-1]
    ultimo.paragraph_format.space_after = Pt(3)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return tabla


def sin_bordes(tabla):
    """Tabla usada solo para maquetar en columnas: no debe verse."""
    borders = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{lado}")
        b.set(qn("w:val"), "none")
        b.set(qn("w:sz"), "0")
        b.set(qn("w:space"), "0")
        b.set(qn("w:color"), "auto")
        borders.append(b)
    tabla._tbl.tblPr.append(borders)
    return tabla


def filete(doc, color="A6A6A6", ancho=6, antes=6, despues=6):
    """Línea horizontal de lado a lado, como las de la portada."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(antes)
    p.paragraph_format.space_after = Pt(despues)
    _borde(p._p.get_or_add_pPr(), "bottom", color=color, ancho=ancho)
    return p


def _no_partir(tabla):
    """Impide que la fila se parta entre dos paginas (recuadros cortos)."""
    for fila in tabla.rows:
        trpr = fila._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))


def _bordes_tabla(tabla, color="808080", ancho=4):
    tblpr = tabla._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{lado}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), str(ancho))
        b.set(qn("w:space"), "0")
        b.set(qn("w:color"), color)
        borders.append(b)
    tblpr.append(borders)


def tabla(doc, cabecera, filas, anchos=None, tam=9):
    """Tabla con fila de cabecera sombreada. Con cabecera=None no la lleva."""
    columnas = len(cabecera) if cabecera else len(filas[0])
    t = doc.add_table(rows=1 if cabecera else 0, cols=columnas)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    _bordes_tabla(t)
    for i, texto in enumerate(cabecera or []):
        c = t.rows[0].cells[i]
        _sombrear(c._tc.get_or_add_tcPr(), FONDO_CABECERA)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(2)
        _fuente(p.add_run(texto), tam=tam, negrita=True)
    for fila in filas:
        celdas = t.add_row().cells
        for i, texto in enumerate(fila):
            p = celdas[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            escribir(p, str(texto), tam=tam)
    if anchos:
        for fila in t.rows:
            for i, cm in enumerate(anchos):
                fila.cells[i].width = Cm(cm)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def recuadro(doc, etiqueta, texto, fondo=FONDO_AVISO, color_filete="C00000"):
    """Aviso o nota: una celda sombreada con filete de color a la izquierda."""
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0, 0)
    _sombrear(c._tc.get_or_add_tcPr(), fondo)
    _bordes_tabla(t, color=color_filete, ancho=4)
    _no_partir(t)
    p = c.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(3)
    # la etiqueta tambien admite marcas, para poder nombrar en ella un comando
    color_etq = ROJO if fondo == FONDO_AVISO else AZUL
    for trozo in _MARCAS.split(f"{etiqueta}  "):
        if not trozo:
            continue
        if trozo.startswith("`") and trozo.endswith("`"):
            _fuente(p.add_run(trozo[1:-1]), nombre=MONO, tam=9, negrita=True,
                    color=color_etq)
        else:
            _fuente(p.add_run(trozo.replace("**", "")), tam=10, negrita=True,
                    color=color_etq)
    escribir(p, texto, tam=10)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def figura(doc, ruta, numero, pie, ancho_cm=15.5):
    from PIL import Image
    with Image.open(ruta) as im:
        rel = im.height / im.width
    ancho = min(ancho_cm, 16.0)
    alto = ancho * rel
    if alto > 19.0:                      # que quepa de alto en la pagina
        ancho = ancho * 19.0 / alto
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(ruta, width=Cm(ancho))
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(12)
    _fuente(c.add_run(f"Figura {numero} "), tam=9, negrita=True)
    escribir(c, pie, tam=9, color=GRIS_TXT)
    return c


# --- armazon del documento --------------------------------------------------

def _modo_moderno(doc):
    """Quita el 'Modo de compatibilidad' del titulo de Word.

    La plantilla de python-docx no declara version, asi que Word abre el
    documento como si fuera de 2007 y lo anuncia en la barra de titulo.
    """
    settings = doc.settings.element
    compat = settings.find(qn("w:compat"))
    if compat is None:
        compat = OxmlElement("w:compat")
        settings.append(compat)
    cs = OxmlElement("w:compatSetting")
    cs.set(qn("w:name"), "compatibilityMode")
    cs.set(qn("w:uri"), "http://schemas.microsoft.com/office/word")
    cs.set(qn("w:val"), "15")          # Word 2013 en adelante
    compat.append(cs)


def preparar(doc, titulo_encabezado, texto_pie):
    _modo_moderno(doc)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin = Cm(2.4)
    sec.bottom_margin = Cm(2.2)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.5)
    sec.header_distance = Cm(1.2)
    sec.footer_distance = Cm(1.2)

    normal = doc.styles["Normal"]
    normal.font.name = CUERPO
    normal.font.size = Pt(11)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), CUERPO)
    normal.element.rPr.rFonts.set(qn("w:cs"), CUERPO)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.08

    # encabezado: titulo en rojo a la derecha, con filete debajo
    h = sec.header.paragraphs[0]
    h.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _fuente(h.add_run(titulo_encabezado), tam=9, negrita=True, color=ROJO)
    _borde(h._p.get_or_add_pPr(), "bottom", color="C00000", ancho=8)

    # pie: curso a la derecha y numero de pagina a la izquierda
    f = sec.footer.paragraphs[0]
    f.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _fuente(f.add_run(texto_pie), tam=9, negrita=True, cursiva=True, color=ROJO)
    _borde(f._p.get_or_add_pPr(), "top", color="C00000", ancho=8)
    f.add_run().add_tab()
    sec.footer.add_paragraph()
    g = sec.footer.paragraphs[-1]
    g.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _fuente(g.add_run("Página "), tam=8.5, color=GRIS_TXT)
    _fuente(_campo(g, "PAGE"), tam=8.5, color=GRIS_TXT)
    _fuente(g.add_run(" de "), tam=8.5, color=GRIS_TXT)
    _fuente(_campo(g, "NUMPAGES"), tam=8.5, color=GRIS_TXT)


def indice(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    _fuente(p.add_run("ÍNDICE"), tam=15, negrita=True, color=NEGRO)
    t = doc.add_paragraph()
    _campo(t, r'TOC \o "1-3" \h \z \u')
    n = doc.add_paragraph()
    n.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _fuente(n.add_run("(al abrir el documento, Word pide actualizar el índice: "
                      "aceptar, o pulsar F9 sobre él)"),
            tam=8.5, cursiva=True, color=GRIS_TXT)


def sin_encabezado_primera(doc):
    """La portada no lleva encabezado ni pie."""
    doc.sections[0].different_first_page_header_footer = True
