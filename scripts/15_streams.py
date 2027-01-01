"""Convert the streams: the named watercourses of Minas Gerais that are not in waterbodies_mg.ttl.

In:  data/interim/streams_mg.csv   (from 02_clip_clean.py: córregos, ribeirões, riachos, ...)
     data/raw/CCAR_BC250_2025_lml_municipio_a.gml
Out: data/processed/streams_mg.ttl             (the drainage lines)
     data/processed/stream_features_mg.ttl     (the whole streams, with the collected geometry)

waterbodies_mg.ttl has the rivers named "Rio" and the watercourses that cross a water body
polygon. The streams cross no polygon and are kept apart, so that file does not change and
who needs only rivers and lakes does not load them. The model is the same: each line is an
edgv:Trecho_Drenagem and each stream a wbo:WaterFeature made of the lines of one name that
touch; a feature made only of lines is a wbo:River by the definition of that class.

Their IRIs have folders of their own (stream/, stream-feature/), because each IRI has to
lead to the file that describes it. Each resource is related to the state (as in
04_to_rdf.py) and to the municipalities (as in 14_municipalities.py). They are two files
because GitHub does not accept a file above 100 MB.
"""
import importlib

import numpy as np

import config
from config import GEO, STREAM, STREAMF, STREAMFGEOM, STREAMGEOM, WBO

to_rdf = importlib.import_module("04_to_rdf")
crossing = importlib.import_module("14_municipalities")

IN_CSV = config.INTERIM / "streams_mg.csv"
LINES_OUT = config.PROCESSED / "streams_mg.ttl"
FEATURES_OUT = config.PROCESSED / "stream_features_mg.ttl"

# the functions of 04_to_rdf.py build the IRIs from these names
to_rdf.DS, to_rdf.DSGEOM = STREAM, STREAMGEOM
to_rdf.WF, to_rdf.WFGEOM = STREAMF, STREAMFGEOM


def save(g, path):
    g.serialize(path, format="turtle", encoding="utf-8")
    print(f"{len(g):,} triples, {path.stat().st_size / 1e6:.1f} MB -> {path.relative_to(config.ROOT)}")


def main():
    state = to_rdf.load_state()
    lines = to_rdf.load(IN_CSV, state)
    assert lines.water_fids.isna().all() and lines.nome.notna().all(), "a stream crosses no water body and has a name"
    no_water = to_rdf.load(to_rdf.IN_CSV, state).iloc[:0]
    feature_of, features = to_rdf.group_features(no_water, lines)
    by_fid = {r.fid: r for r in lines.itertuples(index=False)}

    found = crossing.relations(np.asarray(lines.geometry.values), crossing.load_municipalities())
    of_line = dict(zip(lines.fid, found))
    crossing.report("streams, lines", found)

    g = to_rdf.new_graph()
    for row in lines.itertuples(index=False):
        to_rdf.add_drainage(g, row, feature_of)
        crossing.add_relation(g, STREAM[str(row.fid)], *of_line[row.fid])
    save(g, LINES_OUT)

    g = to_rdf.new_graph()
    of_feature = []
    for iri, _, fids in features:
        to_rdf.add_feature(g, iri, [], fids, {}, by_fid)
        of_feature.append(crossing.combined([of_line[f] for f in fids]))
        crossing.add_relation(g, iri, *of_feature[-1])
    crossing.report("streams, whole", of_feature)
    assert len(set(g.subjects(config.RDF.type, WBO.River))) == len(features)
    save(g, FEATURES_OUT)
    outside = sum(r == to_rdf.OUTSIDE for r in lines.mg_relation)
    print(f"{len(lines):,} lines, {len(features):,} streams; {outside} lines outside the state (along the border)")
    assert (None, GEO.asWKT, None) in g


if __name__ == "__main__":
    main()
