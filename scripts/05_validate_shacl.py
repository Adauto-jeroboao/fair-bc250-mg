"""Validate the RDF against the SHACL shapes with pySHACL.

1. data/processed/waterbodies_mg.ttl must conform.
2. shapes/tests/invalid_examples.ttl must NOT conform (proves the shapes catch errors).

The ontology is passed as ont_graph so rdfs:subClassOf is taken into account.
Full reports are written to docs/shacl/.
"""
import collections
import sys

from pyshacl import validate
from rdflib import Graph, Namespace

import config

SH = Namespace("http://www.w3.org/ns/shacl#")
SHAPES = config.SHAPES / "waterbody.shacl.ttl"
REPORTS = config.ROOT / "docs" / "shacl"
MAX_LINES = 25  # console lines per file

CHECKS = [
    # (data file, expected to conform)
    (config.PROCESSED / "waterbodies_mg.ttl", True),
    (config.SHAPES / "tests" / "invalid_examples.ttl", False),
]


def summarise(report_graph):
    """Count violations per (focus node, path) so the console stays readable."""
    rows = collections.Counter()
    for result in report_graph.subjects(SH.resultSeverity, SH.Violation):
        focus = report_graph.value(result, SH.focusNode)
        path = report_graph.value(result, SH.resultPath)
        msg = report_graph.value(result, SH.resultMessage)
        short = lambda t: str(t).rsplit("/", 1)[-1].rsplit("#", 1)[-1] if t else "-"
        rows[(short(focus), short(path), str(msg)[:90])] += 1
    return rows


def main():
    shapes = Graph().parse(SHAPES)
    ontology = Graph().parse(config.ONTOLOGY / "wbmg.ttl")
    REPORTS.mkdir(parents=True, exist_ok=True)
    ok = True

    for data_file, expected in CHECKS:
        data = Graph().parse(data_file)
        conforms, report_graph, report_text = validate(
            data, shacl_graph=shapes, ont_graph=ontology, inference="rdfs",
            abort_on_first=False, allow_warnings=True)
        out = REPORTS / (data_file.stem + "_report.txt")
        out.write_text(report_text, encoding="utf-8")

        rows = summarise(report_graph)
        status = "PASS" if conforms == expected else "FAIL"
        ok &= conforms == expected
        print(f"[{status}] {data_file.name}: conforms={conforms} (expected {expected}), "
              f"{sum(rows.values())} violation(s) -> {out.relative_to(config.ROOT)}")
        for (focus, path, msg), n in sorted(rows.items())[:MAX_LINES]:
            print(f"    {focus:>8}  {path:<20} {msg}" + (f"  x{n}" if n > 1 else ""))
        if len(rows) > MAX_LINES:
            print(f"    ... {len(rows) - MAX_LINES} more, see the report file")

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
