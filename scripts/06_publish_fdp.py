"""
06_publish_fdp.py

Loads our metadata schemas (metadata/schemas/*.shacl.ttl) and the catalogue
records of metadata/catalog.ttl (written by 12_catalog.py) into a FAIR Data
Point through its REST API, publishes them, and saves each record as the FDP
serves it (Turtle) in metadata/fdp-records/ (the root record as fdp.ttl). It also
replaces the FDP's default root record ("My FAIR Data Point") with a description
of this FAIR Data Point taken from the catalogue:

    PUT  /metadata-schemas/{uuid}/draft, POST .../versions  (our Dataset and Distribution schemas)
    PUT  / (Turtle)                    root record: title, description, publisher, license, language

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
from rdflib.namespace import DCAT, DCTERMS, FOAF, RDF, RDFS, XSD

ROOT = Path(__file__).resolve().parent.parent
CATALOG_TTL = ROOT / "metadata" / "catalog.ttl"
SCHEMAS = {"Dataset": ROOT / "metadata" / "schemas" / "dataset.shacl.ttl",
           "Distribution": ROOT / "metadata" / "schemas" / "distribution.shacl.ttl"}
RECORDS = ROOT / "metadata" / "fdp-records"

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
    # FDP 1.16 asks for dct:hasVersion, FDP 1.18 for dcat:version: give both. Distributions
    # have no version of their own in catalog.ttl and take the release version.
    version = src.value(node, DCAT_VERSION) or next(src.objects(None, DCAT_VERSION), Literal("1.0"))
    g.set((PLACEHOLDER, DCAT_VERSION, version))
    g.set((PLACEHOLDER, DCTERMS.hasVersion, version))
    if src.value(node, DCTERMS.publisher) is None:  # third-party distributions: inherit the publisher
        owner = next(src.subjects(DCAT.distribution, node))
        g.add((PLACEHOLDER, DCTERMS.publisher, src.value(owner, DCTERMS.publisher)))
    for agent in set(g.objects(PLACEHOLDER, DCTERMS.publisher)) | set(g.objects(PLACEHOLDER, DCTERMS.creator)):
        copy_cbd(src, g, agent)
    fdp_profile(g)
    # The FDP parses the body with the new record's IRI as base and wants it as the subject: <>.
    return g.serialize(format="turtle", base=str(PLACEHOLDER))


def fdp_profile(g: Graph):
    """Fits the record to the FDP (1.16-1.18) default SHACL schemas, which are stricter than DCAT:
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


FDPO = "https://w3id.org/fdp/fdp-o#"
ADMS_IDENTIFIER = URIRef("http://www.w3.org/ns/adms#identifier")
SKOS_NOTATION = URIRef("http://www.w3.org/2004/02/skos/core#notation")
ENGLISH = URIRef("http://id.loc.gov/vocabulary/iso639-1/en")
# Root properties the FDP adds itself on every read or write; they are not sent back (an
# endpointURL sent back is stored and then served twice). fdp-o:metadataCatalog, the links to
# the catalogues, is stored in the root record and must be sent back.
FDP_MANAGED = {URIRef(FDPO + "metadataIssued"), URIRef(FDPO + "metadataModified"),
               URIRef(FDPO + "fdpSoftwareVersion"), DCTERMS.conformsTo, DCAT.endpointURL,
               URIRef("http://semanticscience.org/resource/SIO_000628")}       # FAIR metrics


def update_root(src: Graph, catalog, token):
    """Replaces the FDP's default root record ("My FAIR Data Point", lorem ipsum, "Default
    Publisher") with a description of this FAIR Data Point taken from the catalogue: PUT / with
    Turtle. The other root properties (identifier, access rights, version, uiLanguage, startDate...)
    are sent back unchanged, except those the FDP adds itself (FDP_MANAGED). Skips the PUT when
    the root already matches, so reruns change nothing."""
    _, _, ttl = call("GET", FDP, accept="text/turtle")
    cur = Graph().parse(data=ttl, format="turtle")
    root = next(cur.subjects(RDF.type, URIRef(FDPO + "FAIRDataPoint")))

    en = lambda p: next(str(v) for v in src.objects(catalog, p) if v.language == "en")
    doi = next((str(src.value(i, SKOS_NOTATION)) for i in src.objects(catalog, ADMS_IDENTIFIER)), None)
    page = src.value(catalog, DCAT.landingPage)
    agent = src.value(catalog, DCTERMS.publisher)
    title = en(DCTERMS.title) + " — FAIR Data Point"
    description = (
        "Local FAIR Data Point of the fair-bc250-mg project. It publishes the water bodies of the "
        "state of Minas Gerais, Brazil, from the IBGE BC250 continuous cartographic base (2025 "
        "edition) as linked data, described with an OWL hydrography ontology that encodes the "
        "ET-EDGV 3.0 (DSG, CONCAR), together with the ontologies themselves. "
        f"Source code: {page}" + (f"; archive: https://doi.org/{doi} (DOI {doi})." if doi else "."))
    want = {DCTERMS.title: Literal(title), RDFS.label: Literal(title),
            DCTERMS.description: Literal(description), DCTERMS.publisher: agent,
            DCTERMS.language: ENGLISH, DCTERMS.license: src.value(catalog, DCTERMS.license)}

    if (all(set(cur.objects(root, p)) == {v} for p, v in want.items())
            and cur.value(agent, FOAF.name) == src.value(agent, FOAF.name)):
        print("root record: already ours")
        return

    g = Graph()
    for prefix, ns in cur.namespaces():
        g.bind(prefix, ns)
    old_agents = set(cur.objects(root, DCTERMS.publisher))
    for p, o in cur.predicate_objects(root):
        if p in want or p in FDP_MANAGED:
            continue
        g.add((root, p, o))
        # Hash IRIs (#identifier, #accessRights) and blank nodes are part of the root record.
        if isinstance(o, BNode) or str(o).startswith(str(root) + "#"):
            copy_cbd(cur, g, o)
    for p, v in want.items():
        g.add((root, p, v))
    copy_cbd(src, g, agent)
    g.add((agent, RDF.type, FOAF.Agent))    # the FDP's AgentShape targets foaf:Agent
    fdp_profile(g)
    call("PUT", "/", token, g.serialize(format="turtle"), "text/turtle", accept="text/turtle")
    print("root record:", title, "| publisher", src.value(agent, FOAF.name),
          "(was", ", ".join(str(cur.value(a, FOAF.name)) for a in old_agents) + ")")


def load_schemas(token):
    """Replaces the FDP's Dataset and Distribution schemas with ours, as a new published version."""
    _, _, listing = call("GET", "/metadata-schemas", token)
    by_name = {sch["name"]: sch for sch in json.loads(listing)}
    for name, path in SCHEMAS.items():
        definition = path.read_text(encoding="utf-8")
        _, _, full = call("GET", "/metadata-schemas/" + by_name[name]["uuid"], token)
        sch = json.loads(full)
        latest = sch["latest"]
        if latest["definition"].strip() == definition.strip():
            print(f"schema {name}: already ours ({latest['version']})")
            continue
        change = {"name": name, "description": f"{name} schema of the fair-bc250-mg project ({path.name})",
                  "abstractSchema": latest["abstractSchema"], "definition": definition,
                  "extendsSchemaUuids": latest["extendsSchemaUuids"],
                  "suggestedResourceName": latest["suggestedResourceName"],
                  "suggestedUrlPrefix": latest["suggestedUrlPrefix"]}
        call("PUT", f"/metadata-schemas/{sch['uuid']}/draft", token, json.dumps(change), "application/json")
        major, minor, patch = (int(x) for x in latest["version"].split("."))
        version = f"{major}.{minor + 1}.0"
        release = {"version": version, "description": f"fair-bc250-mg {path.name}", "published": False}  # "published" = shared with other FDPs
        call("POST", f"/metadata-schemas/{sch['uuid']}/versions", token, json.dumps(release), "application/json")
        print(f"schema {name}: {latest['version']} -> {version} ({path.name})")


def save_record(iri, name):
    """Saves a record as the FDP serves it (what the client's ttl button shows)."""
    _, _, ttl = call("GET", iri, accept="text/turtle")
    RECORDS.mkdir(parents=True, exist_ok=True)
    (RECORDS / f"{name}.ttl").write_text(ttl, encoding="utf-8", newline="\n")


def slug(iri):
    return str(iri).rstrip("/").rsplit("/", 1)[-1]


def main():
    if not (EMAIL and PASSWORD):
        sys.exit("Set FDP_EMAIL and FDP_PASSWORD for a non-local FAIR Data Point.")
    src = Graph().parse(CATALOG_TTL)
    _, _, tok = call("POST", "/tokens", body=json.dumps({"email": EMAIL, "password": PASSWORD}), ctype="application/json")
    token = json.loads(tok)["token"]

    load_schemas(token)
    catalog = next(src.subjects(RDF.type, DCAT.Catalog))
    title = next(str(t) for t in src.objects(catalog, DCTERMS.title) if t.language == "en")
    update_root(src, catalog, token)
    delete_old_catalogue(title, token)

    cat_iri = create("catalog", record(src, catalog, FDP, skip={DCAT.dataset}), token)
    print("catalog", cat_iri)
    for old in RECORDS.glob("*.ttl") if RECORDS.exists() else []:
        old.unlink()
    save_record(cat_iri, "catalog")
    ours = src.value(catalog, DCTERMS.publisher)
    for ds in sorted(src.objects(catalog, DCAT.dataset)):
        if src.value(ds, DCTERMS.publisher) != ours:   # the IBGE source is described in catalog.ttl only
            print("  skipped (not ours):", ds)
            continue
        ds_iri = create("dataset", record(src, ds, cat_iri, skip={DCAT.distribution}), token)
        print("  dataset", ds_iri, "<-", ds)
        for dist in sorted(src.objects(ds, DCAT.distribution)):
            dist_iri = create("distribution", record(src, dist, ds_iri), token)
            print("    distribution", dist_iri, "<-", dist)
            save_record(dist_iri, "distribution-" + slug(dist))
        save_record(ds_iri, "dataset-" + slug(ds))      # after its distributions, so it lists them
    save_record(cat_iri, "catalog")                 # again, now that it lists its datasets
    save_record(FDP, "fdp")                         # the root record, listing the new catalogue
    print(f"Published in {FDP}; records saved in {RECORDS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
