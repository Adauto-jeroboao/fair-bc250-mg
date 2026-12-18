"""Write the ontology files for Protégé and for the reasoner check (08).

Out: ontology/edgv-hidrografia.owl  ET-EDGV 3.0 layer in RDF/XML (Protégé's default format)
     ontology/wbmg.owl              application ontology in RDF/XML (imports the edgv layer)
     ontology/wbmg-examples.ttl/.owl a small ontology that imports wbmg and holds a few
                                    real water features with all their parts, as OWL
                                    individuals
     ontology/catalog-v001.xml      lets Protégé resolve both imports to the local files
                                    (the w3id.org IRIs are not registered yet)

The examples keep only what IBGE says (edgv:Massa_Dagua, tipoMassaDagua, ...) and the
grouping into water features. The wbo classes that 04_to_rdf.py asserts (wbo:Lake,
wbo:River, ...) are removed, so a reasoner has to infer them from the definitions.
Open ontology/wbmg-examples.owl in Protégé and start HermiT to see the classification,
or run scripts/08_check_reasoner.py.
"""
import pandas as pd
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS

import config
from config import EDGV, GEO, TMD, WBO, WF

ONTO_IRI = URIRef("https://w3id.org/fair-bc250-mg/ontology")
EDGV_IRI = URIRef("https://w3id.org/fair-bc250-mg/edgv")
EXAMPLES_IRI = URIRef("https://w3id.org/fair-bc250-mg/ontology/examples")
EX = Namespace(str(EXAMPLES_IRI) + "#")
EDGV213 = Namespace(config.BASE + "edgv/2.1.3/")

# Water features always included: the two of the report sample (a river with a
# wide stretch and its drainage lines; a lake crossed by a line)
FIXED = ["173986", "154709"]

# Classes 04_to_rdf.py asserts and the ontology defines: left for the reasoner
INFERRED = {WBO.WaterBody, WBO.StandingWaterBody, WBO.Lake, WBO.Reservoir, WBO.WideRiverStretch,
            WBO.AbandonedMeander, WBO.Lagoon, WBO.Bay, WBO.Inlet, WBO.Ocean, WBO.OtherWaterBody,
            WBO.River, WBO.LakeFeature, WBO.ReservoirFeature,
            WBO.ReservoirByGazetteers, WBO.LakeByGazetteers, WBO.RiverByGazetteers}
FEATURE_CLASS_FROM_PARTS = {WBO.River: WBO.WideRiverStretch, WBO.LakeFeature: WBO.Lake,
                            WBO.ReservoirFeature: WBO.Reservoir}

CATALOG = """<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<catalog prefer="public" xmlns="urn:oasis:names:tc:entity:xmlns:xml:catalog">
    <uri name="https://w3id.org/fair-bc250-mg/ontology" uri="wbmg.owl"/>
    <uri name="https://w3id.org/fair-bc250-mg/edgv" uri="edgv-hidrografia.owl"/>
</catalog>
"""


def pick_features(data, df):
    """The fixed features plus, for each water body type present, the smallest
    water feature that holds a named polygon of that type."""
    chosen = [WF[f] for f in FIXED]
    missing = [str(c) for c in chosen if data.value(c, GEO.hasGeometry) is None]
    if missing:  # IBGE ids or the grouping changed after a new download
        raise SystemExit(f"Fixed example features not in the data: {missing}. Update FIXED in 07 and fig3 in 11.")
    named = df[df.nome.notna() & df.tipomassadagua.notna()]
    for _, group in named.groupby("tipomassadagua", sort=True):
        if any(data.value(config.WB[str(f)], WBO.isPartOf) in chosen for f in group.fid):
            continue
        feats = {data.value(config.WB[str(f)], WBO.isPartOf) for f in group.fid}
        chosen.append(min(feats, key=lambda w: (len(list(data.objects(w, WBO.hasPart))), str(w))))
    # and the smallest feature whose class comes only from Wikidata + GeoNames
    by_gazetteers = []
    for wf in data.subjects(WBO.externalClassification, None):
        for cls, part_cls in FEATURE_CLASS_FROM_PARTS.items():
            if (wf, RDF.type, cls) in data and not any(
                    (p, RDF.type, part_cls) in data for p in data.objects(wf, WBO.hasPart)):
                if cls != WBO.River or not any((p, RDF.type, EDGV.Trecho_Drenagem) in data
                                               for p in data.objects(wf, WBO.hasPart)):
                    by_gazetteers.append(wf)
    if by_gazetteers and not set(by_gazetteers) & set(chosen):  # one example is enough
        chosen.append(min(by_gazetteers, key=lambda w: (len(list(data.objects(w, WBO.hasPart))), str(w))))
    return chosen


def copy_resource(data, ex, s, name=None):
    if s is None:
        return
    target = name or s
    for _, p, o in data.triples((s, None, None)):
        if p == RDF.type and o in INFERRED:
            continue
        if p == GEO.asWKT:  # geo:wktLiteral is not an OWL 2 datatype: HermiT rejects it
            continue
        if p == WBO.externalClassification:
            # a blank node in the data; named here so Protégé can show it
            node = EX["classification-" + s.rsplit("/", 1)[-1]]
            copy_resource(data, ex, o, node)
            o = node
        ex.add((target, p, o))
    ex.add((target, RDF.type, OWL.NamedIndividual))


def add_legacy_example(ex):
    """A synthetic ET-EDGV 2.1.3 record, to show how the version mapping works:
    a Trecho_Massa_Dagua of type Rio is classified as a 3.0 Massa_Dagua and as a
    wbo:WideRiverStretch without any 3.0 type being asserted."""
    s = EX.Legacy213RiverStretch
    ex.add((s, RDF.type, OWL.NamedIndividual))
    ex.add((s, RDF.type, EDGV213.Trecho_Massa_Dagua))
    ex.add((s, EDGV.tipoMassaDagua, TMD.Rio))
    ex.add((s, RDFS.label, Literal("Synthetic ET-EDGV 2.1.3 river stretch", lang="en")))
    ex.add((s, RDFS.comment, Literal(
        "Not from the BC250 data: a test individual for the 2.1.3 -> 3.0 mapping.", lang="en")))


def main():
    edgv = Graph().parse(config.ONTOLOGY / "edgv-hidrografia.ttl")
    edgv.serialize(config.ONTOLOGY / "edgv-hidrografia.owl", format="xml", encoding="utf-8")
    onto = Graph().parse(config.ONTOLOGY / "wbmg.ttl")
    onto.serialize(config.ONTOLOGY / "wbmg.owl", format="xml", encoding="utf-8")

    data = Graph().parse(config.PROCESSED / "waterbodies_mg.ttl")
    df = pd.read_csv(config.INTERIM / "waterbodies_mg.csv")
    features = pick_features(data, df)

    ex = Graph()
    for prefix, ns in config.PREFIXES.items():
        ex.bind(prefix, ns)
    ex.bind("edgv213", EDGV213)
    ex.bind("ex", EX)
    ex.add((EXAMPLES_IRI, RDF.type, OWL.Ontology))
    ex.add((EXAMPLES_IRI, OWL.imports, ONTO_IRI))
    ex.add((EXAMPLES_IRI, RDFS.label, Literal("Example water features of Minas Gerais (BC250)", lang="en")))
    ex.add((EXAMPLES_IRI, RDFS.comment, Literal(
        f"{len(features)} real water features with all their polygons and drainage lines, copied from "
        "data/processed/waterbodies_mg.ttl without the wbo classes the converter asserts (a reasoner "
        "infers them) and without WKT literals (geo:wktLiteral is not an OWL 2 datatype).", lang="en")))

    parts = 0
    for wf in features:
        copy_resource(data, ex, wf)
        copy_resource(data, ex, data.value(wf, GEO.hasGeometry))
        for part in data.objects(wf, WBO.hasPart):
            parts += 1
            copy_resource(data, ex, part)
            copy_resource(data, ex, data.value(part, GEO.hasGeometry))
    add_legacy_example(ex)

    ex.serialize(config.ONTOLOGY / "wbmg-examples.ttl", format="turtle", encoding="utf-8")
    ex.serialize(config.ONTOLOGY / "wbmg-examples.owl", format="xml", encoding="utf-8")
    (config.ONTOLOGY / "catalog-v001.xml").write_text(CATALOG, encoding="utf-8")

    print(f"edgv layer: {len(edgv)} triples -> edgv-hidrografia.owl")
    print(f"ontology:   {len(onto)} triples -> wbmg.owl")
    names = [str(data.value(wf, RDFS.label) or wf.rsplit("/", 1)[-1]) for wf in features]
    print(f"examples:   {len(features)} features ({'; '.join(names)}), {parts} parts, {len(ex)} triples")


if __name__ == "__main__":
    main()
