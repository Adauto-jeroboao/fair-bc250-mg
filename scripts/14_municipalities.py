"""Cross the water bodies, drainage lines and water features with the municipalities of Minas Gerais.

In:  data/raw/CCAR_BC250_2025_lml_unidade_federacao_a.gml   (IBGE BC250 2025, the state)
     data/raw/CCAR_BC250_2025_lml_municipio_a.gml   (IBGE BC250 2025, 853 municipalities)
     data/interim/waterbodies_mg.csv, data/interim/drainage_mg.csv
     data/interim/municipality_links.csv   (Wikidata item per IBGE code; fetched when missing)
Out: data/processed/municipalities_mg.ttl

The file adds to data/processed/waterbodies_mg.ttl and does not repeat it:
 - each municipality (edgv:Municipio) with its name, IBGE code, geometry, Wikidata item
   and IBGE source record;
 - the state itself (edgv:Unidade_Federacao, = wd:Q39109) with its boundary, the one used for
   the relation to Minas Gerais, so that relation can be computed again from the data;
 - the relation of every water body, drainage line and water feature to the
   municipalities, with the GeoSPARQL properties used for the state (see 04_to_rdf.py):
   geo:sfWithin the one municipality that holds it entirely; otherwise geo:sfIntersects
   each municipality that holds a piece of it (a surface for a polygon, a length for a
   line). A resource that only touches a municipality at a point, or a polygon that only
   shares an edge with it, gets no relation to it. Pieces under about 1 m (or 1 m2) are
   ignored too: rivers are often the border, and where a line meets it the two drawings
   differ by millimetres (641 of the pieces are 10 cm or shorter; BC250 is 1:250,000).

A water feature is within a municipality when all its parts are; otherwise it intersects
every municipality its parts are related to, so the relation can be repeated from the
published triples. Municipalities of the neighbouring states are not in the data.
"""
import csv
import importlib
import json
import sys
import urllib.parse
import urllib.request

import geopandas as gpd
import numpy as np
import shapely
from rdflib import Literal
from rdflib.namespace import PROV, RDF, RDFS, SKOS

import config
from config import DS, EDGV, GEO, MUN, MUNGEOM, SCN, SF, STATE, STATEGEOM, WB, WD

to_rdf = importlib.import_module("04_to_rdf")

LINKS_CSV = config.INTERIM / "municipality_links.csv"
OUT = config.PROCESSED / "municipalities_mg.ttl"
EXPECTED = 853
MIN_LENGTH = 1e-5     # degrees, about 1.1 m
MIN_AREA = 1e-10      # square degrees, about 1.2 m2

# P1585 = IBGE municipality code
WIKIDATA_QUERY = """SELECT ?item ?code WHERE { ?item wdt:P1585 ?code . FILTER(STRSTARTS(?code, "31")) }"""


def fetch_links():
    """Wikidata item of each municipality, matched by the IBGE code (not by name)."""
    url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": WIKIDATA_QUERY, "format": "json"})
    req = urllib.request.Request(url, headers={"User-Agent": "fair-bc250-mg/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        rows = json.load(r)["results"]["bindings"]
    with LINKS_CSV.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["geocodigo", "qid"])
        w.writerows(sorted((b["code"]["value"], b["item"]["value"].rsplit("/", 1)[-1]) for b in rows))


def load_links():
    if not LINKS_CSV.exists():
        fetch_links()
    items = {}
    with LINKS_CSV.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            items.setdefault(row["geocodigo"], []).append(row["qid"])
    ambiguous = {c: q for c, q in items.items() if len(q) > 1}
    if ambiguous:
        print("  more than one Wikidata item, left without a link:", ambiguous)
    return {c: q[0] for c, q in items.items() if len(q) == 1}


def load_municipalities():
    m = gpd.read_file(config.MUNICIPALITY_GML)
    assert len(m) == EXPECTED and m.geocodigo.is_unique, "expected the 853 municipalities of Minas Gerais"
    return m.sort_values("geocodigo").reset_index(drop=True)


def relations(geoms, municipalities):
    """For each geometry, (within, {codes}): the municipalities that hold a piece of it."""
    codes = municipalities.geocodigo.values
    # one IBGE polygon is not valid; it is repaired for the test only, not in the output
    areas = shapely.make_valid(municipalities.geometry.values)
    shapely.prepare(areas)
    tree = shapely.STRtree(areas)
    found = [(False, set()) for _ in geoms]
    inside_geom, inside_mun = tree.query(geoms, predicate="within")
    for i, j in zip(inside_geom, inside_mun):
        assert not found[i][1], "a geometry lies within two municipalities"
        found[i] = (True, {codes[j]})
    rest = np.array([i for i, (within, _) in enumerate(found) if not within])
    a, b = tree.query(geoms[rest], predicate="intersects")
    pieces = shapely.intersection(geoms[rest][a], areas[b])
    is_area = shapely.get_dimensions(geoms[rest][a]) == 2
    counts = np.where(is_area, shapely.area(pieces) > MIN_AREA, shapely.length(pieces) > MIN_LENGTH)
    for i, j, ok in zip(rest[a], b, counts):
        if ok:
            found[i][1].add(codes[j])
    return found


def combined(parts):
    """Relation of a water feature from the relations of its parts."""
    codes = set().union(*(c for _, c in parts))
    return all(within for within, _ in parts) and len(codes) == 1, codes


def add_area(g, s, geom, cls, layer, row):
    """A state or municipality: name, IBGE code, source record and boundary."""
    g.add((s, RDF.type, cls))
    g.add((s, RDF.type, GEO.Feature))
    g.add((s, RDFS.label, Literal(row.nome, lang="pt")))
    g.add((s, EDGV.nome, Literal(row.nome)))
    g.add((s, EDGV.geocodigo, Literal(row.geocodigo)))
    to_rdf.add_bool(g, s, EDGV.geometriaAproximada, row.geometriaaproximada)
    g.add((s, PROV.wasDerivedFrom, to_rdf.source_iri(layer, row.gml_id)))
    # IBGE sends every area as a MultiPolygon; one with a single polygon is written as Polygon
    shape = row.geometry.geoms[0] if len(row.geometry.geoms) == 1 else row.geometry
    g.add((s, GEO.hasGeometry, geom))
    g.add((geom, RDF.type, GEO.Geometry))
    g.add((geom, RDF.type, SF[shape.geom_type]))
    g.add((geom, SCN.escalaPrevista, config.BC250_SCALE))
    g.add((geom, GEO.asWKT, to_rdf.wkt_literal(shape)))


def add_municipality(g, row, qid):
    s = MUN[row.geocodigo]
    add_area(g, s, MUNGEOM[row.geocodigo], EDGV.Municipio, config.MUNICIPALITY_LAYER, row)
    g.add((s, GEO.sfWithin, config.MINAS_GERAIS))
    if qid:
        g.add((s, SKOS.exactMatch, WD[qid]))


def add_state(g):
    row, = gpd.read_file(config.STATE_GML).itertuples(index=False)
    s = STATE[row.geocodigo]
    add_area(g, s, STATEGEOM[row.geocodigo], EDGV.Unidade_Federacao, config.STATE_LAYER, row)
    g.add((s, EDGV.sigla, Literal(row.sigla)))
    g.add((s, SKOS.exactMatch, config.MINAS_GERAIS))


def add_relation(g, s, within, codes):
    for code in codes:
        g.add((s, GEO.sfWithin if within else GEO.sfIntersects, MUN[code]))


def main():
    municipalities = load_municipalities()
    links = load_links()
    state = to_rdf.load_state()
    water, drainage = to_rdf.load(to_rdf.IN_CSV, state), to_rdf.load(to_rdf.DRAINAGE_CSV, state)
    _, features = to_rdf.group_features(water, drainage)

    g = to_rdf.new_graph()
    add_state(g)
    for row in municipalities.itertuples(index=False):
        add_municipality(g, row, links.get(row.geocodigo))
    print(f"{len(municipalities)} municipalities, {len(set(municipalities.geocodigo) & set(links))} with a Wikidata item")

    by_part = {}
    for kind, table, ns in (("p", water, WB), ("l", drainage, DS)):
        found = relations(np.asarray(table.geometry.values), municipalities)
        for fid, (within, codes) in zip(table.fid, found):
            by_part[(kind, fid)] = (within, codes)
            add_relation(g, ns[str(fid)], within, codes)
        report({"p": "water bodies", "l": "drainage lines"}[kind], found)
    of_features = []
    for iri, polys, lines in features:
        rel = combined([by_part[("p", f)] for f in polys] + [by_part[("l", f)] for f in lines])
        of_features.append(rel)
        add_relation(g, iri, *rel)
    report("water features", of_features)

    g.serialize(OUT, format="turtle", encoding="utf-8")
    print(f"{len(g):,} triples, {OUT.stat().st_size / 1e6:.1f} MB -> {OUT.relative_to(config.ROOT)}")


def report(what, found):
    within = sum(1 for w, _ in found if w)
    several = sum(1 for w, c in found if len(c) > 1)
    one = sum(1 for w, c in found if not w and len(c) == 1)
    none = sum(1 for _, c in found if not c)
    print(f"  {what}: {within:,} within one municipality, {several:,} in more than one, "
          f"{one:,} in one but not entirely within it, {none:,} in none")


if __name__ == "__main__":
    sys.exit(main())
