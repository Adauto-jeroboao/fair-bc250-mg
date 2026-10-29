"""Shared paths, namespaces and constants for the pipeline."""
from pathlib import Path

from rdflib import Namespace
from rdflib.namespace import DCAT, DCTERMS, OWL, PROV, RDF, RDFS, SKOS, XSD

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"
PROCESSED = ROOT / "data" / "processed"
ONTOLOGY = ROOT / "ontology"
SHAPES = ROOT / "shapes"
METADATA = ROOT / "metadata"

# Source
WFS_URL = "https://geoservicos.ibge.gov.br/geoserver/wfs"
WATER_LAYER = "CCAR:BC250_2025_hid_massa_dagua_a"
CRS = "EPSG:4674"  # SIRGAS 2000
CRS_IRI = "http://www.opengis.net/def/crs/EPSG/0/4674"

# Our identifiers. Placeholder until a w3id.org redirect is registered.
BASE = Namespace("https://w3id.org/fair-bc250-mg/")
WB = Namespace(BASE + "waterbody/")       # one IRI per FID
GEOM = Namespace(BASE + "geometry/")
VOC = Namespace(BASE + "vocab/")          # SKOS concepts for IBGE codes

# External vocabularies
GEO = Namespace("http://www.opengis.net/ont/geosparql#")
SF = Namespace("http://www.opengis.net/ont/sf#")
ENVO = Namespace("http://purl.obolibrary.org/obo/ENVO_")
WD = Namespace("http://www.wikidata.org/entity/")
SCHEMA = Namespace("https://schema.org/")

MINAS_GERAIS = WD.Q39109

PREFIXES = {
    "wb": WB, "geom": GEOM, "voc": VOC, "geo": GEO, "sf": SF, "envo": ENVO,
    "wd": WD, "schema": SCHEMA, "dcat": DCAT, "dct": DCTERMS, "owl": OWL,
    "prov": PROV, "rdf": RDF, "rdfs": RDFS, "skos": SKOS, "xsd": XSD,
}
