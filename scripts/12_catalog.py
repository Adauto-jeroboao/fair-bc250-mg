"""
12_catalog.py

Writes the catalogue records (DCAT 3) for this project to metadata/catalog.ttl:

- a catalogue;
- the FAIRified water bodies of Minas Gerais (RDF), with its distributions;
- the two ontologies (ET-EDGV 3.0 hydrography layer and the application ontology);
- the IBGE source layers, which the FAIRified dataset was derived from.

The records carry the fields the FAIR Data Point default metadata schemas
require (title, publisher, licence, version, theme, conformsTo, media type,
download URL), so the same file can be loaded into a FAIR Data Point later.
Counts, sizes and the bounding box are computed from the files, so rerun after
the data changes. The download URL of each file distribution is the
distribution's own w3id identifier, which redirects to the file on GitHub
(w3id/fair-bc250-mg/.htaccess); the access URL is the file's page at the git tag
of VERSION, so it keeps pointing at the bytes this record describes.

Usage:
    python 12_catalog.py
"""
import re
from datetime import date
from pathlib import Path

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCAT, DCTERMS, FOAF, OWL, PROV, RDF, RDFS, XSD

from config import BASE, EDGV, WBO, WD

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "metadata" / "catalog.ttl"

VERSION = "0.5.5"
REPO = "https://github.com/Adauto-jeroboao/fair-bc250-mg"
RAW = f"https://raw.githubusercontent.com/Adauto-jeroboao/fair-bc250-mg/v{VERSION}/"
ISSUED = date(2026, 12, 18)

VCARD = Namespace("http://www.w3.org/2006/vcard/ns#")
SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")
EU = "http://publications.europa.eu/resource/authority/"
PUBLIC = URIRef(EU + "access-right/PUBLIC")
FILE_TYPE = {"text/turtle": URIRef(EU + "file-type/RDF_TURTLE"), "application/rdf+xml": URIRef(EU + "file-type/RDF_XML"),
             "application/gml+xml": URIRef(EU + "file-type/GML"), "application/zip": URIRef(EU + "file-type/ZIP"),
             "application/geo+json": URIRef(EU + "file-type/GEOJSON")}
CRS84 = URIRef("http://www.opengis.net/def/crs/OGC/1.3/CRS84")
ADMS = Namespace("http://www.w3.org/ns/adms#")
IANA = "http://www.iana.org/assignments/media-types/"
CC_BY = URIRef("https://creativecommons.org/licenses/by/4.0/")
INSPIRE_HY = URIRef("http://inspire.ec.europa.eu/theme/hy")          # INSPIRE theme Hydrography
EU_ENVI = URIRef("http://publications.europa.eu/resource/authority/data-theme/ENVI")
EU_THEMES = URIRef("http://publications.europa.eu/resource/authority/data-theme")
INSPIRE_THEMES = URIRef("http://inspire.ec.europa.eu/theme")
SIRGAS = URIRef("http://www.opengis.net/def/crs/EPSG/0/4674")
GEOSPARQL = URIRef("http://www.opengis.net/doc/IS/geosparql/1.1")
ET_EDGV_30 = URIRef("https://inde.gov.br/pdf/ET-EDGV_versao_3.0_2018_05_20.pdf")
DSG_JSON = URIRef("https://github.com/dsgoficial/modelagens/blob/master/edgv_300/master_file_300.json")
WFS = "https://geoservicos.ibge.gov.br/geoserver/wfs"
WKT = URIRef("http://www.opengis.net/ont/geosparql#wktLiteral")
# Zenodo archive of the repository. The concept DOI always resolves to the latest release.
DOI_ALL = URIRef("https://doi.org/10.5281/zenodo.25374962")

# Record IRIs, under the project's base (w3id.org redirect still to be registered).
CAT = URIRef(BASE + "catalog")
DS_WB = URIRef(BASE + "dataset/waterbodies-mg")
DS_ONT = URIRef(BASE + "dataset/ontologies")
DS_SRC = URIRef(BASE + "dataset/ibge-bc250-2025-hidrografia")
AUTHOR = URIRef(BASE + "agent/felipe-torres-schowantz")
IBGE = URIRef("http://www.wikidata.org/entity/Q268072")            # IBGE in Wikidata
DSG = URIRef("http://www.wikidata.org/entity/Q10266841")           # Diretoria de Serviço Geográfico
CONCAR = URIRef(BASE + "agent/concar")                  # not in Wikidata


def dist(slug):
    return URIRef(BASE + "distribution/" + slug)


def bbox(ttl: Path) -> str:
    """Bounding box of every WKT coordinate pair in the file (latitude, longitude: EPSG:4674 axis order)."""
    lat_min = lon_min = 999.0
    lat_max = lon_max = -999.0
    pair = re.compile(r"(-?\d+\.\d+) (-?\d+\.\d+)")
    with ttl.open(encoding="utf-8") as f:
        for line in f:
            if "asWKT" not in line:
                continue
            for la, lo in pair.findall(line):
                la, lo = float(la), float(lo)
                lat_min, lat_max = min(lat_min, la), max(lat_max, la)
                lon_min, lon_max = min(lon_min, lo), max(lon_max, lo)
    r = lambda v: f"{v:.4f}"
    ring = [(lat_min, lon_min), (lat_max, lon_min), (lat_max, lon_max), (lat_min, lon_max), (lat_min, lon_min)]
    sirgas = f"<{SIRGAS}> POLYGON ((" + ", ".join(f"{r(a)} {r(b)}" for a, b in ring) + "))"
    crs84 = f"<{CRS84}> POLYGON ((" + ", ".join(f"{r(b)} {r(a)}" for a, b in ring) + "))"   # lon lat, for harvesters
    return sirgas, crs84


def counts(ttl: Path):
    """Number of water bodies, drainage stretches and water features in the data."""
    g = Graph().parse(ttl)
    n = lambda cls: len(set(g.subjects(RDF.type, cls)))
    return n(EDGV.Massa_Dagua), n(EDGV.Trecho_Drenagem), n(WBO.WaterFeature)


def lf_size(path: Path) -> int:
    """Size with LF line ends, as git stores the file (a Windows checkout may have CRLF)."""
    return len(path.read_bytes().replace(b"\r\n", b"\n"))


def add_text(g, s, p, en, pt):
    g.add((s, p, Literal(en, lang="en")))
    g.add((s, p, Literal(pt, lang="pt")))


def new_dist(g, ds, slug, title, media):
    d = dist(slug)
    g.add((ds, DCAT.distribution, d))
    g.add((d, DCTERMS.isPartOf, ds))
    g.add((d, RDF.type, DCAT.Distribution))
    g.add((d, DCTERMS.title, Literal(title, lang="en")))
    g.add((d, DCAT.mediaType, URIRef(IANA + media)))
    if media in FILE_TYPE:
        g.add((d, DCTERMS.format, FILE_TYPE[media]))
    return d


def add_dist(g, ds, slug, title, path, media, conforms=None):
    d = new_dist(g, ds, slug, title, media)
    g.add((d, DCAT.downloadURL, d))                  # w3id identifier, redirects to the file
    g.add((d, DCAT.accessURL, URIRef(f"{REPO}/blob/v{VERSION}/{path}")))
    g.add((d, DCTERMS.license, CC_BY))
    g.add((d, DCAT.byteSize, Literal(lf_size(ROOT / path), datatype=XSD.nonNegativeInteger)))
    if conforms:
        g.add((d, DCTERMS.conformsTo, conforms))
    return d


def zenodo(g, ds, slug):
    """The Zenodo archive (zip of the whole repository); the concept DOI always gives the latest release."""
    z = new_dist(g, ds, slug, "Zenodo archive of the latest release (zip, with data and ontologies)", "application/zip")
    g.add((z, DCAT.accessURL, DOI_ALL))
    g.add((z, DCTERMS.license, CC_BY))


def common(g, s):
    """Fields every record shares."""
    g.add((s, DCTERMS.publisher, AUTHOR))
    g.add((s, DCTERMS.creator, AUTHOR))
    g.add((s, DCTERMS.license, CC_BY))
    g.add((s, DCTERMS.issued, Literal(ISSUED, datatype=XSD.date)))
    g.add((s, DCTERMS.modified, Literal(ISSUED, datatype=XSD.date)))
    g.add((s, URIRef(str(DCAT) + "version"), Literal(VERSION)))   # DCAT 3 term
    g.add((s, DCAT.landingPage, URIRef(REPO)))
    g.add((s, DCAT.contactPoint, URIRef(BASE + "contact")))
    g.add((s, DCTERMS.language, URIRef(EU + "language/ENG")))
    g.add((s, DCTERMS.language, URIRef(EU + "language/POR")))


def rights(g, s, en):
    r = BNode()
    g.add((s, DCTERMS.rights, r))
    g.add((r, RDF.type, DCTERMS.RightsStatement))
    g.add((r, RDFS.label, Literal(en, lang="en")))
    g.add((s, DCTERMS.accessRights, PUBLIC))


def main():
    n_wb, n_ds, n_wf = counts(ROOT / "data/processed/waterbodies_mg.ttl")
    fmt = lambda n: f"{n:,}"                       # 1,607
    fmt_pt = lambda n: f"{n:,}".replace(",", ".")  # 1.607
    g = Graph()
    for p, ns in {"dcat": DCAT, "dct": DCTERMS, "foaf": FOAF, "prov": PROV, "vcard": VCARD,
                  "adms": ADMS, "skos": SKOS, "wd": WD, "owl": OWL, "xsd": XSD, "rdfs": RDFS}.items():
        g.bind(p, ns)
    g.bind("fbm", BASE)

    # Agents and contact point
    g.add((AUTHOR, RDF.type, FOAF.Person))
    g.add((AUTHOR, FOAF.name, Literal("Felipe Torres Schowantz")))
    contact = URIRef(BASE + "contact")
    g.add((contact, RDF.type, VCARD.Kind))
    g.add((contact, VCARD.fn, Literal("Felipe Torres Schowantz")))
    g.add((contact, VCARD.hasURL, URIRef(REPO + "/issues")))
    g.add((IBGE, RDF.type, FOAF.Organization))
    add_text(g, IBGE, FOAF.name, "Brazilian Institute of Geography and Statistics (IBGE)",
             "Instituto Brasileiro de Geografia e Estatística (IBGE)")
    g.add((DSG, RDF.type, FOAF.Organization))
    add_text(g, DSG, FOAF.name, "Directorate of Geographic Service of the Brazilian Army (DSG)",
             "Diretoria de Serviço Geográfico do Exército Brasileiro (DSG)")
    g.add((CONCAR, RDF.type, FOAF.Organization))
    add_text(g, CONCAR, FOAF.name, "National Cartography Commission of Brazil (CONCAR)",
             "Comissão Nacional de Cartografia (CONCAR)")

    # Standards the records point to
    for iri, en, pt, pub in [
        (ET_EDGV_30, "ET-EDGV 3.0: Technical Specification for the Structuring of Vector Geospatial Data, version 3.0",
         "ET-EDGV 3.0: Especificação Técnica para a Estruturação de Dados Geoespaciais Vetoriais, versão 3.0", CONCAR),
        (DSG_JSON, "EDGV 3.0 model in JSON (master_file_300.json), DSG",
         "Modelagem EDGV 3.0 em JSON (master_file_300.json), DSG", DSG),
    ]:
        g.add((iri, RDF.type, DCTERMS.Standard))
        add_text(g, iri, DCTERMS.title, en, pt)
        g.add((iri, DCTERMS.publisher, pub))
    g.add((GEOSPARQL, RDF.type, DCTERMS.Standard))
    g.add((GEOSPARQL, DCTERMS.title, Literal("OGC GeoSPARQL 1.1", lang="en")))

    # Catalogue
    g.add((CAT, RDF.type, DCAT.Catalog))
    add_text(g, CAT, DCTERMS.title, "FAIR BC250 hydrography of Minas Gerais",
             "Hidrografia da BC250 em Minas Gerais, versão FAIR")
    add_text(g, CAT, DCTERMS.description,
             "Catalogue of the FAIRified water bodies of the IBGE BC250 2025 for Minas Gerais, the ontologies that describe them and their IBGE source.",
             "Catálogo das massas d'água da BC250 2025 do IBGE em Minas Gerais em versão FAIR, das ontologias que as descrevem e da fonte no IBGE.")
    common(g, CAT)
    g.add((CAT, DCAT.themeTaxonomy, INSPIRE_THEMES))
    g.add((CAT, DCAT.themeTaxonomy, EU_THEMES))
    g.add((CAT, FOAF.homepage, URIRef(REPO)))
    doi = BNode()
    g.add((CAT, ADMS.identifier, doi))
    g.add((doi, RDF.type, ADMS.Identifier))
    g.add((doi, SKOS.notation, Literal(str(DOI_ALL).split("doi.org/")[1])))
    g.add((doi, ADMS.schemaAgency, Literal("DataCite")))
    g.add((doi, RDFS.comment, Literal("Concept DOI of the Zenodo archive of this repository (all releases).", lang="en")))
    for ds in (DS_WB, DS_ONT, DS_SRC):
        g.add((CAT, DCAT.dataset, ds))
        g.add((ds, DCTERMS.isPartOf, CAT))

    # FAIRified water bodies
    g.add((DS_WB, RDF.type, DCAT.Dataset))
    add_text(g, DS_WB, DCTERMS.title,
             "Water bodies of Minas Gerais from the IBGE BC250 2025, as linked data",
             "Massas d'água de Minas Gerais da BC250 2025 do IBGE, como dados ligados")
    add_text(g, DS_WB, DCTERMS.description,
             f"The {fmt(n_wb)} water body polygons of the IBGE Continuous Cartographic Base at 1:250,000 (BC250, 2025 edition) "
             f"inside Minas Gerais, the {fmt(n_ds)} drainage lines that cross them and the {fmt(n_wf)} water features (whole rivers, "
             "lakes and reservoirs) they form, in RDF. Classes and code values follow the ET-EDGV 3.0 of DSG and CONCAR; "
             "geometries are GeoSPARQL WKT in SIRGAS 2000; every record links to its IBGE source record (PROV-O) and, "
             "where known, to Wikidata and GeoNames.",
             f"Os {fmt_pt(n_wb)} polígonos de massa d'água da Base Cartográfica Contínua do IBGE na escala 1:250.000 (BC250, edição 2025) "
             f"dentro de Minas Gerais, os {fmt_pt(n_ds)} trechos de drenagem que os cruzam e as {fmt_pt(n_wf)} feições hídricas (rios, lagos e "
             "represas inteiros) que eles formam, em RDF. Classes e valores seguem a ET-EDGV 3.0 da DSG e da CONCAR; as "
             "geometrias são WKT GeoSPARQL em SIRGAS 2000; cada registro aponta para o registro de origem no IBGE (PROV-O) "
             "e, quando conhecido, para o Wikidata e o GeoNames.")
    common(g, DS_WB)
    rights(g, DS_WB, "Derived from IBGE BC250 2025, open government data (Decree 8.777/2016). "
                     "Reuse under CC BY 4.0, attributing IBGE and this work.")
    for kw_en, kw_pt in [("water body", "massa d'água"), ("hydrography", "hidrografia"), ("lake", "lago"),
                         ("river", "rio"), ("reservoir", "represa"), ("Minas Gerais", "Minas Gerais"),
                         ("BC250", "BC250"), ("ET-EDGV", "ET-EDGV"), ("linked data", "dados ligados")]:
        g.add((DS_WB, DCAT.keyword, Literal(kw_en, lang="en")))
        g.add((DS_WB, DCAT.keyword, Literal(kw_pt, lang="pt")))
    g.add((DS_WB, DCAT.theme, INSPIRE_HY))
    g.add((DS_WB, DCAT.theme, EU_ENVI))
    g.add((DS_WB, DCTERMS.spatial, WD.Q39109))
    for box in bbox(ROOT / "data/processed/waterbodies_mg.ttl"):
        loc = BNode()
        g.add((DS_WB, DCTERMS.spatial, loc))
        g.add((loc, RDF.type, DCTERMS.Location))
        g.add((loc, DCAT.bbox, Literal(box, datatype=WKT)))
    g.add((DS_WB, DCTERMS.conformsTo, ET_EDGV_30))
    g.add((DS_WB, DCTERMS.conformsTo, DSG_JSON))
    g.add((DS_WB, DCTERMS.conformsTo, GEOSPARQL))
    g.add((DS_WB, DCTERMS.conformsTo, URIRef("https://w3id.org/fair-bc250-mg/ontology")))
    g.add((DS_WB, PROV.wasDerivedFrom, DS_SRC))
    g.add((DS_WB, DCTERMS.source, DS_SRC))
    g.add((DS_WB, ADMS.versionNotes, Literal(
        f"Release v{VERSION}; data built by scripts 01 to 04 of the repository; map scale 1:250,000.", lang="en")))
    add_dist(g, DS_WB, "waterbodies-mg-ttl", "Water bodies of Minas Gerais, complete (Turtle)",
             "data/processed/waterbodies_mg.ttl", "text/turtle")
    add_dist(g, DS_WB, "waterbodies-mg-sample-ttl", "Water bodies of Minas Gerais, sample (Turtle)",
             "data/processed/waterbodies_mg_sample.ttl", "text/turtle")
    # The original IBGE data, as the WFS returned it (data/original/, see 13_original_data.py).
    xsd_wb = URIRef(RAW + "data/original/CCAR_BC250_2025_hid_massa_dagua_a.xsd")
    xsd_ds = URIRef(RAW + "data/original/CCAR_BC250_2025_hid_trecho_drenagem_l.xsd")
    d = add_dist(g, DS_WB, "original-massa-dagua-gml",
                 "Original IBGE water bodies, as returned by the WFS for the Minas Gerais bounding box (GML 3.2)",
                 "data/original/CCAR_BC250_2025_hid_massa_dagua_a.gml", "application/gml+xml", conforms=xsd_wb)
    g.add((d, PROV.wasDerivedFrom, DS_SRC))
    d = add_dist(g, DS_WB, "original-trecho-drenagem-geojson",
                 "Original IBGE drainage lines that cross the Minas Gerais water bodies, features unchanged (GeoJSON)",
                 "data/original/CCAR_BC250_2025_hid_trecho_drenagem_l_mg.geojson", "application/geo+json", conforms=xsd_ds)
    g.add((d, PROV.wasDerivedFrom, DS_SRC))
    zenodo(g, DS_WB, "waterbodies-mg-zenodo")

    # Ontologies
    g.add((DS_ONT, RDF.type, DCAT.Dataset))
    add_text(g, DS_ONT, DCTERMS.title,
             "Ontologies: ET-EDGV 3.0 hydrography and the water body application ontology",
             "Ontologias: hidrografia da ET-EDGV 3.0 e ontologia de aplicação das massas d'água")
    add_text(g, DS_ONT, DCTERMS.description,
             "Two OWL ontologies. The first encodes the hydrography classes, attributes and code lists of the ET-EDGV 3.0 "
             "(DSG, CONCAR) with their definitions in Portuguese and English; terms of ET-EDGV 2.1.3 are kept as deprecated "
             "and linked to their 3.0 replacement. The second defines lakes, reservoirs and rivers from the ET-EDGV attributes, "
             "groups polygons and drainage lines into whole water features, and maps the terms to Wikidata, GeoNames, ENVO, "
             "INSPIRE and GeoSPARQL.",
             "Duas ontologias OWL. A primeira codifica as classes, atributos e listas de códigos de hidrografia da ET-EDGV 3.0 "
             "(DSG, CONCAR) com as definições em português e inglês; os termos da ET-EDGV 2.1.3 ficam como obsoletos, ligados ao "
             "termo da 3.0 que os substitui. A segunda define lagos, represas e rios a partir dos atributos da ET-EDGV, agrupa "
             "polígonos e trechos de drenagem em feições hídricas inteiras e liga os termos ao Wikidata, GeoNames, ENVO, INSPIRE "
             "e GeoSPARQL.")
    common(g, DS_ONT)
    for kw in ("ontology", "OWL", "SKOS", "ET-EDGV", "hydrography"):
        g.add((DS_ONT, DCAT.keyword, Literal(kw, lang="en")))
    g.add((DS_ONT, DCAT.theme, INSPIRE_HY))
    g.add((DS_ONT, DCTERMS.conformsTo, ET_EDGV_30))
    g.add((DS_ONT, DCTERMS.conformsTo, DSG_JSON))
    g.add((DS_ONT, DCTERMS.spatial, WD.Q155))                       # the ET-EDGV is a Brazilian specification
    g.add((DS_ONT, DCTERMS.source, ET_EDGV_30))
    g.add((DS_ONT, PROV.wasDerivedFrom, ET_EDGV_30))
    g.add((DS_ONT, DCTERMS.hasPart, URIRef("https://w3id.org/fair-bc250-mg/edgv")))
    g.add((DS_ONT, DCTERMS.hasPart, URIRef("https://w3id.org/fair-bc250-mg/ontology")))
    owl_std = URIRef("http://www.w3.org/TR/owl2-overview/")
    for slug, title, path, media in [
        ("edgv-hidrografia-ttl", "ET-EDGV 3.0 hydrography (Turtle)", "ontology/edgv-hidrografia.ttl", "text/turtle"),
        ("edgv-hidrografia-owl", "ET-EDGV 3.0 hydrography (RDF/XML)", "ontology/edgv-hidrografia.owl", "application/rdf+xml"),
        ("wbmg-ttl", "Water body application ontology (Turtle)", "ontology/wbmg.ttl", "text/turtle"),
        ("wbmg-owl", "Water body application ontology (RDF/XML)", "ontology/wbmg.owl", "application/rdf+xml"),
    ]:
        add_dist(g, DS_ONT, slug, title, path, media, conforms=owl_std)
    rights(g, DS_ONT, "Reuse under CC BY 4.0. The ontology encodes the ET-EDGV 3.0 of DSG and CONCAR.")
    zenodo(g, DS_ONT, "ontologies-zenodo")

    # IBGE source
    g.add((DS_SRC, RDF.type, DCAT.Dataset))
    add_text(g, DS_SRC, DCTERMS.title,
             "IBGE BC250 2025: water bodies and drainage stretches (WFS layers)",
             "IBGE BC250 2025: massas d'água e trechos de drenagem (camadas WFS)")
    add_text(g, DS_SRC, DCTERMS.description,
             "Source layers CCAR:BC250_2025_hid_massa_dagua_a and CCAR:BC250_2025_hid_trecho_drenagem_l of the IBGE WFS, "
             "the Continuous Cartographic Base of Brazil at 1:250,000, 2025 edition.",
             "Camadas de origem CCAR:BC250_2025_hid_massa_dagua_a e CCAR:BC250_2025_hid_trecho_drenagem_l do WFS do IBGE, "
             "Base Cartográfica Contínua do Brasil na escala 1:250.000, edição 2025.")
    g.add((DS_SRC, DCTERMS.publisher, IBGE))
    rights(g, DS_SRC, "Open government data (Decree 8.777/2016), reused with attribution to IBGE.")
    g.add((DS_SRC, DCAT.theme, INSPIRE_HY))
    g.add((DS_SRC, DCTERMS.conformsTo, ET_EDGV_30))
    g.add((DS_SRC, DCTERMS.spatial, WD.Q155))                       # Brazil
    service = URIRef(BASE + "service/ibge-wfs")
    g.add((service, RDF.type, DCAT.DataService))
    g.add((service, DCTERMS.title, Literal("IBGE GeoServer WFS", lang="en")))
    g.add((service, DCAT.endpointURL, URIRef(WFS)))
    g.add((service, DCAT.endpointDescription, URIRef(f"{WFS}?service=WFS&version=2.0.0&request=GetCapabilities")))
    g.add((service, DCTERMS.conformsTo, URIRef("http://www.opengis.net/def/serviceType/ogc/wfs")))
    g.add((service, DCTERMS.publisher, IBGE))
    g.add((service, DCAT.servesDataset, DS_SRC))
    for layer in ("CCAR:BC250_2025_hid_massa_dagua_a", "CCAR:BC250_2025_hid_trecho_drenagem_l"):
        d = new_dist(g, DS_SRC, "ibge-wfs-" + layer.split("_", 3)[-1].replace("_", "-"),
                     f"WFS layer {layer} (GML)", "application/gml+xml")
        g.add((d, DCAT.accessURL, URIRef(f"{WFS}?service=WFS&version=2.0.0&request=GetCapabilities")))
        g.add((d, DCAT.downloadURL, URIRef(f"{WFS}?service=WFS&version=2.0.0&request=GetFeature&typeNames={layer}&count=10")))
        g.add((d, DCAT.accessService, service))
        g.add((d, RDFS.comment, Literal("The download link returns the first 10 features; remove count to get the whole layer "
                                        "(large, paged by the server).", lang="en")))

    OUT.parent.mkdir(exist_ok=True)
    g.serialize(OUT, format="turtle")
    print(f"-> {OUT.relative_to(ROOT)}  ({len(g)} triples)")


if __name__ == "__main__":
    main()
