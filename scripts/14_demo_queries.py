"""
14_demo_queries.py

Demo that the data answer the project's question, "where do I find a lake or a
river?", without knowing the WFS layer name or the attribute codes. Loads the
complete dataset and the two ontologies with rdflib, runs four SPARQL queries,
prints the answers and writes CSV files that QGIS opens as map layers.

  1. lakes counted by the ET-EDGV route (Massa_Dagua with tipoMassaDagua =
     LagoOuLagoa) and by the application class wbo:Lake: the counts must match;
  2. every lake with its name and geometry          -> lakes_mg.csv
  3. one river, whole, by its name: its water body polygons and drainage lines
                                                    -> river_polygons.csv, river_lines.csv
  4. one lake with its Wikidata and GeoNames links and its source record in the IBGE WFS.

The CSV geometry is plain WKT in longitude-latitude order (GeoSPARQL keeps the
EPSG:4674 latitude-longitude order and a CRS prefix, which QGIS does not read).
In QGIS: Layer > Add Layer > Delimited Text Layer, geometry "Well Known Text
(WKT)" from the column wkt, CRS EPSG:4674 (SIRGAS 2000). One file per layer.

Usage:
    python 14_demo_queries.py ["Rio das Velhas"]

Out: data/demo/*.csv (not in git; rerun to recreate)
"""
import csv
import sys
import time
from pathlib import Path

import shapely
from rdflib import Graph, Literal

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "demo"
RIVER = sys.argv[1] if len(sys.argv) > 1 else "Rio das Velhas"

PREFIXES = """
PREFIX edgv: <https://w3id.org/fair-bc250-mg/edgv/3.0/>
PREFIX tmd:  <https://w3id.org/fair-bc250-mg/edgv/3.0/Tipo_Massa_Dagua/>
PREFIX wbo:  <https://w3id.org/fair-bc250-mg/ontology#>
PREFIX geo:  <http://www.opengis.net/ont/geosparql#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX prov: <http://www.w3.org/ns/prov#>
"""

LAKES_BOTH_ROUTES = """
SELECT ?route (COUNT(DISTINCT ?wb) AS ?lakes) WHERE {
  { BIND("ET-EDGV: Massa_Dagua with tipoMassaDagua = LagoOuLagoa" AS ?route)
    ?wb a edgv:Massa_Dagua ; edgv:tipoMassaDagua tmd:LagoOuLagoa . }
  UNION
  { BIND("Application ontology: ?x a wbo:Lake" AS ?route)
    ?wb a wbo:Lake . }
} GROUP BY ?route"""

LAKES_WITH_GEOMETRY = """
SELECT ?lake ?name ?wkt WHERE {
  ?lake a wbo:Lake ; geo:hasGeometry/geo:asWKT ?wkt .
  OPTIONAL { ?lake edgv:nome ?name }
}"""

RIVER_PARTS = """
SELECT ?river ?part ?class ?wkt WHERE {
  ?river a wbo:River ; rdfs:label ?riverName ; wbo:hasPart ?part .
  ?part a ?class ; geo:hasGeometry/geo:asWKT ?wkt .
  FILTER (?class IN (edgv:Massa_Dagua, edgv:Trecho_Drenagem))
}"""

LAKE_LINKS = """
SELECT ?feature ?wikidata ?wikidataClass ?geonames ?ibgeSource WHERE {
  ?feature a wbo:LakeFeature ; rdfs:label "Lagoa Santa"@pt ; skos:closeMatch ?wikidata ;
           wbo:externalClassification ?ec ; wbo:hasPart ?part .
  ?ec wbo:wikidataClass ?wikidataClass ; wbo:geonamesFeature ?geonames .
  ?part prov:wasDerivedFrom ?ibgeSource .
}"""


def wkt_for_qgis(literal):
    """GeoSPARQL WKT -> plain WKT in lon/lat (drops the <CRS> prefix, swaps EPSG:4674 lat/lon)."""
    text = str(literal)
    if text.startswith("<"):
        text = text.split(">", 1)[1].strip()
    return shapely.transform(shapely.from_wkt(text), lambda c: c[:, ::-1]).wkt


def save(name, header, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    print(f"  -> {(OUT / name).relative_to(ROOT)} ({len(rows)} rows)")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    g = Graph()
    for path in ("data/processed/waterbodies_mg.ttl", "ontology/edgv-hidrografia.ttl", "ontology/wbmg.ttl"):
        g.parse(ROOT / path)
    print(f"Graph loaded: {len(g):,} triples in {time.perf_counter() - start:.1f} s")

    print("\n[1] Lakes: ET-EDGV route vs application class")
    for r in g.query(PREFIXES + LAKES_BOTH_ROUTES):
        print(f"  {r.route}: {r.lakes}")

    print("\n[2] Every lake with its geometry")
    rows = list(g.query(PREFIXES + LAKES_WITH_GEOMETRY))
    print(f"  {len(rows)} lakes, {sum(1 for r in rows if r.name)} with a name")
    save("lakes_mg.csv", ["iri", "name", "wkt"],
         [[str(r.lake), str(r.name or ""), wkt_for_qgis(r.wkt)] for r in rows])

    print(f"\n[3] Every part of the {RIVER}")
    rows = list(g.query(PREFIXES + RIVER_PARTS, initBindings={"riverName": Literal(RIVER, lang="pt")}))
    print(f"  wbo:River features named '{RIVER}': {len({r.river for r in rows})}")
    for cls, name in (("Massa_Dagua", "river_polygons.csv"), ("Trecho_Drenagem", "river_lines.csv")):
        save(name, ["river", "part", "wkt"],
             [[str(r.river), str(r.part), wkt_for_qgis(r.wkt)] for r in rows if str(r["class"]).endswith(cls)])

    print("\n[4] Lagoa Santa: external links and provenance")
    for r in g.query(PREFIXES + LAKE_LINKS):
        for key in ("feature", "wikidata", "wikidataClass", "geonames", "ibgeSource"):
            print(f"  {key}: {r[key]}")


if __name__ == "__main__":
    main()
