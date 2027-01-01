"""Validate the RDF against the SHACL shapes with pySHACL.

1. data/processed/waterbodies_mg.ttl must have no sh:Violation. Its sh:Warning
   (ET-ADGV 3.0 consistency rules) and sh:Info results are data-quality findings
   about the IBGE source; they are listed in docs/shacl/findings.csv.
2. shapes/tests/invalid_examples.ttl must NOT conform, and every broken record in it
   must be reported (proves the shapes catch errors).
3. shapes/tests/warning_examples.ttl must conform, and each ET-ADGV rule must fire
   on the record written for it (proves the warnings work).

4. data/processed/municipalities_mg.ttl has its own shapes (shapes/municipalities.shacl.ttl)
   and its own test file; --municipalities runs only these two checks (under a minute).
5. The streams (data/processed/streams_mg.ttl with stream_features_mg.ttl) must have no
   sh:Violation against both shapes files. They are checked in parts, several at a time:
   a stream and its lines are always in the same part. --streams runs only this check,
   and --water only checks 1 to 3.

The main file is checked in parts too. Records linked by any triple stay in the same part,
so each rule sees the same neighbours as in the whole file.

The two ontologies are passed as ont_graph so rdfs:subClassOf is taken into account.
Full reports are written to docs/shacl/.
"""
import collections
import csv
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

from pyshacl import validate
from rdflib import BNode, Graph, Namespace

import config
from config import DS, EDGV, GEO, MUN, STATE, WB, WBO, WF

SH = Namespace("http://www.w3.org/ns/shacl#")
WBS = Namespace("https://w3id.org/fair-bc250-mg/shapes#")
SHAPES = config.SHAPES / "hydrography.shacl.ttl"
MUNICIPALITY_SHAPES = config.SHAPES / "municipalities.shacl.ttl"
TESTS = config.SHAPES / "tests"
REPORTS = config.ROOT / "docs" / "shacl"
FINDINGS = REPORTS / "findings.csv"
MAX_LINES = 25  # console lines per file

# (data file, expected to conform, results that must be present: (focus, shape, severity))
CHECKS = [
    (config.PROCESSED / "waterbodies_mg.ttl", True, set()),
    (TESTS / "invalid_examples.ttl", False, {
        (WB["900001"], None, SH.Violation),
        (WB["900002"], None, SH.Violation),
        (WB["900003"], None, SH.Violation),
        (WB["900004"], WBS.ReservoirArtificialRule, SH.Violation),
        (WB["900004"], WBS.MassaDaguaShape, SH.Violation),
        (DS["900005"], None, SH.Violation),
        (config.DSGEOM["900005"], WBS.GeometryShape, SH.Violation),   # non-standard scale
        (WF["900006"], None, SH.Violation),
        (WF["900007"], WBS.WaterFeatureShape, SH.Violation),
        (WF["900009"], WBS.WaterFeatureShape, SH.Violation),   # sfWithin, part crosses the border
        (WF["900011"], WBS.WaterFeatureShape, SH.Violation),   # no relation, part within
        (WB["900013"], WBS.MassaDaguaShape, SH.Violation),   # both sfWithin and sfIntersects
        (WF["900014"], WBS.RetiredFeatureShape, SH.Violation),
        (None, WBS.ExternalClassificationShape, SH.Violation),   # focus is a blank node
    }),
    (TESTS / "warning_examples.ttl", True, {
        (WB["910001"], WBS.AdgvRiverHasDrainageRule, SH.Warning),
        (WB["910002"], WBS.AdgvMarinePermanentRule, SH.Warning),
        (WB["910003"], WBS.DrainageFlagMatchesGeometryRule, SH.Info),
        (WF["910005"], WBS.GazetteerVersusIbgeRule, SH.Warning),
        (None, WBS.GazetteersDisagreeRule, SH.Info),
        (DS["910008"], WBS.inMinasGeraisInfo, SH.Info),   # drainage line outside Minas Gerais
    }),
]

MUNICIPALITY_CHECKS = [
    (config.PROCESSED / "municipalities_mg.ttl", True, set()),
    (TESTS / "invalid_municipalities.ttl", False, {
        (MUN["3199002"], WBS.MunicipioShape, SH.Violation),            # IRI and code differ
        (MUN["3199003"], WBS.MunicipioShape, SH.Violation),            # longitude first
        (WB["990003"], WBS.MunicipalityWithinShape, SH.Violation),     # within two municipalities
        (WB["990004"], WBS.MunicipalityWithinShape, SH.Violation),     # within one, intersects another
        (WB["990005"], WBS.MunicipalityIntersectsShape, SH.Violation), # unknown municipality
        (STATE["31"], WBS.UnidadeFederacaoShape, SH.Violation),       # wrong abbreviation, no source
    }),
]


def short(term):
    return str(term).rsplit("/", 1)[-1].rsplit("#", 1)[-1] if term else "-"


def results(report_graph, shapes):
    """One tuple per validation result: (focus, source shape, severity, path, message)."""
    rows = []
    for r in report_graph.subjects(SH.resultSeverity, None):
        shape = report_graph.value(r, SH.sourceShape)
        # anonymous property shapes: report the node shape that holds them
        parent = shapes.value(predicate=SH.property, object=shape) if isinstance(shape, BNode) else None
        rows.append((report_graph.value(r, SH.focusNode),
                     shape if parent is None else parent,
                     report_graph.value(r, SH.resultSeverity),
                     report_graph.value(r, SH.resultPath),
                     str(report_graph.value(r, SH.resultMessage))))
    return rows


def missing(rows, expected):
    found = ({(f, s, sev) for f, s, sev, _, _ in rows} | {(f, None, sev) for f, _, sev, _, _ in rows}
             | {(None, s, sev) for _, s, sev, _, _ in rows})
    return expected - found


def write_findings(rows):
    """Warnings and infos of the real data, for findings.csv."""
    with FINDINGS.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["focus_node", "rule", "severity", "message"])
        for focus, shape, sev, _, msg in sorted(rows, key=lambda r: (str(r[1]), str(r[0]))):
            if sev != SH.Violation:
                w.writerow([focus, short(shape), short(sev), msg])


def load_ontology():
    ontology = Graph()
    for name in ("edgv-hidrografia.ttl", "wbmg.ttl"):
        ontology.parse(config.ONTOLOGY / name)
    return ontology


STREAM_PARTS = 48      # pieces the streams are cut into
WATER_PARTS = 32       # pieces the main file is cut into
WORKERS = max(1, (os.cpu_count() or 2) // 2)     # pieces checked at the same time


def linked_parts(path, count):
    """The file as `count` graphs in N-Triples. Every triple between two records of the file
    keeps them together, so no part has a link to a record of another part."""
    g = Graph().parse(path)
    parent = {s: s for s in g.subjects()}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for s, _, o in g:
        if o in parent:
            parent[find(s)] = find(o)
    size = collections.Counter(find(s) for s, _, _ in g)
    load, part_of = [0] * count, {}
    for group, n in sorted(size.items(), key=lambda x: (-x[1], str(x[0]))):   # largest first, to the emptiest part
        part_of[group] = i = load.index(min(load))
        load[i] += n
    parts = [Graph() for _ in range(count)]
    for s, p, o in g:
        parts[part_of[find(s)]].add((s, p, o))
    assert sum(map(len, parts)) == len(g)
    return [p.serialize(format="nt") for p in parts if len(p)]


def check_water_part(part):
    shapes = Graph().parse(SHAPES)
    conforms, report, text = validate(Graph().parse(data=part, format="nt"), shacl_graph=shapes,
                                      ont_graph=load_ontology(), inference="rdfs",
                                      abort_on_first=False, allow_warnings=True)
    return conforms, results(report, shapes), text


def check_water(path):
    """(conforms, results, report text) of the main file, like one pySHACL run."""
    parts = linked_parts(path, WATER_PARTS)
    found = []
    with ProcessPoolExecutor(WORKERS) as pool:
        for i, part in enumerate(pool.map(check_water_part, parts), 1):
            found.append(part)
            print(f"    main file: part {i} of {len(parts)} checked", flush=True)
    # a path that is a blank node has another name in each part
    rows = [(f, s, sev, None if isinstance(p, BNode) else p, msg) for _, r, _ in found for f, s, sev, p, msg in r]
    conforms = all(ok for ok, _, _ in found)
    # one heading for all the parts
    texts = [re.sub(r"\AValidation Report\nConforms: \w+\n(Results \(\d+\):\n)?", "", text) for _, _, text in found]
    return conforms, rows, f"Validation Report\nConforms: {conforms}\nResults ({len(rows)}):\n" + "".join(sorted(texts))


def stream_parts():
    """The streams as (hydrography, municipality relations) graphs in N-Triples: each has
    whole streams with all their lines and geometries."""
    g = Graph()
    for name in ("streams_mg.ttl", "stream_features_mg.ttl"):
        g.parse(config.PROCESSED / name)
    features = sorted(g.subjects(config.RDF.type, WBO.WaterFeature))
    lines = set(g.subjects(config.RDF.type, EDGV.Trecho_Drenagem))
    seen = 0
    for i in range(STREAM_PARTS):
        water, relations = Graph(), Graph()
        for feature in features[i::STREAM_PARTS]:
            for s in (feature, *g.objects(feature, WBO.hasPart)):
                seen += s in lines
                for p, o in g.predicate_objects(s):
                    # a relation to a municipality has shapes of its own
                    if p in (GEO.sfWithin, GEO.sfIntersects) and o != config.MINAS_GERAIS:
                        relations.add((s, p, o))
                        relations.add((o, config.RDF.type, EDGV.Municipio))
                    else:
                        water.add((s, p, o))
                for geometry in g.objects(s, GEO.hasGeometry):
                    for triple in g.triples((geometry, None, None)):
                        water.add(triple)
        yield water.serialize(format="nt"), relations.serialize(format="nt")
    assert seen == len(lines), "a line belongs to no stream, or to two"


def check_stream_part(part):
    ontology, rows, conforms = load_ontology(), [], True
    municipality_shapes = Graph().parse(MUNICIPALITY_SHAPES)
    # the municipalities themselves are checked with municipalities_mg.ttl, not here
    municipality_shapes.remove((WBS.MunicipioShape, SH.targetClass, None))
    for data, shapes in ((part[0], Graph().parse(SHAPES)), (part[1], municipality_shapes)):
        ok, report, _ = validate(Graph().parse(data=data, format="nt"), shacl_graph=shapes, ont_graph=ontology,
                                 inference="rdfs", abort_on_first=False, allow_warnings=True)
        conforms &= ok
        rows += results(report, shapes)
    return conforms, rows


def check_streams():
    with ProcessPoolExecutor(WORKERS) as pool:
        found = []
        for i, part in enumerate(pool.map(check_stream_part, stream_parts()), 1):
            found.append(part)
            print(f"    streams: part {i} of {STREAM_PARTS} checked", flush=True)
    passed = all(ok for ok, _ in found)
    # a path that is a blank node has another name in each part
    counts = collections.Counter((short(sev), short(shape), short(None if isinstance(path, BNode) else path)) for _, rows in found
                                 for _, shape, sev, path, _ in rows)
    lines = [f"[{'PASS' if passed else 'FAIL'}] streams_mg.ttl with stream_features_mg.ttl: conforms={passed} (expected True)"]
    lines += [f"    {sev:<9} {shape:<34} {path:<22} x{n}" for (sev, shape, path), n in sorted(counts.items())]
    lines += sorted(f"    {short(sev)} {short(focus)}: {msg}" for _, rows in found
                    for focus, _, sev, _, msg in rows if sev != SH.Info)
    out = REPORTS / "streams_mg_report.txt"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:MAX_LINES]), "\n    ->", out.relative_to(config.ROOT))
    return passed


def main():
    ontology = load_ontology()
    REPORTS.mkdir(parents=True, exist_ok=True)
    ok = True

    if "--streams" in sys.argv:
        sys.exit(0 if check_streams() else 1)
    everything = not {"--municipalities", "--water"} & set(sys.argv)
    checks = []
    if everything or "--water" in sys.argv:
        checks += [(SHAPES, *c) for c in CHECKS]
    if everything or "--municipalities" in sys.argv:
        checks += [(MUNICIPALITY_SHAPES, *c) for c in MUNICIPALITY_CHECKS]
    for shapes_file, data_file, expected, must_have in checks:
        shapes = Graph().parse(shapes_file)
        if data_file == CHECKS[0][0]:
            conforms, rows, report_text = check_water(data_file)
        else:
            conforms, report_graph, report_text = validate(
                Graph().parse(data_file), shacl_graph=shapes, ont_graph=ontology, inference="rdfs",
                abort_on_first=False, allow_warnings=True)
            rows = results(report_graph, shapes)
        out = REPORTS / (data_file.stem + "_report.txt")
        out.write_text(report_text, encoding="utf-8")

        absent = missing(rows, must_have)
        passed = conforms == expected and not absent
        ok &= passed
        per_severity = collections.Counter(short(r[2]) for r in rows)
        print(f"[{'PASS' if passed else 'FAIL'}] {data_file.name}: conforms={conforms} "
              f"(expected {expected}), {dict(per_severity) or 'no results'} "
              f"-> {out.relative_to(config.ROOT)}")
        for focus, shape, sev in sorted(absent, key=str):
            print(f"    MISSING expected {short(sev)} from {short(shape)} on {short(focus)}")

        # per rule: how many records, with one example
        by_rule = collections.defaultdict(list)
        for focus, shape, sev, path, msg in rows:
            by_rule[(short(sev), short(shape), short(path))].append((short(focus), msg))
        for i, ((sev, shape, path), hits) in enumerate(sorted(by_rule.items())):
            if i == MAX_LINES:
                print(f"    ... {len(by_rule) - MAX_LINES} more, see the report file")
                break
            focus, msg = hits[0]
            print(f"    {sev:<9} {shape:<34} {path:<22} x{len(hits):<5} e.g. {focus}: {msg[:80]}")

        if data_file == CHECKS[0][0]:
            write_findings(rows)
            print(f"    findings -> {FINDINGS.relative_to(config.ROOT)}")

    if everything:
        ok &= check_streams()
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
