"""
06_publish_fdp.py

Loads the catalogue records of metadata/catalog.ttl (written by 12_catalog.py)
into a FAIR Data Point through its REST API and publishes them:

    POST /tokens                       -> bearer token
    POST /catalog, /dataset, /distribution (Turtle), parent in dct:isPartOf
    PUT  {iri}/meta/state {"current": "PUBLISHED"}

The FDP gives every record its own IRI; the project IRI of each record is kept
as dct:identifier. Running the script again first deletes the catalogue with
the same title (and so its datasets and distributions), so it does not
duplicate records.

Settings come from environment variables:
    FDP_URL       default http://localhost:8080 (the local FDP of fdp/)
    FDP_EMAIL     default the documented local admin account
    FDP_PASSWORD  default the documented local password
For a public FDP, always set FDP_EMAIL and FDP_PASSWORD; the defaults are only
accepted for localhost.

Usage:
    python 06_publish_fdp.py
"""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from rdflib import BNode, Graph, Literal, URIRef
from rdflib.namespace import DCAT, DCTERMS, FOAF, RDF, XSD

ROOT = Path(__file__).resolve().parent.parent
CATALOG_TTL = ROOT / "metadata" / "catalog.ttl"

FDP = os.environ.get("FDP_URL", "http://localhost:8080").rstrip("/")
LOCAL = FDP.startswith(("http://localhost", "http://127.0.0.1"))
EMAIL = os.environ.get("FDP_EMAIL") or ("albert.einstein@example.com" if LOCAL else None)
PASSWORD = os.environ.get("FDP_PASSWORD") or ("password" if LOCAL else None)

DCAT_VERSION = URIRef(str(DCAT) + "version")
PLACEHOLDER = URIRef(FDP + "/new-record")


def call(method, path, token=None, body=None, ctype=None, accept="application/json"):
    url = path if path.startswith("http") else FDP + path
    req = urllib.request.Request(url, method=method, data=body.encode("utf-8") if body else None)
    if token:
        req.add_header("Authorization", "Bearer " + token)
    if ctype:
        req.add_header("Content-Type", ctype)
    req.add_header("Accept", accept)
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, r.headers, r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        sys.exit(f"{method} {url} -> {e.code}\n{e.read().decode('utf-8', 'replace')[:2000]}")


def copy_cbd(src: Graph, dst: Graph, node, as_node=None, skip=()):
    """Copies the triples of `node`, following blank nodes, renaming `node` to `as_node`."""
    subj = as_node or node
    for p, o in src.predicate_objects(node):
        if p in skip:
            continue
        dst.add((subj, p, o))
        if isinstance(o, BNode):
            copy_cbd(src, dst, o)


def record(src: Graph, node, parent, skip=()):
    """The Turtle body for one record: its own triples, its agents, the FDP-required fields."""
    g = Graph()
    for prefix, ns in src.namespaces():
        g.bind(prefix, ns)
    # The catalogue's own parent links point at project IRIs; the FDP needs its own instead.
    copy_cbd(src, g, node, PLACEHOLDER, set(skip) | {DCTERMS.isPartOf})
    g.add((PLACEHOLDER, DCTERMS.isPartOf, URIRef(parent)))
    g.add((PLACEHOLDER, DCTERMS.identifier, Literal(str(node))))
    version = src.value(node, DCAT_VERSION)
    if version is not None:                       # the FDP schema asks for dct:hasVersion
        g.add((PLACEHOLDER, DCTERMS.hasVersion, version))
    elif src.value(node, DCTERMS.hasVersion) is None:
        parent_version = next(src.objects(None, DCAT_VERSION), Literal("1.0"))
        g.add((PLACEHOLDER, DCTERMS.hasVersion, parent_version))
    if src.value(node, DCTERMS.publisher) is None:  # third-party distributions: inherit the publisher
        owner = next(src.subjects(DCAT.distribution, node))
        g.add((PLACEHOLDER, DCTERMS.publisher, src.value(owner, DCTERMS.publisher)))
    for agent in set(g.objects(PLACEHOLDER, DCTERMS.publisher)) | set(g.objects(PLACEHOLDER, DCTERMS.creator)):
        copy_cbd(src, g, agent)
    fdp_profile(g)
    # The FDP parses the body with the new record's IRI as base and wants it as the subject: <>.
    return g.serialize(format="turtle", base=str(PLACEHOLDER))


def fdp_profile(g: Graph):
    """Fits the record to the FDP 1.16 default SHACL schemas, which are stricter than DCAT:
    one title, description, language and agent name (the English one is kept), dct:rights
    only as an IRI, dates as xsd:dateTime and dcat:mediaType as a literal."""
    one = (DCTERMS.title, DCTERMS.description, FOAF.name)
    for s in set(g.subjects()):
        for p in one:
            vals = list(g.objects(s, p))
            if len(vals) > 1:
                keep = next((v for v in vals if getattr(v, "language", None) == "en"), vals[0])
                for v in vals:
                    if v != keep:
                        g.remove((s, p, v))
        langs = list(g.objects(s, DCTERMS.language))
        for v in langs[1:]:
            if not str(v).endswith(("/en", "/ENG")):
                g.remove((s, DCTERMS.language, v))
        langs = list(g.objects(s, DCTERMS.language))
        for v in langs[1:]:
            g.remove((s, DCTERMS.language, v))
        for v in list(g.objects(s, DCTERMS.rights)):
            if not isinstance(v, URIRef):          # rights statements are blank nodes here
                g.remove((s, DCTERMS.rights, v))
                g.remove((v, None, None))
        for p in (DCTERMS.issued, DCTERMS.modified):
            for v in list(g.objects(s, p)):
                if v.datatype == XSD.date:
                    g.remove((s, p, v))
                    g.add((s, p, Literal(f"{v}T00:00:00Z", datatype=XSD.dateTime)))
        for v in list(g.objects(s, DCAT.mediaType)):
            if isinstance(v, URIRef):
                g.remove((s, DCAT.mediaType, v))
                g.add((s, DCAT.mediaType, Literal(str(v).split("/media-types/")[-1])))


def create(kind, body, token):
    status, headers, _ = call("POST", "/" + kind, token, body, "text/turtle", accept="text/turtle")
    iri = headers.get("Location")
    if not iri:
        sys.exit(f"POST /{kind} returned {status} without a Location header")
    call("PUT", iri + "/meta/state", token, json.dumps({"current": "PUBLISHED"}), "application/json")
    return iri


def delete_old_catalogue(title, token):
    """Deletes catalogues of this FDP with the same title, so reruns replace instead of duplicate."""
    _, _, ttl = call("GET", FDP, accept="text/turtle")
    root = Graph().parse(data=ttl, format="turtle")
    for cat in set(root.objects(None, URIRef("http://www.w3.org/ns/ldp#contains"))):
        _, _, cttl = call("GET", str(cat), accept="text/turtle")
        titles = {str(t) for t in Graph().parse(data=cttl, format="turtle").objects(None, DCTERMS.title)}
        if title in titles:
            call("DELETE", str(cat), token)
            print("deleted old", cat)


def main():
    if not (EMAIL and PASSWORD):
        sys.exit("Set FDP_EMAIL and FDP_PASSWORD for a non-local FAIR Data Point.")
    src = Graph().parse(CATALOG_TTL)
    _, _, tok = call("POST", "/tokens", body=json.dumps({"email": EMAIL, "password": PASSWORD}), ctype="application/json")
    token = json.loads(tok)["token"]

    catalog = next(src.subjects(RDF.type, DCAT.Catalog))
    title = str(src.value(catalog, DCTERMS.title))
    delete_old_catalogue(title, token)

    cat_iri = create("catalog", record(src, catalog, FDP, skip={DCAT.dataset}), token)
    print("catalog", cat_iri)
    for ds in sorted(src.objects(catalog, DCAT.dataset)):
        ds_iri = create("dataset", record(src, ds, cat_iri, skip={DCAT.distribution}), token)
        print("  dataset", ds_iri, "<-", ds)
        for dist in sorted(src.objects(ds, DCAT.distribution)):
            body = record(src, dist, ds_iri)
            print("    distribution", create("distribution", body, token), "<-", dist)
    print(f"Published in {FDP}")


if __name__ == "__main__":
    main()
