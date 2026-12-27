"""Convert the cleaned tables to RDF following ontology/edgv-hidrografia.ttl and ontology/wbmg.ttl.

In:  data/interim/waterbodies_mg.csv
     data/interim/drainage_mg.csv
     data/interim/wikidata_links.csv   (optional, from 03_link_wikidata.py)
     data/retired_features.csv         (feature IRIs published before and no longer used)
     data/raw/CCAR_BC250_2025_lml_unidade_federacao_a.gml   (IBGE boundary of Minas Gerais)
Out: data/processed/waterbodies_mg.ttl
     data/processed/waterbodies_mg_sample.ttl   (a few records, for the report)

Three kinds of resources:
 - water bodies (edgv:Massa_Dagua = wbo:WaterBody), typed also with the wbo
   class that their tipoMassaDagua defines (wbo:Lake, ...), so SPARQL finds
   them without a reasoner;
 - drainage lines (edgv:Trecho_Drenagem): those that cross the water bodies, the
   rest of the same watercourses in Minas Gerais, and all named rivers of the
   state (selection in 02_clip_clean.py);
 - water features (wbo:WaterFeature): a whole river or lake, grouping the
   polygons and lines that represent it.

Geometry: WKT with the SIRGAS 2000 CRS IRI. GeoSPARQL follows the axis order of
the CRS, and EPSG:4674 is latitude/longitude, so coordinates are written lat lon.
Missing values (IBGE "Desconhecido") produce no triple.

Location: the relation to Minas Gerais (wd:Q39109) is computed per resource from
its geometry and the IBGE state boundary (GeoSPARQL Simple Features, DE-9IM):
geo:sfWithin when the geometry lies entirely in the state, geo:sfIntersects when
it intersects (crosses or touches) the border without lying entirely in the state,
no triple when it lies outside (a drainage line wholly outside the state that
crosses a border water body, or a water feature made only of such lines).
geo:sfIntersects is stated only for resources that are not within: GeoSPARQL's
sfWithin implies sfIntersects, but that implication is not materialised, so
"touches Minas Gerais" is geo:sfWithin|geo:sfIntersects. A water feature is within
when every part is covered by the state and at least one part is within it (the
DE-9IM rule for the union of its parts). The boundary is not published, so the
relation is materialised here, not computed at query time.
"""
import urllib.parse

import geopandas as gpd
import pandas as pd
import shapely
from shapely import wkt
from rdflib import BNode, Graph, Literal, URIRef
from rdflib.namespace import DCTERMS, OWL, PROV, RDF, RDFS, SKOS, XSD

import config
from config import DS, DSGEOM, EDGV, GEO, GEOM, GN, JUR, REG, SCN, SF, TMD, TTD, WB, WBO, WD, WF, WFGEOM

IN_CSV = config.INTERIM / "waterbodies_mg.csv"
DRAINAGE_CSV = config.INTERIM / "drainage_mg.csv"
LINKS_CSV = config.INTERIM / "wikidata_links.csv"
RETIRED_CSV = config.ROOT / "data" / "retired_features.csv"   # feature IRIs of past releases
OUT = config.PROCESSED / "waterbodies_mg.ttl"
SAMPLE = config.PROCESSED / "waterbodies_mg_sample.ttl"

# Feature geometries are simplified to the product scale: 0.0005 degrees is
# about 50 m, a quarter of the 0.8 mm x 250,000 = 200 m acquisition threshold.
FEATURE_TOLERANCE = 0.0005

# IBGE value -> (ET-EDGV code value, wbo class defined by it)
TYPES = {
    "Lago/Lagoa": (TMD.LagoOuLagoa, WBO.Lake),
    "Represa/açude": (TMD.RepresaAcude, WBO.Reservoir),
    "Rio": (TMD.Rio, WBO.WideRiverStretch),
    "Meandro abandonado": (TMD.MeandroAbandonado, WBO.AbandonedMeander),
    "Laguna": (TMD.Laguna, WBO.Lagoon),
    "Baía": (TMD.Baia, WBO.Bay),
    "Enseada": (TMD.Enseada, WBO.Inlet),
    "Oceano": (TMD.Oceano, WBO.Ocean),
    "Outros": (TMD.Outros, WBO.OtherWaterBody),
}
REGIMES = {
    "Permanente": REG.Permanente,
    "Permanente com grande variação": REG.PermanenteComGrandeVariacao,
    "Temporário": REG.Temporario,
    "Temporário com leito permanente": REG.TemporarioComLeitoPermanente,
    "Seco": REG.Seco,
}
JURISDICTIONS = {
    "Internacional": JUR.Internacional, "Federal": JUR.Federal,
    "Estadual/ Distrital": JUR.EstadualDistrital, "Estadual": JUR.EstadualDistrital,
    "Municipal": JUR.Municipal, "Propriedade particular": JUR.PropriedadeParticular,
}
DRAINAGE_TYPES = {"Curso d'água": TTD.CursoDagua, "Curso dágua": TTD.CursoDagua, "Pluvial": TTD.Pluvial}
BOOLS = {"Sim": True, "Não": False}


def source_iri(layer, gml_id):
    """WFS request that returns exactly this feature from IBGE."""
    q = urllib.parse.urlencode({
        "service": "WFS", "version": "2.0.0", "request": "GetFeature",
        "typeNames": layer, "featureID": gml_id})
    return URIRef(config.WFS_URL + "?" + q)


def latlon(geom):
    return shapely.transform(geom, lambda c: c[:, ::-1])


def wkt_literal(geom):
    text = f"<{config.CRS_IRI}> {wkt.dumps(latlon(geom), rounding_precision=7)}"
    return Literal(text, datatype=GEO.wktLiteral)


def add_bool(g, s, prop, value):
    if pd.notna(value) and value in BOOLS:
        g.add((s, prop, Literal(BOOLS[value], datatype=XSD.boolean)))


# Relation of a geometry to the Minas Gerais boundary -> GeoSPARQL property
WITHIN, INTERSECTS, OUTSIDE = "within", "intersects", "outside"
MG_PROPERTY = {WITHIN: GEO.sfWithin, INTERSECTS: GEO.sfIntersects}


def mg_relations(geoms, state):
    """Per geometry: (relation, covered).

    relation is within / intersects (crosses or touches the border, not within) /
    outside; covered is shapely covered_by, needed to combine parts (a part lying
    exactly on the border is covered but not within). Both sides are lon/lat as
    geopandas reads them; the lat/lon swap happens only when the WKT literal is
    written."""
    shapely.prepare(state)
    within = shapely.within(geoms, state)
    covered = shapely.covered_by(geoms, state)
    touches = shapely.intersects(geoms, state)
    relations = [WITHIN if w else INTERSECTS if t else OUTSIDE for w, t in zip(within, touches)]
    return relations, list(covered)


def combined_relation(parts):
    """Relation of a whole made of parts, from (relation, covered) per part.

    DE-9IM for the union: within iff every part is covered by the state and the
    interior of at least one part meets the interior of the state (that part is
    within); outside if no part intersects; otherwise intersects. Tested per part
    because predicates on a GeometryCollection are unreliable in GEOS."""
    if all(covered for _, covered in parts) and any(r == WITHIN for r, _ in parts):
        return WITHIN
    return INTERSECTS if any(r != OUTSIDE for r, _ in parts) else OUTSIDE


def add_location(g, s, relation):
    if relation in MG_PROPERTY:
        g.add((s, MG_PROPERTY[relation], config.MINAS_GERAIS))


def add_common(g, s, row, layer):
    if pd.notna(row.nome):
        g.add((s, RDFS.label, Literal(row.nome, lang="pt")))
        g.add((s, EDGV.nome, Literal(row.nome)))
    g.add((s, WBO.ibgeFeatureId, Literal(str(row.fid))))
    add_bool(g, s, EDGV.geometriaAproximada, row.geometriaaproximada)
    if pd.notna(row.regime):
        g.add((s, EDGV.regime, REGIMES[row.regime]))
    add_location(g, s, row.mg_relation)
    g.add((s, PROV.wasDerivedFrom, source_iri(layer, row.gml_id)))


def add_water_body(g, row, feature_of, lines_in):
    wb = WB[str(row.fid)]
    geom = GEOM[str(row.fid)]
    g.add((wb, RDF.type, EDGV.Massa_Dagua))
    g.add((wb, RDF.type, WBO.WaterBody))
    g.add((wb, RDF.type, GEO.Feature))
    if pd.notna(row.tipomassadagua):
        code, cls = TYPES[row.tipomassadagua]
        g.add((wb, EDGV.tipoMassaDagua, code))
        g.add((wb, RDF.type, cls))
        if cls in (WBO.Lake, WBO.Reservoir, WBO.AbandonedMeander, WBO.Lagoon):
            g.add((wb, RDF.type, WBO.StandingWaterBody))
    add_common(g, wb, row, config.WATER_LAYER)
    add_bool(g, wb, EDGV.salgada, row.salgada)
    add_bool(g, wb, EDGV.artificial, row.artificial)
    add_bool(g, wb, EDGV.possuiTrechoDrenagem, row.possuitrechodrenagem)
    if pd.notna(row.dominialidade):
        g.add((wb, EDGV.dominialidade, JURISDICTIONS[row.dominialidade]))
    for line_fid in lines_in.get(row.fid, []):
        g.add((wb, EDGV.contemTrechoDrenagem, DS[str(line_fid)]))
    g.add((wb, WBO.isPartOf, feature_of[("p", row.fid)]))

    g.add((wb, GEO.hasGeometry, geom))
    g.add((geom, RDF.type, GEO.Geometry))
    g.add((geom, SCN.escalaPrevista, config.BC250_SCALE))
    g.add((geom, RDF.type, SF.Polygon))
    g.add((geom, GEO.asWKT, wkt_literal(row.geometry)))


def crossed_by(line):
    """FIDs of the water bodies a drainage line crosses (none for most of a river)."""
    return [int(f) for f in str(line.water_fids).split(";")] if pd.notna(line.water_fids) else []


def add_drainage(g, row, feature_of):
    ds = DS[str(row.fid)]
    geom = DSGEOM[str(row.fid)]
    g.add((ds, RDF.type, EDGV.Trecho_Drenagem))
    g.add((ds, RDF.type, GEO.Feature))
    add_common(g, ds, row, config.DRAINAGE_LAYER)
    if pd.notna(row.tipotrechodrenagem):
        g.add((ds, EDGV.tipoTrechoDrenagem, DRAINAGE_TYPES[row.tipotrechodrenagem]))
    add_bool(g, ds, EDGV.navegavel, row.navegavel)
    add_bool(g, ds, EDGV.encoberto, row.encoberto)
    # IBGE fills larguraMedia with 0 when it was not measured (all 1,066 filled values
    # in MG are 0); a width of 0 m is not a value, so it is treated as missing.
    if pd.notna(row.larguramedia) and row.larguramedia > 0:
        g.add((ds, EDGV.larguraMedia, Literal(f"{row.larguramedia:g}", datatype=XSD.decimal)))
    for water_fid in crossed_by(row):
        g.add((ds, EDGV.dentroDeMassaDagua, WB[str(water_fid)]))
    g.add((ds, WBO.isPartOf, feature_of[("l", row.fid)]))

    g.add((ds, GEO.hasGeometry, geom))
    g.add((geom, RDF.type, GEO.Geometry))
    g.add((geom, SCN.escalaPrevista, config.BC250_SCALE))
    g.add((geom, RDF.type, SF.LineString))
    g.add((geom, GEO.asWKT, wkt_literal(row.geometry)))


# --------------------------------------------------------------- water features

class UnionFind:
    def __init__(self, items):
        self.parent = {i: i for i in items}

    def find(self, i):
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


def same_name_touching(gdf, kind):
    """Pairs of parts of one kind that share a name and touch or overlap."""
    named = gdf[gdf.nome.notna()][["fid", "nome", "geometry"]]
    pairs = gpd.sjoin(named, named, predicate="intersects")
    pairs = pairs[(pairs.fid_left < pairs.fid_right) & (pairs.nome_left == pairs.nome_right)]
    return [((kind, a), (kind, b)) for a, b in zip(pairs.fid_left, pairs.fid_right)]


def group_features(water, drainage):
    """Assign every polygon and line to a water feature.

    Parts join one feature when they share a name and touch (polygon-polygon,
    line-line, line-polygon). Which lines make one course is decided in
    02_clip_clean.py, where the whole IBGE layer is available to bridge short
    name gaps. An unnamed line joins the feature of the polygon that holds the
    longest part of it. An unnamed polygon is its own feature.

    A feature is named after its first polygon or, without polygons, after its
    first line that crosses a water body (the only lines up to v0.5.6, so those
    IRIs do not change), else its first line.
    """
    uf = UnionFind([("p", f) for f in water.fid] + [("l", f) for f in drainage.fid])
    for a, b in same_name_touching(water, "p"):
        uf.union(a, b)
    for _, fids in drainage[drainage.course.notna()].groupby("course").fid:
        first, *others = fids
        for f in others:
            uf.union(("l", first), ("l", f))
    water_name = dict(zip(water.fid, water.nome))
    for row in drainage.itertuples(index=False):
        if pd.isna(row.nome):
            uf.union(("l", row.fid), ("p", int(row.main_water_fid)))
        else:
            for f in crossed_by(row):
                if water_name.get(f) == row.nome:
                    uf.union(("l", row.fid), ("p", f))

    members = {}
    for part in uf.parent:
        members.setdefault(uf.find(part), []).append(part)

    crossing = set(drainage.fid[drainage.water_fids.notna()])
    feature_of, features = {}, []
    for root, parts in members.items():
        polys = sorted(f for k, f in parts if k == "p")
        lines = sorted(f for k, f in parts if k == "l")
        iri = WF[str(polys[0])] if polys else WF["d" + str(next((f for f in lines if f in crossing), lines[0]))]
        for p in parts:
            feature_of[p] = iri
        features.append((iri, polys, lines))
    return feature_of, features


# What Wikidata (P31) and GeoNames (feature code) must both say for a feature
# class. Mirrors wbo:ReservoirByGazetteers, LakeByGazetteers, RiverByGazetteers.
GAZETTEER_TYPES = {
    WBO.ReservoirByGazetteers: (WBO.ReservoirFeature, "Q131681", {"H.RSV", "H.RSVI"}),
    WBO.LakeByGazetteers: (WBO.LakeFeature, "Q23397", {"H.LK", "H.LKI", "H.LKS"}),
    WBO.RiverByGazetteers: (WBO.River, "Q4022", {"H.STM", "H.STMI"}),
}


def add_external(g, iri, link):
    """skos:closeMatch to the Wikidata item and a wbo:ExternalClassification node.

    Returns the feature classes on which Wikidata and GeoNames agree."""
    node = BNode()
    qid = link.qid
    p31 = str(link.p31).split(";") if pd.notna(link.p31) else []
    g.add((iri, SKOS.closeMatch, WD[qid]))
    g.add((iri, WBO.externalClassification, node))
    g.add((node, RDF.type, WBO.ExternalClassification))
    g.add((node, WBO.wikidataItem, WD[qid]))
    for c in p31:
        g.add((node, WBO.wikidataClass, WD[c]))
    g.add((node, PROV.wasDerivedFrom,
           URIRef(f"https://www.wikidata.org/w/index.php?title={qid}&oldid={int(link.revision)}")))
    code = link.geonames_code if pd.notna(link.geonames_code) else None
    if pd.notna(link.geonames_id):
        gid = str(link.geonames_id).split(".")[0]
        g.add((node, WBO.geonamesFeature, URIRef(f"https://sws.geonames.org/{gid}/")))
        g.add((node, PROV.wasDerivedFrom, URIRef(f"https://sws.geonames.org/{gid}/about.rdf")))
    if code:
        g.add((node, WBO.geonamesFeatureCode, GN[code]))
    g.add((node, PROV.generatedAtTime, Literal(link.retrieved, datatype=XSD.dateTime)))
    agreed = set()
    for evidence, (feature_class, wd_class, gn_codes) in GAZETTEER_TYPES.items():
        if wd_class in p31 and code in gn_codes:
            g.add((node, RDF.type, evidence))
            agreed.add(feature_class)
    return agreed


def add_feature(g, iri, polys, lines, water_by_fid, drainage_by_fid, link=None):
    geom = WFGEOM[iri.rsplit("/", 1)[-1]]
    g.add((iri, RDF.type, WBO.WaterFeature))
    g.add((iri, RDF.type, GEO.Feature))
    parts_geom, kinds, names, relations = [], set(), set(), []
    for f in polys:
        row = water_by_fid[f]
        g.add((iri, WBO.hasPart, WB[str(f)]))
        parts_geom.append(row.geometry)
        relations.append((row.mg_relation, row.mg_covered))
        if pd.notna(row.tipomassadagua):
            kinds.add(TYPES[row.tipomassadagua][1])
        if pd.notna(row.nome):
            names.add(row.nome)
    for f in lines:
        row = drainage_by_fid[f]
        g.add((iri, WBO.hasPart, DS[str(f)]))
        parts_geom.append(row.geometry)
        relations.append((row.mg_relation, row.mg_covered))
        if pd.notna(row.nome):
            names.add(row.nome)

    # asserted here so SPARQL works without a reasoner; wbo defines them
    # River: a wide river stretch among the parts, or only lines (and river polygons).
    # A polygon of another type, or of unknown type, keeps the feature unclassified.
    only_river_parts = all(pd.notna(water_by_fid[f].tipomassadagua)
                           and TYPES[water_by_fid[f].tipomassadagua][1] == WBO.WideRiverStretch
                           for f in polys)
    classes = set()
    if WBO.WideRiverStretch in kinds or (lines and only_river_parts):
        classes.add(WBO.River)
    if WBO.Lake in kinds:
        classes.add(WBO.LakeFeature)
    if WBO.Reservoir in kinds:
        classes.add(WBO.ReservoirFeature)
    if link is not None:
        classes |= add_external(g, iri, link)
    for c in classes:
        g.add((iri, RDF.type, c))
    for name in sorted(names):
        g.add((iri, RDFS.label, Literal(name, lang="pt")))
    # from the parts as IBGE draws them, not from the simplified collection below
    add_location(g, iri, combined_relation(relations))

    collection = shapely.GeometryCollection(
        [p.simplify(FEATURE_TOLERANCE, preserve_topology=True) for p in parts_geom])
    g.add((iri, GEO.hasGeometry, geom))
    g.add((geom, RDF.type, GEO.Geometry))
    g.add((geom, SCN.escalaPrevista, config.BC250_SCALE))
    g.add((geom, RDF.type, SF.GeometryCollection))
    g.add((geom, GEO.asWKT, wkt_literal(collection)))


# --------------------------------------------------------------- main

def load_links():
    """Feature local name -> row of wikidata_links.csv (from 03_link_wikidata.py)."""
    if not LINKS_CSV.exists():
        print("no", LINKS_CSV.name, "yet - writing without Wikidata links")
        return {}
    return {r.feature: r for r in pd.read_csv(LINKS_CSV, dtype=str).itertuples(index=False)}


def load(path, state):
    df = pd.read_csv(path, dtype={"fid": int})
    df = df.astype({c: "object" for c in df.columns if df[c].dtype == "string"})
    gdf = gpd.GeoDataFrame(df, geometry=gpd.GeoSeries.from_wkt(df.pop("wkt")), crs=config.CRS)
    gdf["mg_relation"], gdf["mg_covered"] = mg_relations(gdf.geometry.values, state)
    return gdf


def load_state():
    """The IBGE boundary of Minas Gerais, read as in 02_clip_clean.py."""
    state = gpd.read_file(config.STATE_GML)
    assert len(state) == 1 and state.sigla.iloc[0] == "MG", "expected the MG boundary only"
    return state.geometry.iloc[0]


def add_retired(g, feature_of):
    """Published feature IRIs that merged into another feature: deprecated, with the successor.

    The local name of a feature is the FID of one of its parts ("d" + FID for a
    line), so the successor is the feature that holds that part now."""
    current = set(feature_of.values())
    retired = pd.read_csv(RETIRED_CSV, dtype=str).feature
    for name in retired:
        old = WF[name]
        new = feature_of[("l", int(name[1:])) if name.startswith("d") else ("p", int(name))]
        assert old not in current, f"{name} is listed as retired but is in use"
        g.add((old, OWL.deprecated, Literal(True)))
        g.add((old, DCTERMS.isReplacedBy, new))
    return len(retired)


def new_graph():
    g = Graph()
    for prefix, ns in config.PREFIXES.items():
        g.bind(prefix, ns)
    return g


def build(water, drainage, links, feature_of, features, only_features=None):
    lines_in = {}
    for row in drainage.itertuples(index=False):
        for f in crossed_by(row):
            lines_in.setdefault(f, []).append(row.fid)
    water_by_fid = {r.fid: r for r in water.itertuples(index=False)}
    drainage_by_fid = {r.fid: r for r in drainage.itertuples(index=False)}

    g = new_graph()
    for iri, polys, lines in features:
        if only_features is not None and iri not in only_features:
            continue
        add_feature(g, iri, polys, lines, water_by_fid, drainage_by_fid,
                    links.get(iri.rsplit("/", 1)[-1]))
        for f in polys:
            add_water_body(g, water_by_fid[f], feature_of, lines_in)
        for f in lines:
            add_drainage(g, drainage_by_fid[f], feature_of)
    return g


def main():
    state = load_state()
    water = load(IN_CSV, state)
    drainage = load(DRAINAGE_CSV, state)
    links = load_links()
    feature_of, features = group_features(water, drainage)

    g = build(water, drainage, links, feature_of, features)
    print(add_retired(g, feature_of), "retired feature IRIs point to their successor")
    config.PROCESSED.mkdir(parents=True, exist_ok=True)
    g.serialize(OUT, format="turtle", encoding="utf-8")
    rivers = sum(1 for _ in g.subjects(RDF.type, WBO.River))
    print(f"{len(water)} water bodies, {len(drainage)} drainage lines, {len(features)} water features "
          f"({rivers} rivers), {len(g)} triples -> {OUT}")
    for name, cls in (("water bodies", EDGV.Massa_Dagua), ("drainage lines", EDGV.Trecho_Drenagem),
                      ("water features", WBO.WaterFeature)):
        subjects = set(g.subjects(RDF.type, cls))
        within = sum(1 for s in subjects if (s, GEO.sfWithin, config.MINAS_GERAIS) in g)
        crossing = sum(1 for s in subjects if (s, GEO.sfIntersects, config.MINAS_GERAIS) in g)
        print(f"  {name}: {within} sfWithin, {crossing} sfIntersects (cross or touch the border), "
              f"{len(subjects) - within - crossing} outside Minas Gerais")

    # Sample for the report: a small named river feature and a small named lake feature
    sizes = {iri: (polys, lines) for iri, polys, lines in features}
    named = water[water.nome.notna()]
    pick = []
    for kind in ("Rio", "Lago/Lagoa"):
        for fid in named[named.tipomassadagua == kind].fid:
            iri = feature_of[("p", fid)]
            polys, lines = sizes[iri]
            if len(polys) == 1 and 1 <= len(lines) <= 3:
                pick.append(iri)
                break
    sample = build(water, drainage, links, feature_of, features, only_features=set(pick))
    sample.serialize(SAMPLE, format="turtle", encoding="utf-8")
    print("sample ->", SAMPLE, [str(i) for i in pick])


if __name__ == "__main__":
    main()
