"""
12_static_fdp.py

Writes a static FAIR Data Point (FDP) to docs/fdp/, which GitHub Pages serves at
https://adauto-jeroboao.github.io/fair-bc250-mg/fdp/ . There is no server to run: every
record is a Turtle file, and its IRI is the address of that file.

    index.ttl                 the FAIR Data Point (fdp-o:FAIRDataPoint), links to the catalogue
    catalog.ttl               the catalogue, links to the datasets
    dataset-*.ttl             the datasets, link to their distributions
    distribution-*.ttl        the distributions, link to the files
    index.html                the same records as a page for people

The records come from metadata/catalog.ttl (11_catalog.py) and are fitted to the FDP schemas
by the functions of 06_publish_fdp.py, so they say the same as those of the FDP software. The
project IRI of each record is kept as dct:identifier. What a static FDP does not have is the
FDP's REST API, its edit forms and content negotiation (the Turtle has its own address).

Checks: every link between records leads to a file, and every dataset and distribution
conforms to metadata/schemas/.

Usage:
    python 12_static_fdp.py
"""
import html
import importlib
import sys
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCAT, DCTERMS, FOAF, RDF, RDFS, XSD

fdp = importlib.import_module("06_publish_fdp")

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "fdp"
SITE = "https://adauto-jeroboao.github.io/fair-bc250-mg/fdp/"
FDPO = Namespace("https://w3id.org/fdp/fdp-o#")
LDP = Namespace("http://www.w3.org/ns/ldp#")
DATACITE = Namespace("http://purl.org/spar/datacite/")
R3D = Namespace("http://www.re3data.org/schema/3-0#")
VERSION = URIRef(str(DCAT) + "version")
HOME = URIRef(SITE + "index.ttl")


def record(src, node, iri, parent, day, skip=()):
    """The record as 06_publish_fdp.py sends it to the FDP software, with `iri` as its subject,
    plus what that software adds: label, metadata identifier and metadata dates."""
    body = Graph().parse(data=fdp.record(src, node, parent, skip), format="turtle")
    g = Graph()
    for prefix, ns in src.namespaces():
        g.bind(prefix, ns)
    for s, p, o in body:
        g.add((iri if s == fdp.PLACEHOLDER else s, p, o))
    fdp_fields(g, iri, day)
    return g


def fdp_fields(g, iri, day):
    ident = URIRef(str(iri) + "#identifier")
    stamp = Literal(f"{day}T00:00:00Z", datatype=XSD.dateTime)
    g.bind("fdp-o", FDPO)
    g.bind("ldp", LDP)
    g.bind("r3d", R3D)
    g.add((iri, RDF.type, DCAT.Resource))
    g.add((iri, RDFS.label, Literal(str(g.value(iri, DCTERMS.title)))))
    g.add((iri, FDPO.metadataIdentifier, ident))
    g.add((ident, RDF.type, DATACITE.Identifier))
    g.add((ident, DCTERMS.identifier, Literal(str(iri))))
    g.add((iri, FDPO.metadataIssued, stamp))
    g.add((iri, FDPO.metadataModified, stamp))


def contain(g, parent, relation, children, title):
    """The links to the child records, also as the LDP container an FDP client follows."""
    box = URIRef(str(parent) + "#members")
    g.add((box, RDF.type, LDP.DirectContainer))
    g.add((box, DCTERMS.title, Literal(title)))
    g.add((box, LDP.membershipResource, parent))
    g.add((box, LDP.hasMemberRelation, relation))
    for child in children:
        g.add((parent, relation, child))
        g.add((box, LDP.contains, child))


def root_record(src, catalog, cat_iri, day):
    g = Graph()
    for prefix, ns in src.namespaces():
        g.bind(prefix, ns)
    page = src.value(catalog, DCAT.landingPage)
    agent = src.value(catalog, DCTERMS.publisher)
    title = next(str(t) for t in src.objects(catalog, DCTERMS.title) if t.language == "en")
    for kind in (FDPO.FAIRDataPoint, FDPO.MetadataService, DCAT.DataService):
        g.add((HOME, RDF.type, kind))
    g.add((HOME, DCTERMS.title, Literal(title + " — FAIR Data Point", lang="en")))
    g.add((HOME, DCTERMS.description, Literal(
        "FAIR Data Point of the fair-bc250-mg project, served as static files. It describes the water "
        "bodies of the state of Minas Gerais, Brazil, from the IBGE BC250 continuous cartographic base "
        "(2025 edition), published as linked data, and the ontologies they use, which encode the "
        "hydrography of the ET-EDGV 3.0 (DSG, CONCAR).", lang="en")))
    g.add((HOME, DCTERMS.publisher, agent))
    g.add((HOME, DCTERMS.language, fdp.ENGLISH))
    g.add((HOME, DCTERMS.license, src.value(catalog, DCTERMS.license)))
    g.add((HOME, DCTERMS.accessRights, URIRef("http://publications.europa.eu/resource/authority/access-right/PUBLIC")))
    g.add((HOME, VERSION, src.value(catalog, VERSION)))
    g.add((HOME, DCAT.endpointURL, HOME))
    g.add((HOME, DCAT.landingPage, URIRef(SITE)))
    g.add((HOME, FOAF.homepage, page))
    fdp.copy_cbd(src, g, agent)
    g.add((agent, RDF.type, FOAF.Agent))
    fdp_fields(g, HOME, day)
    g.add((HOME, R3D.repositoryIdentifier, URIRef(str(HOME) + "#identifier")))
    contain(g, HOME, FDPO.metadataCatalog, [cat_iri], "Catalogs")
    return g


def page_html(records, tree):
    """index.html: the records as nested lists, each with a link to its Turtle."""
    def text(iri, p):
        return html.escape(str(records[iri].value(iri, p) or ""))

    def turtle(iri):
        name = str(iri)[len(SITE):]
        return f'<a class="ttl" href="{name}">{name}</a>'

    cat = next(iter(tree))
    out = []
    for ds, dists in tree[cat].items():
        out.append(f"<section>\n<h2>{text(ds, DCTERMS.title)}</h2>\n<p>{text(ds, DCTERMS.description)}</p>\n"
                   f"<p class=\"meta\">Version {text(ds, VERSION)} · record: {turtle(ds)}</p>\n"
                   "<table>\n<thead><tr><th>Distribution</th><th>Get it</th><th>Record</th></tr></thead>\n<tbody>")
        for d in dists:
            g = records[d]
            url = g.value(d, DCAT.downloadURL) or g.value(d, DCAT.accessURL)
            label = "download" if g.value(d, DCAT.downloadURL) else "open"
            out.append(f"<tr><td>{text(d, DCTERMS.title)}</td><td><a href=\"{html.escape(str(url))}\">{label}</a></td>"
                       f"<td>{turtle(d)}</td></tr>")
        out.append("</tbody>\n</table>\n</section>")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{text(HOME, DCTERMS.title)}</title>
<meta name="description" content="{text(HOME, DCTERMS.description)}">
<link rel="alternate" type="text/turtle" href="index.ttl">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header>
<h1>{text(HOME, DCTERMS.title)}</h1>
<p>{text(HOME, DCTERMS.description)}</p>
<p class="meta">Version {text(HOME, VERSION)} · FAIR Data Point: {turtle(HOME)} · catalogue: {turtle(cat)}</p>
</header>
<main>
{chr(10).join(out)}
<section>
<h2>For software</h2>
<p>Start at <a href="index.ttl">{HOME}</a> and follow <code>fdp-o:metadataCatalog</code>, <code>dcat:dataset</code>
and <code>dcat:distribution</code>. Every record is a Turtle file at its own address. This FAIR Data Point is a set of
static files: it has no REST API and no content negotiation.</p>
</section>
</main>
<footer><p><a href="../query/">Query the data with SPARQL</a> ·
<a href="https://github.com/Adauto-jeroboao/fair-bc250-mg">Repository</a> ·
<a href="https://doi.org/10.5281/zenodo.25374962">DOI 10.5281/zenodo.25374962</a> ·
<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · Source data: IBGE, BC250 2025</p></footer>
</body>
</html>
"""


def check(records):
    """Follows the links as an index crawler does, and validates against our FDP schemas."""
    seen, queue = set(), [HOME]
    while queue:
        iri = queue.pop()
        if iri in seen:
            continue
        if iri not in records:
            sys.exit(f"link to a record that does not exist: {iri}")
        seen.add(iri)
        for p in (LDP.contains, FDPO.metadataCatalog, DCAT.dataset, DCAT.distribution):
            queue += list(records[iri].objects(None, p))
    if seen != set(records):
        sys.exit(f"records no link leads to: {set(records) - seen}")
    for kind, path in fdp.SCHEMAS.items():
        shapes = Graph().parse(path)
        for iri, g in records.items():
            if (iri, RDF.type, DCAT[kind]) in g:
                ok, _, report = validate(g, shacl_graph=shapes)
                if not ok and "Severity: sh:Violation" in report:
                    sys.exit(f"{iri}\n{report}")
    print(f"checked: {len(records)} records, all linked, valid against metadata/schemas/")


def main():
    src = Graph().parse(fdp.CATALOG_TTL)
    catalog = next(src.subjects(RDF.type, DCAT.Catalog))
    ours = src.value(catalog, DCTERMS.publisher)
    day = str(src.value(catalog, DCTERMS.modified) or src.value(catalog, DCTERMS.issued))[:10]

    cat_iri = URIRef(SITE + "catalog.ttl")
    records, tree = {}, {cat_iri: {}}
    records[cat_iri] = record(src, catalog, cat_iri, HOME, day, skip={DCAT.dataset})
    for ds in sorted(src.objects(catalog, DCAT.dataset)):
        if src.value(ds, DCTERMS.publisher) != ours:    # the IBGE source is described in catalog.ttl only
            continue
        ds_iri = URIRef(f"{SITE}dataset-{fdp.slug(ds)}.ttl")
        records[ds_iri] = record(src, ds, ds_iri, cat_iri, day, skip={DCAT.distribution})
        dists = []
        for dist in sorted(src.objects(ds, DCAT.distribution)):
            iri = URIRef(f"{SITE}distribution-{fdp.slug(dist)}.ttl")
            records[iri] = record(src, dist, iri, ds_iri, day)
            dists.append(iri)
        contain(records[ds_iri], ds_iri, DCAT.distribution, dists, "Distributions")
        tree[cat_iri][ds_iri] = dists
    contain(records[cat_iri], cat_iri, DCAT.dataset, list(tree[cat_iri]), "Datasets")
    records[HOME] = root_record(src, catalog, cat_iri, day)
    check(records)

    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.ttl"):
        old.unlink()
    for iri, g in records.items():
        (OUT / str(iri)[len(SITE):]).write_text(g.serialize(format="turtle"), encoding="utf-8", newline="\n")
    (OUT / "index.html").write_text(page_html(records, tree), encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
