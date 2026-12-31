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

The two ontologies are passed as ont_graph so rdfs:subClassOf is taken into account.
Full reports are written to docs/shacl/.
"""
import collections
import csv
import sys

from pyshacl import validate
from rdflib import BNode, Graph, Namespace

import config
from config import DS, MUN, WB, WF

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


def main():
    ontology = Graph()
    for name in ("edgv-hidrografia.ttl", "wbmg.ttl"):
        ontology.parse(config.ONTOLOGY / name)
    REPORTS.mkdir(parents=True, exist_ok=True)
    ok = True

    checks = [(MUNICIPALITY_SHAPES, *c) for c in MUNICIPALITY_CHECKS]
    if "--municipalities" not in sys.argv:
        checks = [(SHAPES, *c) for c in CHECKS] + checks
    for shapes_file, data_file, expected, must_have in checks:
        shapes = Graph().parse(shapes_file)
        data = Graph().parse(data_file)
        conforms, report_graph, report_text = validate(
            data, shacl_graph=shapes, ont_graph=ontology, inference="rdfs",
            abort_on_first=False, allow_warnings=True)
        out = REPORTS / (data_file.stem + "_report.txt")
        out.write_text(report_text, encoding="utf-8")

        rows = results(report_graph, shapes)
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

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
