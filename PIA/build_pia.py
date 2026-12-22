# Genera el PIA de Temas Selectos de Optimización usando la Tarea 4 como plantilla
# (portada FIME, bordes, encabezado/pie, estilos, índice y formato APA).
import copy, os, re, sys
import docx
from docx.shared import Inches
from docx.text.paragraph import Paragraph
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..", "2103677_T4.docx")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "2103677_PIA.docx")
FIG = os.path.join(HERE, "fig")
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
q = lambda t: f"{{{W}}}{t}"

doc = docx.Document(BASE)
body = doc.element.body
els = list(body)
txt = lambda e: Paragraph(e, doc).text

# ---------------------------------------------------------------- plantillas (antes de borrar)
def find(pred, start=56):
    for e in els[start:]:
        if pred(e):
            return copy.deepcopy(e)
    raise ValueError("plantilla no encontrada")

T_H1 = find(lambda e: e.tag == q("p") and Paragraph(e, doc).style.name == "Heading 1")
T_H2 = find(lambda e: e.tag == q("p") and Paragraph(e, doc).style.name == "Heading 2")
T_BODY = copy.deepcopy(els[57])
T_LIST = find(lambda e: e.tag == q("p") and Paragraph(e, doc).style.name == "List Paragraph")
T_CAPT = find(lambda e: e.tag == q("p") and txt(e).startswith("Tabla 1."))
T_FUENTE = find(lambda e: e.tag == q("p") and txt(e).startswith("Fuente"))
T_IMG = find(lambda e: e.tag == q("p") and "pic:pic" in etree.tostring(e).decode())
T_CAPF = find(lambda e: e.tag == q("p") and txt(e).startswith("Figura 1."))
T_TBL = find(lambda e: e.tag == q("tbl"))
T_BIB = find(lambda e: e.tag == q("p") and txt(e).startswith("Glover, F. (1986)"))
T_TOC = copy.deepcopy(els[25])

# ---------------------------------------------------------------- portada
def set_par_text(e, text):
    runs = e.findall(f".//{q('r')}")
    first = None
    for r in runs:
        t = r.find(q("t"))
        if t is not None:
            if first is None:
                first = t
                t.text = text
            else:
                t.text = ""
    return e

for e in els[:24]:
    if txt(e).startswith("TAREA NO.4"):
        set_par_text(e, "PRODUCTO INTEGRADOR DE APRENDIZAJE")
    elif txt(e).strip() == "20/11/2026":
        set_par_text(e, "28/11/2026")

# pie de página
for s in doc.sections:
    for p in s.footer.paragraphs:
        for r in p.runs:
            if "Tarea 4" in r.text:
                r.text = r.text.replace("Tarea 4", "Producto Integrador de Aprendizaje")

# ---------------------------------------------------------------- borrar el cuerpo de la T4
sect = body.find(q("sectPr"))
for e in els[25:]:
    if e is not sect:
        body.remove(e)

def add(e):
    sect.addprevious(e)
    return e

# ---------------------------------------------------------------- runs con **negrita** y *cursiva*
def base_rpr(p_el):
    r = p_el.find(q("r"))
    rpr = copy.deepcopy(r.find(q("rPr")))
    for tag in ("b", "bCs", "i", "iCs"):
        x = rpr.find(q(tag))
        if x is not None:
            rpr.remove(x)
    return rpr

def fill_runs(p_el, text, rpr0):
    for ch in list(p_el):
        if ch.tag != q("pPr"):
            p_el.remove(ch)
    for tok in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not tok:
            continue
        rpr = copy.deepcopy(rpr0)
        if tok.startswith("**"):
            tok = tok[2:-2]
            for t in ("b", "bCs"):
                rpr.insert(1, etree.Element(q(t)))
        elif tok.startswith("*"):
            tok = tok[1:-1]
            for t in ("i", "iCs"):
                rpr.insert(1, etree.Element(q(t)))
        r = etree.SubElement(p_el, q("r"))
        r.append(rpr)
        t = etree.SubElement(r, q("t"))
        t.text = tok
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return p_el

def para(tpl, text, keep_fmt=False):
    e = copy.deepcopy(tpl)
    rpr = copy.deepcopy(tpl.find(q("r")).find(q("rPr"))) if keep_fmt else base_rpr(tpl)
    for b in e.findall(q("bookmarkStart")) + e.findall(q("bookmarkEnd")):
        e.remove(b)
    return add(fill_runs(e, text, rpr))

def H1(t): return para(T_H1, t, True)
def H2(t): return para(T_H2, t, True)
def P(t): return para(T_BODY, t)
def FUENTE(t): return para(T_FUENTE, t)

NUMEL = doc.part.numbering_part.element
def new_num():
    ids = [int(n.get(q("numId"))) for n in NUMEL.findall(q("num"))]
    abst = [n for n in NUMEL.findall(q("num")) if n.get(q("numId")) == "8"][0].find(q("abstractNumId")).get(q("val"))
    nid = str(max(ids) + 1)
    n = etree.SubElement(NUMEL, q("num")); n.set(q("numId"), nid)
    a = etree.SubElement(n, q("abstractNumId")); a.set(q("val"), abst)
    o = etree.SubElement(n, q("lvlOverride")); o.set(q("ilvl"), "0")
    so = etree.SubElement(o, q("startOverride")); so.set(q("val"), "1")
    return nid

def L(items, numbered=False):
    nid = new_num() if numbered else None
    for it in items:
        e = para(T_LIST, it)
        if numbered:
            e.find(q("pPr")).find(q("numPr")).find(q("numId")).set(q("val"), nid)

def caption(tpl, label, text):
    e = copy.deepcopy(tpl)
    runs = e.findall(q("r"))
    for r in runs[2:]:
        e.remove(r)
    runs[0].find(q("t")).text = label
    runs[1].find(q("t")).text = " " + text
    return add(e)

ntab = [0]
nfig = [0]

def TABLA(titulo, rows, widths, fuente):
    ntab[0] += 1
    caption(T_CAPT, f"Tabla {ntab[0]}.", titulo)
    t = copy.deepcopy(T_TBL)
    src = T_TBL.findall(q("tr"))
    head_tc = src[0].findall(q("tc"))[0]
    body_tc = src[1].findall(q("tc"))[0]
    tr_head = copy.deepcopy(src[0]); tr_body = copy.deepcopy(src[1])
    for tr in (tr_head, tr_body):
        for tc in tr.findall(q("tc")):
            tr.remove(tc)
    for tr in t.findall(q("tr")):
        t.remove(tr)
    grid = t.find(q("tblGrid"))
    for g in list(grid):
        grid.remove(g)
    for w in widths:
        g = etree.SubElement(grid, q("gridCol")); g.set(q("w"), str(w))
    t.find(q("tblPr")).find(q("tblW")).set(q("w"), str(sum(widths)))
    for ri, row in enumerate(rows):
        tr = copy.deepcopy(tr_head if ri == 0 else tr_body)
        for ci, cell in enumerate(row):
            tc = copy.deepcopy(head_tc if ri == 0 else body_tc)
            tc.find(q("tcPr")).find(q("tcW")).set(q("w"), str(widths[ci]))
            p = tc.find(q("p"))
            rpr = base_rpr(p) if ri else copy.deepcopy(p.find(q("r")).find(q("rPr")))
            if ri and ci > 0:
                p.find(q("pPr")).find(q("jc")).set(q("val"), "both")
            if ri:
                kn = p.find(q("pPr")).find(q("keepNext"))
                if kn is not None and ri == len(rows) - 1:
                    p.find(q("pPr")).remove(kn)
            fill_runs(p, cell if ri == 0 or ci > 0 else f"**{cell}**", rpr)
            tr.append(tc)
        t.append(tr)
    add(t)
    FUENTE(fuente)

def FIGURA(fname, width_in, texto, fuente):
    nfig[0] += 1
    p = doc.add_paragraph()           # se agrega al final (antes de sectPr)
    p.add_run().add_picture(os.path.join(FIG, fname), width=Inches(width_in))
    ppr = copy.deepcopy(T_IMG.find(q("pPr")))
    p._p.insert(0, ppr)
    for d in p._p.iter("{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr"):
        d.set("descr", texto)
    caption(T_CAPF, f"Figura {nfig[0]}.", texto + " " + fuente)

def REF(text):
    e = copy.deepcopy(T_BIB)
    rpr = base_rpr(T_BIB)
    lang = rpr.find(q("lang"))
    if lang is not None:
        rpr.remove(lang)
    ppr = e.find(q("pPr"))
    r_in = ppr.find(q("rPr"))
    if r_in is not None:
        ppr.remove(r_in)
    ppr.find(q("ind")).set(q("left"), "709"); ppr.find(q("ind")).set(q("hanging"), "709")
    jc = etree.SubElement(ppr, q("jc")); jc.set(q("val"), "left")
    return add(fill_runs(e, text, rpr))

# ---------------------------------------------------------------- índice (campo TOC; Word lo actualiza)
toc = copy.deepcopy(T_TOC)
for ch in list(toc):
    if ch.tag != q("pPr"):
        toc.remove(ch)
def fld(kind=None, instr=None, text=None):
    r = etree.SubElement(toc, q("r"))
    if kind:
        f = etree.SubElement(r, q("fldChar")); f.set(q("fldCharType"), kind)
    if instr:
        it = etree.SubElement(r, q("instrText")); it.text = instr
        it.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    if text:
        t = etree.SubElement(r, q("t")); t.text = text
fld("begin"); fld(instr=' TOC \\o "1-3" \\h \\z \\u '); fld("separate"); fld(text="(actualizar índice)"); fld("end")
add(toc)

# =================================================================== CONTENIDO
exec(open(os.path.join(HERE, "contenido_pia.py"), encoding="utf-8").read())

doc.save(OUT)
print("guardado", OUT, "tablas", ntab[0], "figuras", nfig[0])
