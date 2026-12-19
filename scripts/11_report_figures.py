"""Figures for the two-page report (docs/relatorio-professor).

Draws the ontology in the visual style of Protégé's OntoGraf (rounded boxes,
gold class icons, hollow-arrow subclass links, dashed property links), laid out
with Graphviz so the lines do not cross. Labels are the Portuguese labels of
the ontology. Water body (Massa d'água) and Spatial object are highlighted.

Out: docs/relatorio-professor/figuras/fig{1,2,3}-*.pdf and .png
Needs Graphviz's dot on PATH or at C:\\Program Files\\Graphviz\\bin\\dot.exe.
"""
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "relatorio-professor" / "figuras"
SPREAD = 1.45   # scales the manual positions to fit the larger fonts
DOT = shutil.which("dot") or r"C:\Program Files\Graphviz\bin\dot.exe"

FONT = "Helvetica"
SUB = '#6F9CC9'          # OntoGraf "has subclass" blue
GEOM = '#E0803A'         # property arcs
TYPE = '#B8A019'
PART = '#9B3FC4'
LINK = '#3A9A5B'

HEAD = f"""digraph G {{
  graph [rankdir=TB, splines=spline, nodesep=0.25, ranksep=0.45, fontname="{FONT}", bgcolor="white", pad=0.15];
  node  [shape=box, style="rounded,filled", fillcolor="#EEEEF8:#D3D3E8", gradientangle=270,
         color="#8A8AB0", penwidth=1.0, fontname="{FONT}", fontsize=17, margin="0.14,0.06", height=0.4];
  edge  [color="{SUB}", arrowhead=onormal, arrowsize=1.1, penwidth=1.4, fontname="{FONT}", fontsize=15];
"""


def at(x, y):
    """Fixed position in inches (manual layout, as arranged by hand in OntoGraf)."""
    return f', pos="{x * SPREAD:.2f},{y * SPREAD:.2f}!"'


def cls(nid, label, key=False, note=None, pos=""):
    """A class node: gold dot + label; key=True draws it larger and highlighted."""
    icon = '<FONT FACE="Segoe UI Symbol" COLOR="#D4A017">&#9679;</FONT> '
    text = f'{icon}<B>{label}</B>' if key else f'{icon}{label}'
    if note:
        text += f'<BR/><FONT POINT-SIZE="13" COLOR="#555555">{note}</FONT>'
    extra = ', fillcolor="#FFF6D5:#F2DC8C", color="#B8860B", penwidth=3, fontsize=21' if key else ''
    return f'  {nid} [label=<{text}>{extra}{pos}];\n'


def ind(nid, label, note=None, key=False, pos=""):
    """An individual node: purple diamond, as in OntoGraf; key=True highlights it."""
    icon = f'<FONT FACE="Segoe UI Symbol" COLOR="{PART}">&#9670;</FONT> '
    text = f'{icon}<B>{label}</B>' if key else f'{icon}{label}'
    if note:
        text += f'<BR/><FONT POINT-SIZE="13" COLOR="#555555">{note}</FONT>'
    style = (', fillcolor="#FFF6D5:#F2DC8C", color="#B8860B", penwidth=3, fontsize=19' if key
             else ', fillcolor="#F6EEFB:#E3D3EE", color="#9B7FB5"')
    return f'  {nid} [label=<{text}>{style}{pos}];\n'


def prop(a, b, label, color, dir_=True, constraint=True, extra=""):
    """A property arc: dashed, coloured, label on a white background so it never sits on a line."""
    arrow = "normal" if dir_ else "none"
    c = ("" if constraint else ", constraint=false") + extra
    lab = (f'<<TABLE BORDER="0" CELLBORDER="0" CELLPADDING="1" BGCOLOR="white"><TR><TD>'
           f'<FONT COLOR="{color}">{label}</FONT></TD></TR></TABLE>>')
    return f'  {a} -> {b} [label={lab}, style=dashed, color="{color}", arrowhead={arrow}{c}];\n'


ISA = (f'<<TABLE BORDER="0" CELLBORDER="0" CELLPADDING="1" BGCOLOR="white"><TR><TD>'
       f'<FONT COLOR="{SUB}">é um tipo de</FONT></TD></TR></TABLE>>')


def isa(parent, children, x=None, y=None):
    """Subclass link, drawn from the subclasses to the superclass and named "é um tipo de".

    Several subclasses of one class share one arrow, as in UML: their lines meet at a
    point (x, y) and a single named arrow goes from there to the superclass.
    """
    if len(children) == 1:
        return f'  {children[0]} -> {parent} [label={ISA}];\n'
    j = f"j_{parent}"
    out = f'  {j} [shape=point, width=0.07, color="{SUB}", label=""{at(x, y)}];\n'
    out += "".join(f'  {c} -> {j} [arrowhead=none];\n' for c in children)
    return out + f'  {j} -> {parent} [label={ISA}];\n'


def fig1():
    s = HEAD.replace("rankdir=TB,", "layout=neato, splines=line, overlap=true,")
    s += cls("so", "Objeto espacial", key=True, pos=at(7.6, 5.0))
    s += cls("feat", "Feição", pos=at(5.5, 4.0))
    s += cls("geom", "Geometria", pos=at(10.3, 4.0))
    s += cls("esc", "Escala-padrão", note="6 escalas, de 1:1.000.000 a 1:25.000", pos=at(10.3, 3.0))
    s += cls("wb", "Massa d'água", key=True, note="1.3.12 · geometria: 1 polígono", pos=at(5.5, 3.0))
    s += cls("td", "Trecho de drenagem", note="1.3.19 · geometria: 1 linha", pos=at(8.05, 3.0))
    s += cls("bar", "Barragem", note="1.3.3 · ponto, linha ou polígono", pos=at(3.2, 3.0))
    s += cls("ef", "Elemento fisiográfico", note="1.6.9", pos=at(1.0, 3.0))
    s += cls("tmd", "Tipo de massa d'água", note="lista de códigos (SKOS)", pos=at(6.4, 1.9))
    s += cls("efn", "Elemento fisiográfico natural", pos=at(1.0, 2.0))
    s += cls("afa", "Alteração fisiográfica antrópica", pos=at(3.6, 2.0))
    s += cls("ilha", "Ilha", pos=at(1.0, 1.1))
    s += cls("cv", "Canal ou vala", pos=at(3.6, 1.1))
    s += cls("canal", "Canal", pos=at(3.0, 0.3)) + cls("vala", "Vala", pos=at(4.2, 0.3))
    s += isa("so", ["feat", "geom"], 7.6, 4.5)
    s += isa("feat", ["ef", "bar", "wb", "td"], 5.5, 3.6)
    s += isa("ef", ["efn", "afa"], 1.0, 2.5)
    s += isa("efn", ["ilha"]) + isa("afa", ["cv"])
    s += isa("cv", ["canal", "vala"], 3.6, 0.72)
    s += prop("feat", "geom", "tem geometria", GEOM)
    s += prop("geom", "esc", "escala prevista", TYPE)
    s += prop("wb", "td", "contém", PART)
    s += prop("wb", "tmd", "tipo de massa d'água", TYPE)
    return s + "}\n"


def fig2():
    s = HEAD.replace("rankdir=TB,", "layout=neato, splines=line, overlap=true,")
    s += cls("so", "Objeto espacial", key=True, pos=at(5.6, 4.4))
    s += cls("feat", "Feição", pos=at(5.6, 3.5))
    s += cls("ext", "Classificação externa", note="Wikidata P31 + código GeoNames", pos=at(1.7, 3.5))
    s += cls("wf", "Feição hídrica", note="o rio ou lago inteiro;<BR/>partes: massas d'água e trechos de drenagem",
             pos=at(1.7, 2.45))
    s += cls("wb", "Massa d'água", key=True, note="ET-EDGV 1.3.12 ≡ WaterBody", pos=at(6.4, 2.5))
    s += cls("rio", "Rio", pos=at(0.3, 1.3))
    s += cls("lf", "Lago (feição)", pos=at(1.45, 1.3))
    s += cls("rf", "Represa (feição)", pos=at(3.05, 1.3))
    s += cls("lago", "Lago ou lagoa", note="tipo = Lago ou lagoa", pos=at(4.8, 1.3))
    s += cls("rep", "Represa/açude", note="tipo = Represa/açude", pos=at(6.5, 1.3))
    s += cls("wrs", "Rio (massa d'água)", note="tipo = Rio", pos=at(8.25, 1.3))
    s += cls("out", "Laguna, Meandro<BR/>abandonado, Baía, Enseada,<BR/>Oceano, Outros", pos=at(10.75, 1.3))
    s += isa("so", ["feat"])
    s += isa("feat", ["wf", "wb"], 5.6, 3.0)
    s += isa("wf", ["rio", "lf", "rf"], 1.7, 1.85)
    s += isa("wb", ["lago", "rep", "wrs", "out"], 6.4, 1.9)
    s += prop("wf", "wb", "tem parte", PART)
    s += prop("wf", "ext", "classificação externa", LINK)
    return s + "}\n"


def fig3():
    s = HEAD.replace("rankdir=TB,", "layout=neato, splines=line, overlap=true,")
    s += ind("wb", "wb:204034  Lagoa dos Ingleses", key=True,
             note="Massa d'água · tipo Laguna · regime Permanente", pos=at(5.3, 2.7))
    s += ind("wf", "wf:204034  Lagoa dos Ingleses", note="Feição hídrica → inferida Represa (feição)",
             pos=at(1.8, 1.5))
    s += ind("g0", "wfgeom:204034", note="coleção de geometrias", pos=at(5.3, 1.55))
    s += ind("cl", "classificação externa", note="Wikidata: reservatório · GeoNames: H.RSV", pos=at(5.3, 0.8))
    s += cls("wd", "wd:Q10315820", note="item do Wikidata", pos=at(1.8, 0.3))
    s += ind("ds", "ds:14220221", note="Trecho de drenagem", pos=at(9.4, 3.8))
    s += ind("g1", "geom:204034", note="Polígono · escala prevista 1:250.000", pos=at(9.4, 3.05))
    s += cls("mg", "wd:Q39109", note="Minas Gerais", pos=at(9.4, 2.3))
    s += cls("ibge", "WFS do IBGE", note="registro de origem", pos=at(9.4, 1.05))
    attrs = [("nome", "Lagoa dos Ingleses"), ("ibgeFeatureId", "204034"), ("tipoMassaDagua", "Laguna"),
             ("regime", "Permanente"), ("salgada", "Não"), ("geometriaAproximada", "Não"),
             ("possuiTrechoDrenagem", "Não")]
    rows = "".join(f'<TR><TD ALIGN="LEFT"><FONT COLOR="#555555">{k}</FONT></TD><TD ALIGN="LEFT">{v}</TD></TR>'
                   for k, v in attrs)
    rows += ('<TR><TD ALIGN="LEFT" COLSPAN="2"><FONT POINT-SIZE="12" COLOR="#777777">artificial e dominialidade: '
             'desconhecidos no IBGE, não gravados</FONT></TD></TR>')
    s += (f'  at [shape=plain, style="", label=<<TABLE BORDER="1" COLOR="#9B7FB5" CELLBORDER="0" CELLSPACING="0" '
          f'CELLPADDING="3" BGCOLOR="#FBF8FD"><TR><TD COLSPAN="2"><B>atributos (valores)</B></TD></TR>{rows}'
          f'</TABLE>>, fontsize=14{at(1.6, 3.75)}];\n')
    s += prop("wb", "at", "atributos da ET-EDGV", TYPE)
    s += prop("wf", "wb", "tem parte", PART)
    s += prop("wf", "g0", "tem geometria", GEOM)
    s += prop("wf", "cl", "classificação externa", LINK)
    s += prop("wf", "wd", "skos:closeMatch", LINK)
    s += prop("wb", "ds", "contém trecho de drenagem", PART)
    s += prop("wb", "g1", "tem geometria", GEOM)
    # computed from the geometry and the IBGE state boundary: sfWithin for this polygon
    # (sfIntersects when a geometry intersects (crosses or touches) the border, none when it lies outside)
    s += prop("wb", "mg", "geo:sfWithin (calculado)", LINK)
    s += prop("wb", "ibge", "prov:wasDerivedFrom", TYPE, extra=", tailport=s")   # leaves from below, clear of sfWithin
    return s + "}\n"


def render(name, src):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.dot").write_text(src, encoding="utf-8")
    for fmt in ("pdf", "png"):
        args = [DOT, f"-T{fmt}", "-o", str(OUT / f"{name}.{fmt}")]
        if fmt == "png":
            args.insert(1, "-Gdpi=200")
        subprocess.run(args, input=src.encode("utf-8"), check=True)
    print("->", OUT / f"{name}.pdf")


if __name__ == "__main__":
    render("fig1-camada-edgv", fig1())
    render("fig2-camada-aplicacao", fig2())
    render("fig3-exemplo-rdf", fig3())
