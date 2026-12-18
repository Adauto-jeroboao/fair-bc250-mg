"""Write docs/term-mapping.md: every ET-EDGV term we use, where it comes from, and
what it maps to in our ontology and in external vocabularies.

In:  ontology/edgv-hidrografia.ttl, ontology/wbmg.ttl, scripts/04_to_rdf.py (value tables)
Out: docs/term-mapping.md

The table is generated from the ontologies, so a term added to them appears here
on the next run. Run after editing either ontology.
"""
import importlib.util
import time

from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SKOS

import config
from config import EDGV, JUR, REG, TMD, TTD, WBO

OUT = config.ROOT / "docs" / "term-mapping.md"
EDGV213 = Namespace(config.BASE + "edgv/2.1.3/")
AUX = Namespace(EDGV + "Auxiliar/")
DCT_REPLACED = URIRef("http://purl.org/dc/terms/isReplacedBy")

# prefix, namespace, column of the external vocabulary table
EXTERNAL = [
    ("envo", "http://purl.obolibrary.org/obo/ENVO_", "ENVO"),
    ("gn", "https://www.geonames.org/ontology#", "GeoNames"),
    ("wd", "http://www.wikidata.org/entity/", "Wikidata"),
    ("inspire", "http://inspire.ec.europa.eu/featureconcept/", "INSPIRE"),
    ("hp", "http://inspire.ec.europa.eu/codelist/HydrologicalPersistenceValue/", "INSPIRE"),
    ("origin", "http://inspire.ec.europa.eu/codelist/OriginValue/", "INSPIRE"),
    ("inspire-codelist", "http://inspire.ec.europa.eu/codelist/", "INSPIRE"),
    ("topo", "http://data.ign.fr/def/topo#", "IGN topo"),
    ("whow", "https://w3id.org/whow/onto/hydrography/", "WHOW"),
    ("hyf", "https://www.opengis.net/def/schema/hy_features/hyf/", "HY_Features"),
]
COLUMNS = ["ENVO", "GeoNames", "Wikidata", "INSPIRE", "IGN topo", "WHOW", "HY_Features"]
OURS = [("edgv213:", str(EDGV213)), ("tmd:", str(TMD)), ("reg:", str(REG)), ("jur:", str(JUR)),
        ("aux:", str(AUX)), ("ttd:", str(TTD)), ("edgv:", str(EDGV)), ("wbo:", str(WBO))]
# how each mapping property is shown
MATCH = {SKOS.exactMatch: "=", SKOS.closeMatch: "≈", SKOS.broadMatch: "↑",
         SKOS.narrowMatch: "↓", RDFS.subClassOf: "⊑", OWL.equivalentClass: "≡", RDFS.seeAlso: "see"}


def load():
    g = Graph()
    for name in ("edgv-hidrografia.ttl", "wbmg.ttl"):
        g.parse(config.ONTOLOGY / name)
    return g


def curie(iri):
    s = str(iri)
    for prefix, ns, _ in EXTERNAL:
        if s.startswith(ns):
            return f"[{prefix}:{s[len(ns):]}]({s})"
    for prefix, ns in OURS:
        if s.startswith(ns):
            return f"`{prefix}{s[len(ns):]}`"
    for prefix, ns in (("geo:", str(config.GEO)), ("sf:", str(config.SF)),
                       ("xsd:", "http://www.w3.org/2001/XMLSchema#"),
                       ("qudt-qk:", "http://qudt.org/vocab/quantitykind/"),
                       ("pato:", "http://purl.obolibrary.org/obo/PATO_")):
        if s.startswith(ns):
            return f"`{prefix}{s[len(ns):]}`"
    return f"`{s}`"


def vocab(iri):
    s = str(iri)
    for _, ns, column in EXTERNAL:
        if s.startswith(ns):
            return column
    return None


def label(g, s, lang):
    for p in (RDFS.label, SKOS.prefLabel):
        for o in g.objects(s, p):
            if getattr(o, "language", None) == lang:
                return str(o)
    return ""


def first(g, s, p, default=""):
    o = g.value(s, p)
    return str(o) if o is not None else default


def external(g, s):
    """External mappings of s, grouped by vocabulary column: {column: ["≈ gn:H.LK", ...]}"""
    out = {}
    for p, sym in MATCH.items():
        for o in g.objects(s, p):
            col = vocab(o) if isinstance(o, URIRef) else None
            if col:
                out.setdefault(col, []).append(f"{sym} {curie(o)}")
    return out


def ext_cells(g, *subjects):
    merged = {}
    for s in subjects:
        for col, items in external(g, s).items():
            merged.setdefault(col, []).extend(items)
    return [", ".join(merged.get(c, [])) or "" for c in COLUMNS]


def defined_by_code(g, prop):
    """{code: class} for wbo classes defined as WaterBody ⊓ prop hasValue code."""
    out = {}
    for cls, eq in g.subject_objects(OWL.equivalentClass):
        if not isinstance(eq, BNode):
            continue
        lst = g.value(eq, OWL.intersectionOf)
        if lst is None:
            continue
        for member in g.items(lst):
            if g.value(member, OWL.onProperty) == prop and g.value(member, OWL.hasValue) is not None:
                out[g.value(member, OWL.hasValue)] = cls
    return out


def multiplicity(g, cls, prop):
    for r in g.objects(cls, RDFS.subClassOf):
        if g.value(r, OWL.onProperty) == prop:
            if g.value(r, OWL.cardinality) is not None:
                return str(g.value(r, OWL.cardinality))
            if g.value(r, OWL.maxCardinality) is not None:
                return "0.." + str(g.value(r, OWL.maxCardinality))
    return ""


def row(cells):
    return "| " + " | ".join(c.replace("|", "\\|").replace("\n", " ") for c in cells) + " |"


def header(cols):
    return [row(cols), "|" + "---|" * len(cols)]


def source(g, s):
    return first(g, s, SKOS.editorialNote).replace("[ANEXOS]", "ANEXOS").replace(
        "[ADGV3]", "ADGV 3.0").replace("[ADGV213]", "ADGV 2.1.3")


def ibge_values():
    spec = importlib.util.spec_from_file_location("to_rdf", config.ROOT / "scripts" / "04_to_rdf.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = {}
    for table in (mod.TYPES, mod.REGIMES, mod.JURISDICTIONS, mod.DRAINAGE_TYPES):
        for value, target in table.items():
            code = target[0] if isinstance(target, tuple) else target
            out.setdefault(code, []).append(f'"{value}"')
    return out


def section_classes(g):
    md = ["## 1. Classes", "",
          "ET-EDGV 3.0 classes encoded in `ontology/edgv-hidrografia.ttl` (\"é um tipo de\" = "
          "`rdfs:subClassOf`), the application class that corresponds to each, and external "
          "equivalents. Massa_Dagua and Trecho_Drenagem are in the data; the others are encoded "
          "because the data or the rules refer to them.", ""]
    md += header(["ET-EDGV 3.0 class", "No.", "Is a kind of", "Source", "Application class",
                  *COLUMNS])
    classes = sorted((s for s in g.subjects(RDF.type, OWL.Class)
                      if isinstance(s, URIRef) and str(s).startswith(str(EDGV))
                      and g.value(s, SKOS.notation) is not None),
                     key=lambda s: [int(x) for x in str(g.value(s, SKOS.notation)).split(".")])
    for c in classes:
        supers = [curie(o) for o in g.objects(c, RDFS.subClassOf) if isinstance(o, URIRef)]
        app = [s for s in g.subjects(OWL.equivalentClass, c) if str(s).startswith(str(WBO))]
        md.append(row([f"{curie(c)}<br>{label(g, c, 'pt')}", first(g, c, SKOS.notation),
                       ", ".join(supers) or "-", source(g, c),
                       ", ".join(f"≡ {curie(a)}" for a in app) or "-",
                       *ext_cells(g, c, *app)]))
    return md


def section_attributes(g):
    md = ["## 2. Attributes", "",
          "Attributes of Massa_Dagua and Trecho_Drenagem. Multiplicity as in the ET-EDGV "
          "attribute tables (encoded as OWL cardinality restrictions). Auxiliar (Sim / Não / "
          "Desconhecido) becomes `xsd:boolean`; Desconhecido is left out (open world).", ""]
    md += header(["Attribute", "Label (pt)", "Class", "Multiplicity", "Range / code list",
                  "Source", "External"])
    props = sorted((s for s in g.subjects(RDF.type, None)
                    if str(s).startswith(str(EDGV)) and isinstance(s, URIRef)
                    and (s, RDF.type, OWL.ObjectProperty) in g or (s, RDF.type, OWL.DatatypeProperty) in g),
                   key=str)
    props = [p for p in dict.fromkeys(props) if str(p).startswith(str(EDGV))]
    for p in props:
        classes = [c for c in (EDGV.Massa_Dagua, EDGV.Trecho_Drenagem) if multiplicity(g, c, p)]
        if not classes:
            dom = g.value(p, RDFS.domain)
            classes = [dom] if isinstance(dom, URIRef) else []
        cls_cell = ", ".join(curie(c) for c in classes) or "-"
        mult = ", ".join(multiplicity(g, c, p) for c in classes if multiplicity(g, c, p)) or "-"
        rng = g.value(p, RDFS.range)
        ext = [f"⊑ {curie(o)}" for o in g.objects(p, RDFS.subPropertyOf)]
        ext += [f"see {curie(o)}" for o in g.objects(p, RDFS.seeAlso)]
        md.append(row([curie(p), label(g, p, "pt"), cls_cell, mult,
                       curie(rng) if rng is not None else "-", source(g, p) or "-",
                       ", ".join(ext)]))
    return md


def section_types(g, values):
    by_code = defined_by_code(g, EDGV.tipoMassaDagua)
    md = ["## 3. Tipo_Massa_Dagua (code list 3.113) and the classes it defines", "",
          "Each value defines an application class: `wbo:Lake ≡ wbo:WaterBody ⊓ "
          "∃edgv:tipoMassaDagua.{tmd:LagoOuLagoa}`. A reasoner classifies every polygon from "
          "its ET-EDGV value (checked with HermiT, `docs/reasoner-check.txt`). "
          "The external columns list the mappings of that class.", ""]
    md += header(["Code value", "IBGE value in the WFS", "Defines", *COLUMNS])
    for code in sorted(g.subjects(SKOS.inScheme, URIRef(str(TMD))), key=str):
        cls = by_code.get(code)
        md.append(row([f"{curie(code)}<br>{label(g, code, 'pt')}",
                       ", ".join(values.get(code, [])) or ("not written (= unknown)" if str(code).endswith("Desconhecido") else "-"),
                       curie(cls) if cls else "-",
                       *(ext_cells(g, cls) if cls else [""] * len(COLUMNS))]))
    return md


def section_other_lists(g, values):
    md = ["## 4. Other code lists", ""]
    md += header(["Code list", "Value", "Label (en)", "IBGE value in the WFS", "External"])
    for scheme, name in ((REG, "Regime 3.47"), (JUR, "Jurisdicao 3.29"),
                         (TTD, "Tipo_Trecho_Drenagem 3.141"), (AUX, "Auxiliar 3.4")):
        for code in sorted(g.subjects(SKOS.inScheme, URIRef(str(scheme))), key=str):
            ext = [f"{MATCH[p]} {curie(o)}" for p in MATCH for o in g.objects(code, p)]
            ibge = ", ".join(values.get(code, []))
            if scheme == AUX:
                ibge = {"Sim": "true", "Nao": "false"}.get(str(code).rsplit("/", 1)[-1], "not written")
                ibge = f"`{ibge}`" if ibge != "not written" else ibge
            elif not ibge and str(code).endswith(("Desconhecido", "Desconhecida")):
                ibge = "not written (= unknown)"
            md.append(row([name, f"{curie(code)}<br>{label(g, code, 'pt')}", label(g, code, "en"),
                           ibge, ", ".join(ext)]))
    return md


def section_application(g):
    md = ["## 5. Application terms with no ET-EDGV 3.0 class", "",
          "ET-EDGV 3.0 has no class for a whole river or lake (2.1.3 had Curso_Dagua). "
          "These terms answer the question \"where do I find a river or a lake?\".", ""]
    md += header(["Term", "Label (pt)", "Definition", "ET-EDGV 2.1.3", *COLUMNS])
    terms = [WBO.WaterFeature, WBO.River, WBO.LakeFeature, WBO.ReservoirFeature,
             WBO.StandingWaterBody, WBO.hasPart, WBO.isPartOf, WBO.impoundedBy, WBO.ibgeFeatureId]
    for t in terms:
        old = [curie(s) for s in g.subjects(DCT_REPLACED, t)]
        old += [f"≈ {curie(o)}" for o in g.objects(t, SKOS.closeMatch) if str(o).startswith(str(EDGV213))]
        md.append(row([curie(t), label(g, t, "pt"), first(g, t, SKOS.definition),
                       (", ".join(old) + (" (replaced by this term)" if any(g.subjects(DCT_REPLACED, t)) else "")) or "-",
                       *ext_cells(g, t)]))
    md += ["", "### 5.1 Feature type from Wikidata and GeoNames", "",
           "Evidence for features that IBGE left without a type (Furnas, Tres Marias). "
           "A *ByGazetteers class holds only when both sources agree; the IBGE value is never changed.", ""]
    md += header(["Term", "Label (pt)", "Definition"])
    for t in [WBO.ExternalClassification, WBO.externalClassification, WBO.wikidataItem,
              WBO.wikidataClass, WBO.geonamesFeature, WBO.geonamesFeatureCode,
              WBO.ReservoirByGazetteers, WBO.LakeByGazetteers, WBO.RiverByGazetteers]:
        md.append(row([curie(t), label(g, t, "pt"), first(g, t, SKOS.definition)]))
    return md


def section_versions(g):
    md = ["## 6. ET-EDGV 2.1.3 terms and their 3.0 replacements", "",
          "Version 3.0 is normative (BC250 2025 follows it). The 2.1.3 terms that were merged, "
          "renamed or dropped are kept as `owl:deprecated` in the `edgv213:` namespace, each with "
          "its replacement (`dct:isReplacedBy`) and, where possible, an axiom that maps old data "
          "to the new classes.", ""]
    md += header(["2.1.3 term", "No.", "Replaced by", "What changed", "Source"])
    for t in sorted({s for s in g.subjects() if isinstance(s, URIRef) and str(s).startswith(str(EDGV213))},
                    key=str):
        repl = [curie(o) for o in g.objects(t, DCT_REPLACED)]
        md.append(row([f"{curie(t)}<br>{label(g, t, 'pt')}", first(g, t, SKOS.notation, "-"),
                       ", ".join(repl) or "-", first(g, t, SKOS.changeNote), source(g, t)]))
    return md


def main():
    g = load()
    values = ibge_values()
    md = ["# Term mapping: ET-EDGV hydrography → ontology → external vocabularies", "",
          f"*Generated by `scripts/10_term_mapping.py` on {time.strftime('%Y-%m-%d')} from "
          "`ontology/edgv-hidrografia.ttl` and `ontology/wbmg.ttl`. Do not edit by hand.*", "",
          "**Sources.** ANEXOS = ET-EDGV 3.0, 1ª Parte, Anexos (CONCAR, 2017); "
          "ADGV 3.0 = ET-ADGV 3.0 (DSG, 2018); ADGV 2.1.3 = ET-ADGV 2.1.3 (DSG, 2011). "
          "Pages are PDF pages.", "",
          "**Match symbols.** ≡ `owl:equivalentClass` · ⊑ `rdfs:subClassOf` (the external class is "
          "broader and its axioms apply) · = `skos:exactMatch` · ≈ `skos:closeMatch` · "
          "↑ `skos:broadMatch` (the external concept is broader) · see `rdfs:seeAlso`.", "",
          "**Prefixes.** `edgv:` ET-EDGV 3.0 layer; `edgv213:` ET-EDGV 2.1.3 terms; `tmd:`, `reg:`, "
          "`jur:`, `aux:`, `ttd:` its code lists; `wbo:` application ontology. External: "
          "envo = ENVO, gn = GeoNames, wd = Wikidata, inspire / hp / origin = INSPIRE Hydrography "
          "feature concepts and code lists, topo = IGN France topographic ontology, whow = WHOW "
          "Hydrography, hyf = OGC HY_Features. Why these vocabularies: "
          "`docs/decisoes-ontologias.md`.", ""]
    for section in (section_classes(g), section_attributes(g), section_types(g, values),
                    section_other_lists(g, values), section_application(g), section_versions(g)):
        md += section + [""]
    OUT.write_text("\n".join(md), encoding="utf-8")
    print("->", OUT.relative_to(config.ROOT))


if __name__ == "__main__":
    main()
