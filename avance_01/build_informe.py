r"""Compila informe.md -> privado/entregables/avance_01/"Avance 01 - Banda Ancha - Capstone DoS lento SDN.docx".

Mismo pipeline y formato que el informe de Microondas (2026-II/Microondas/genesys_practica1/informe/
build_informe.py): pandoc con el docx del Lab 01 de SDR como reference-doc + python-docx para la
portada, títulos negros, tablas con encabezado gris y referencias APA.
Uso (cwd = avance_01):  python diagrama.py   y luego   python build_informe.py
"""
import copy
import os
import io
import subprocess
import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

LAB01 = '../../../SDR_Lab/LAB_01/RDS Lab01 - Grupo 5.docx'
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import integrantes  # noqa: E402  (datos personales en privado/, fuera del repo)
OUT = os.environ.get('INFORME_OUT', integrantes.salida('avance_01', 'Avance 01 - Banda Ancha - Capstone DoS lento SDN.docx'))
TMP = os.path.join(os.path.dirname(OUT), '_cuerpo.docx')
# informe_final/build_informe.py reutiliza este script cambiando estas variables de entorno
TITULO = os.environ.get('INFORME_TITULO', 'Detección y mitigación automática de ataques|'
                        'DoS lentos en una red SDN con ONOS').split('|')
PORTADA = os.environ.get('INFORME_PORTADA', 'Avance N°01 del Proyecto Integrador (Capstone)')
# (nombre, código) desde privado/integrantes.json. La tabla se ordena sola por apellido.
INTEGRANTES = integrantes.cargar(' ')

import re
md = open(os.environ.get('INFORME_MD', 'informe.md'), encoding='utf-8').read()
open('_informe.md', 'w', encoding='utf-8').write(md)

subprocess.run(['pandoc', '_informe.md', '-o', TMP, f'--reference-doc={LAB01}',
                '--number-sections', '--resource-path=.', '--columns=200',
                '--citeproc', '--bibliography=bib.bib', '--csl=apa.csl',
                '--syntax-highlighting=none'], check=True)

# pandoc copia las fuentes incrustadas del Lab 01 sin declarar su content type: se declara
import zipfile, os
zin = zipfile.ZipFile(TMP)
items = {n: zin.read(n) for n in zin.namelist()}
zin.close()
ct = items['[Content_Types].xml'].decode('utf-8')
for ext in {n.rsplit('.', 1)[-1].lower() for n in items if n.startswith('word/fonts/')}:
    if f'Extension="{ext}"' not in ct:
        ct = ct.replace('<Default ', f'<Default Extension="{ext}" ContentType="application/x-font-ttf"/><Default ', 1)
items['[Content_Types].xml'] = ct.encode('utf-8')
with zipfile.ZipFile(TMP, 'w', zipfile.ZIP_DEFLATED) as zout:
    for n, data in items.items():
        zout.writestr(n, data)

doc = docx.Document(TMP)
ref = docx.Document(LAB01)
body = doc.element.body

# ---------- estilos ----------
FONT = 'Times New Roman'


def set_font(style, size=None, bold=None, italic=None, color=True):
    f = style.font
    f.name = FONT
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rfonts.set(qn(a), FONT)
    for a in ('w:asciiTheme', 'w:hAnsiTheme', 'w:cstheme', 'w:eastAsiaTheme'):
        if rfonts.get(qn(a)) is not None:
            del rfonts.attrib[qn(a)]
    if size:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    if color:
        f.color.rgb = RGBColor(0, 0, 0)


# pandoc marca los párrafos con estilos (BodyText, FirstParagraph, Compact, ImageCaption, ...) que la
# plantilla del Lab 01 no define: sin crearlos, Word usa el "normal" del Lab 01 y se ignora todo formato.
from docx.enum.style import WD_STYLE_TYPE
_base = next(s for s in doc.styles if s.type == WD_STYLE_TYPE.PARAGRAPH and s.style_id == 'Normal')
_ids = {s.style_id for s in doc.styles}
for _name in ('Body Text', 'First Paragraph', 'Compact', 'Image Caption', 'Table Caption',
              'Captioned Figure', 'Source Code'):
    if _name.replace(' ', '') not in _ids:
        st = doc.styles.add_style(_name, WD_STYLE_TYPE.PARAGRAPH)
        st.base_style = _base
if 'VerbatimChar' not in _ids:
    st = doc.styles.add_style('Verbatim Char', WD_STYLE_TYPE.CHARACTER)
for _st in doc.styles:
    if _st.style_id in ('SourceCode', 'VerbatimChar'):
        _st.font.name = 'Consolas'
        _st.font.size = Pt(9)
        if _st.type == WD_STYLE_TYPE.PARAGRAPH:
            _st.paragraph_format.space_after = Pt(0)
            _st.paragraph_format.line_spacing = 1.0

styles = {s.name: s for s in doc.styles}
for name in ('Normal', 'Body Text', 'First Paragraph', 'Compact'):
    if name in styles:
        set_font(styles[name], 10.5)
        pf = styles[name].paragraph_format
        pf.line_spacing = 1.1
        pf.space_before = Pt(0)
        if name != 'Compact':
            pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pf.space_after = Pt(8)
        else:
            pf.space_after = Pt(3)
for name, size in (('Heading 1', 13), ('Heading 2', 11.5), ('Heading 3', 11)):
    if name in styles:
        set_font(styles[name], size, bold=True, italic=False)
        pf = styles[name].paragraph_format
        pf.space_before = Pt(16 if name == 'Heading 1' else 10)
        pf.space_after = Pt(6)
        pf.keep_with_next = True
for name in ('Image Caption', 'Table Caption', 'Caption'):
    if name in styles:
        set_font(styles[name], 9.5, italic=False)
        pf = styles[name].paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.space_before = Pt(2)
        pf.space_after = Pt(8)
for name in ('Table Caption',):
    if name in styles:
        styles[name].paragraph_format.keep_with_next = True
        styles[name].paragraph_format.space_before = Pt(10)
        styles[name].paragraph_format.space_after = Pt(4)
if 'Image Caption' in styles:
    styles['Image Caption'].paragraph_format.space_after = Pt(12)
if 'Captioned Figure' in styles:
    styles['Captioned Figure'].paragraph_format.space_before = Pt(8)
    styles['Captioned Figure'].paragraph_format.space_after = Pt(2)
if 'Captioned Figure' in styles:
    styles['Captioned Figure'].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    styles['Captioned Figure'].paragraph_format.keep_with_next = True
for name in ('Source Code', 'Verbatim Char'):
    if name in styles:
        styles[name].font.size = Pt(8.5)

# negritas de "Tabla N." / "Figura N." en los pies
for p in doc.paragraphs:
    if p.style.name in ('Image Caption', 'Table Caption') and p.runs:
        r0 = p.runs[0]
        t = r0.text
        for pref in ('Figura', 'Tabla'):
            if t.startswith(pref):
                k = t.find('.') + 1
                head, rest = t[:k], t[k:]
                r0.text = rest
                nr = copy.deepcopy(r0._r)
                p._p.insert(p._p.index(r0._r), nr)
                from docx.text.run import Run
                Run(nr, p).text = head
                Run(nr, p).bold = True
                break

# ---------- tablas ----------
def cell_shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    tcPr.append(shd)


def borders(tbl):
    tblPr = tbl._tbl.tblPr
    b = OxmlElement('w:tblBorders')
    for e in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement(f'w:{e}')
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), '4')
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), '000000')
        b.append(el)
    old = tblPr.find(qn('w:tblBorders'))
    if old is not None:
        tblPr.remove(old)
    tblPr.append(b)
    jc = OxmlElement('w:jc')
    jc.set(qn('w:val'), 'center')
    tblPr.append(jc)


for tbl in doc.tables:
    borders(tbl)
    tblPr = tbl._tbl.tblPr
    tblW = tblPr.find(qn('w:tblW'))
    if tblW is None:
        tblW = OxmlElement('w:tblW')
        tblPr.append(tblW)
    tblW.set(qn('w:type'), 'pct')
    tblW.set(qn('w:w'), '5000')
    lay = tblPr.find(qn('w:tblLayout'))
    if lay is None:
        lay = OxmlElement('w:tblLayout')
        tblPr.append(lay)
    lay.set(qn('w:type'), 'autofit')
    mar = OxmlElement('w:tblCellMar')
    for side, v in (('left', 60), ('right', 60), ('top', 10), ('bottom', 10)):
        e = OxmlElement(f'w:{side}')
        e.set(qn('w:w'), str(v))
        e.set(qn('w:type'), 'dxa')
        mar.append(e)
    tblPr.append(mar)
    for tc in tbl._tbl.iter(qn('w:tcW')):
        tc.set(qn('w:type'), 'auto')
        tc.set(qn('w:w'), '0')
    for i, row in enumerate(tbl.rows):
        trPr = row._tr.get_or_add_trPr()
        cs = OxmlElement('w:cantSplit')
        trPr.append(cs)
        for cell in row.cells:
            if i == 0:
                cell_shade(cell, 'D9D9D9')
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.line_spacing = 1.0
                for r in p.runs:
                    r.font.size = Pt(8.5)
                    if i == 0:
                        r.bold = True

# ---------- portada del Lab 01 ----------
ref_body = ref.element.body
cover = []
for el in ref_body.iterchildren():
    if el.tag == qn('w:p') and el.xpath('string(.)').strip() == 'Objetivos':
        break
    if el.tag == qn('w:sectPr'):
        break
    cover.append(el)
# imagenes de la portada: volver a relacionarlas en el documento nuevo
first = body[0]
for el in cover:
    el2 = copy.deepcopy(el)
    for blip in el2.iter(qn('a:blip')):
        rid = blip.get(qn('r:embed'))
        blob = ref.part.related_parts[rid].blob
        new_rid, _ = doc.part.get_or_add_image(io.BytesIO(blob))
        blip.set(qn('r:embed'), new_rid)
    first.addprevious(el2)

ncover = len(cover)
cover_ps = [docx.text.paragraph.Paragraph(e, doc) for e in body[:ncover] if e.tag == qn('w:p')]


def set_par_text(p, text):
    runs = p.runs
    if not runs:
        p.add_run(text)
        return
    runs[0].text = text
    for r in runs[1:]:
        r.text = ''


for p in cover_ps:
    t = p.text
    if 'Informe N' in t:
        set_par_text(p, PORTADA)
    elif t.strip().startswith('Caracterización'):
        set_par_text(p, TITULO[0])
    elif t.strip().startswith('software DSP'):
        set_par_text(p, TITULO[1])
    elif t.startswith('INTEGRANTES'):
        set_par_text(p, 'INTEGRANTES DEL GRUPO')
    elif t.startswith('Lunes'):
        set_par_text(p, 'Jueves y viernes de 2 - 4 pm')
    elif 'Ciudad Universitaria' in t:
        set_par_text(p, 'Ciudad Universitaria, Lima - ' + os.environ.get('INFORME_FECHA', 'Noviembre de 2026'))

for el in body[:ncover]:
    if el.tag != qn('w:tbl'):
        continue
    tbl = docx.table.Table(el, doc)
    if 'ASIGNATURA' in el.xpath('string(.)'):
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    t = p.text.strip()
                    if t == 'Radio Definido por Software':
                        set_par_text(p, 'Redes de Banda Ancha')
                    elif t.startswith('Laboratorio'):
                        set_par_text(p, 'Teoría - G1 (C8)')
                    elif t.startswith('Villafuerte'):
                        set_par_text(p, 'Díaz Ataucuri Daniel')
    elif tbl.rows and tbl.rows[0].cells[-1].text.strip().isdigit():
        filas = list(tbl._tbl.tr_lst)
        modelo = filas[0]
        for tr in filas:
            tbl._tbl.remove(tr)
        for nombre, codigo in INTEGRANTES:
            tr = copy.deepcopy(modelo)
            tbl._tbl.append(tr)
            row = docx.table._Row(tr, tbl)
            set_par_text(row.cells[0].paragraphs[0], nombre)
            set_par_text(row.cells[-1].paragraphs[0], codigo)

# integrantes en orden alfabetico por apellido (la tabla de la portada del Lab 01 no lo estaba)
for el in body[:ncover]:
    if el.tag != qn('w:tbl'):
        continue
    tbl = docx.table.Table(el, doc)
    if not tbl.rows or 'ASIGNATURA' in el.xpath('string(.)'):
        continue                                   # solo la tabla nombre | codigo
    filas = list(tbl._tbl.tr_lst)
    for tr in filas:
        for p in tr.iter(qn('w:p')):               # quita saltos y espacios sobrantes
            for t in p.iter(qn('w:t')):
                t.text = t.text.replace('\n', '')
            ts = list(p.iter(qn('w:t')))
            if ts:
                ts[-1].text = ts[-1].text.rstrip()
        for br in list(tr.iter(qn('w:br'))):
            br.getparent().remove(br)
        for tc in tr.iter(qn('w:tc')):                # parrafos vacios de mas dentro de la celda
            ps = tc.findall(qn('w:p'))
            for p in ps[1:]:
                if not p.xpath('string(.)').strip():
                    tc.remove(p)
    filas.sort(key=lambda tr: tr.xpath('string(.)').strip().lower())
    for tr in filas:
        tbl._tbl.remove(tr)
        tbl._tbl.append(tr)

# la portada de Microondas es mas larga (5 integrantes, titulo en 3 lineas): se quitan los parrafos
# vacios del final de la portada para que no se desborde a una pagina en blanco
while ncover > 0 and body[ncover - 1].tag == qn('w:p') and not body[ncover - 1].xpath('string(.)').strip()         and 'w:br' not in docx.text.paragraph.Paragraph(body[ncover - 1], doc)._p.xml:
    body.remove(body[ncover - 1])
    ncover -= 1

# salto de pagina tras la portada (antes del primer titulo)
h1 = body[ncover]
pb = OxmlElement('w:p')
r = OxmlElement('w:r')
br = OxmlElement('w:br')
br.set(qn('w:type'), 'page')
r.append(br)
pb.append(r)
if 'w:br' not in docx.text.paragraph.Paragraph(body[ncover - 1], doc)._p.xml:
    h1.addprevious(pb)

# referencias: alineadas a la izquierda con sangría francesa (APA); justificadas dejan huecos por las URL
_in_refs = False
for p in doc.paragraphs:
    if p.style.name.startswith('Heading'):
        _in_refs = p.text.strip().endswith('Referencias')
        continue
    if _in_refs and p.text.strip():
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.first_line_indent = Cm(-1.0)

# separacion entre una tabla y el parrafo que la sigue
for el in body.iterchildren():
    prev = el.getprevious()
    if el.tag == qn('w:p') and prev is not None and prev.tag == qn('w:tbl'):
        docx.text.paragraph.Paragraph(el, doc).paragraph_format.space_before = Pt(8)

# anexos en pagina nueva
for p in doc.paragraphs:
    if p.style.name.startswith('Heading') and p.text.strip() in ('Anexos',):
        p.paragraph_format.page_break_before = True
    if p.style.name.startswith('Heading') and p.text.strip().startswith('Anexo C'):
        p.paragraph_format.page_break_before = True

# ---------- limpiar imagenes no usadas del Lab 01 ----------
xml = doc.element.xml
for rid, rel in list(doc.part.rels.items()):
    if rel.reltype.endswith('/image') and f'"{rid}"' not in xml:
        doc.part.drop_rel(rid)

doc.save(OUT)
print('OK ->', OUT)

# margenes de 2 cm
doc = docx.Document(OUT)
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2.0)
    s.top_margin = s.bottom_margin = Cm(2.2)
doc.save(OUT)
print('margenes 2 cm')
