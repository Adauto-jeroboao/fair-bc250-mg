"""Convert the cleaned table to RDF following the model in ontology/wbmg.ttl.

In:  data/interim/waterbodies_mg.csv
     data/interim/wikidata_links.csv   (optional, from 03_link_wikidata.py)
Out: data/processed/waterbodies_mg.ttl
     data/processed/waterbodies_mg_sample.ttl   (a few records, for the report)

Geometry: WKT with the SIRGAS 2000 CRS IRI. GeoSPARQL follows the axis order of
the CRS, and EPSG:4674 is latitude/longitude, so coordinates are written lat lon.
Missing values (IBGE "Desconhecido") produce no triple.
"""
import urllib.parse

import pandas as pd
import shapely
from shapely import wkt
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, PROV, RDF, RDFS, SKOS, XSD

import config
from config import GEO, GEOM, SF, WB

WBO = Namespace("https://w3id.org/fair-bc250-mg/ontology#")

IN_CSV = config.INTERIM / "waterbodies_mg.csv"
LINKS_CSV = config.INTERIM / "wikidata_links.csv"
OUT = config.PROCESSED / "waterbodies_mg.ttl"
SAMPLE = config.PROCESSED / "waterbodies_mg_sample.ttl"

TYPES = {
    "Lago/Lagoa": WBO.Lake,
    "Represa/açude": WBO.Reservoir,
    "Rio": WBO.WideRiverStretch,
    "Meandro abandonado": WBO.AbandonedMeander,
    "Laguna": WBO.Lagoon,
    "Baía": WBO.Bay,
    "Outros": WBO.OtherWaterBody,
}
REGIMES = {
    "Permanente": WBO.Permanent,
    "Permanente com grande variação": WBO.PermanentHighVariation,
    "Temporário": WBO.Temporary,
    "Temporário com leito permanente": WBO.TemporaryPermanentBed,
    "Seco": WBO.Dry,
}
JURISDICTIONS = {"Federal": WBO.Federal, "Estadual": WBO.State}
BOOLS = {"Sim": True, "Não": False}
BOOL_PROPS = {
    "salgada": WBO.isSaline,
    "artificial": WBO.isArtificial,
    "possuitrechodrenagem": WBO.hasDrainageStretch,
}


def source_iri(gml_id):
    """WFS request that returns exactly this feature from IBGE."""
    q = urllib.parse.urlencode({
        "service": "WFS", "version": "2.0.0", "request": "GetFeature",
        "typeNames": config.WATER_LAYER, "featureID": gml_id})
    return URIRef(config.WFS_URL + "?" + q)


def wkt_literal(lonlat_wkt):
    geom = shapely.transform(wkt.loads(lonlat_wkt), lambda c: c[:, ::-1])  # -> lat lon
    text = f"<{config.CRS_IRI}> {wkt.dumps(geom, rounding_precision=7)}"
    return Literal(text, datatype=GEO.wktLiteral)


def add_water_body(g, row, links):
    wb = WB[str(row.fid)]
    geom = GEOM[str(row.fid)]

    g.add((wb, RDF.type, WBO.WaterBody))
    g.add((wb, RDF.type, GEO.Feature))
    if pd.notna(row.tipomassadagua):
        g.add((wb, RDF.type, TYPES[row.tipomassadagua]))
    if pd.notna(row.nome):
        g.add((wb, RDFS.label, Literal(row.nome, lang="pt")))
    g.add((wb, WBO.ibgeFeatureId, Literal(str(row.fid))))
    if pd.notna(row.regime):
        g.add((wb, WBO.hasRegime, REGIMES[row.regime]))
    if pd.notna(row.dominialidade):
        g.add((wb, WBO.hasJurisdiction, JURISDICTIONS[row.dominialidade]))
    for col, prop in BOOL_PROPS.items():
        value = getattr(row, col)
        if pd.notna(value):
            g.add((wb, prop, Literal(BOOLS[value], datatype=XSD.boolean)))
    g.add((wb, GEO.sfWithin, config.MINAS_GERAIS))
    g.add((wb, PROV.wasDerivedFrom, source_iri(row.gml_id)))

    g.add((wb, GEO.hasGeometry, geom))
    g.add((geom, RDF.type, GEO.Geometry))
    g.add((geom, RDF.type, SF.Polygon))
    g.add((geom, GEO.asWKT, wkt_literal(row.wkt)))
    if pd.notna(row.geometriaaproximada):
        g.add((geom, WBO.isApproximate,
               Literal(BOOLS[row.geometriaaproximada], datatype=XSD.boolean)))

    for qid, match in links.get(row.fid, []):
        prop = OWL.sameAs if match == "exact" else SKOS.closeMatch
        g.add((wb, prop, config.WD[qid]))


def load_links():
    if not LINKS_CSV.exists():
        print("no", LINKS_CSV.name, "yet - writing without Wikidata links")
        return {}
    links = {}
    for r in pd.read_csv(LINKS_CSV).itertuples():
        links.setdefault(r.fid, []).append((r.qid, r.match))
    return links


def new_graph():
    g = Graph()
    for prefix, ns in config.PREFIXES.items():
        g.bind(prefix, ns)
    g.bind("wbo", WBO)
    return g


def main():
    df = pd.read_csv(IN_CSV, dtype={"fid": int}, keep_default_na=True)
    links = load_links()

    g = new_graph()
    for row in df.itertuples(index=False):
        add_water_body(g, row, links)

    config.PROCESSED.mkdir(parents=True, exist_ok=True)
    g.serialize(OUT, format="turtle", encoding="utf-8")
    print(f"{len(df)} water bodies, {len(g)} triples -> {OUT}")

    # Sample for the report: two named and one unnamed water body
    sample_rows = pd.concat([df[df.nome.notna()].head(2), df[df.nome.isna()].head(1)])
    s = new_graph()
    for row in sample_rows.itertuples(index=False):
        add_water_body(s, row, links)
    s.serialize(SAMPLE, format="turtle", encoding="utf-8")
    print("sample ->", SAMPLE)


if __name__ == "__main__":
    main()
