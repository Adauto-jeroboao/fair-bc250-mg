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
DRAINAGE_LAYER = "CCAR:BC250_2025_hid_trecho_drenagem_l"
# IBGE boundary of Minas Gerais (one feature, lon/lat as read by geopandas): used to
# select the water bodies (02) and to compute their relation to the state (04).
STATE_LAYER = "CCAR:BC250_2025_lml_unidade_federacao_a"
STATE_GML = RAW / "CCAR_BC250_2025_lml_unidade_federacao_a.gml"
MUNICIPALITY_LAYER = "CCAR:BC250_2025_lml_municipio_a"   # the 853 municipalities of the state (14)
MUNICIPALITY_GML = RAW / "CCAR_BC250_2025_lml_municipio_a.gml"
CRS = "EPSG:4674"  # SIRGAS 2000
CRS_IRI = "http://www.opengis.net/def/crs/EPSG/0/4674"
COORD_DECIMALS = 8  # IBGE publishes up to 8 decimals (about 1 mm); writing 8 keeps every vertex as published

# Our identifiers, resolved by the w3id.org redirects of w3id/fair-bc250-mg/.htaccess.
BASE = Namespace("https://w3id.org/fair-bc250-mg/")
WB = Namespace(BASE + "waterbody/")       # one IRI per water body FID
DS = Namespace(BASE + "drainage/")        # one IRI per drainage line FID
WF = Namespace(BASE + "feature/")         # water features (whole river or lake)
GEOM = Namespace(BASE + "geometry/")      # water body geometries
DSGEOM = Namespace(BASE + "drainage-geometry/")
WFGEOM = Namespace(BASE + "feature-geometry/")
MUN = Namespace(BASE + "municipality/")   # municipalities, one IRI per IBGE code (geocodigo)
MUNGEOM = Namespace(BASE + "municipality-geometry/")
STATE = Namespace(BASE + "state/")        # the state, by its IBGE code (31 = Minas Gerais)
STATEGEOM = Namespace(BASE + "state-geometry/")
STREAM = Namespace(BASE + "stream/")      # drainage lines of the streams (15), one IRI per FID
STREAMGEOM = Namespace(BASE + "stream-geometry/")
STREAMF = Namespace(BASE + "stream-feature/")   # whole streams
STREAMFGEOM = Namespace(BASE + "stream-feature-geometry/")
WBO = Namespace(BASE + "ontology#")

# ET-EDGV 3.0 layer (ontology/edgv-hidrografia.ttl) and its code lists
EDGV = Namespace(BASE + "edgv/3.0/")
TMD = Namespace(EDGV + "Tipo_Massa_Dagua/")
REG = Namespace(EDGV + "Regime/")
JUR = Namespace(EDGV + "Jurisdicao/")
TTD = Namespace(EDGV + "Tipo_Trecho_Drenagem/")
SCN = Namespace(BASE + "scn/")             # Sistema Cartográfico Nacional: standard scales
SCALE = Namespace(SCN + "Escala_Padrao/")
BC250_SCALE = SCALE["1-250000"]            # BC250 is the 1:250.000 series

# External vocabularies
GEO = Namespace("http://www.opengis.net/ont/geosparql#")
SF = Namespace("http://www.opengis.net/ont/sf#")
ENVO = Namespace("http://purl.obolibrary.org/obo/ENVO_")
WD = Namespace("http://www.wikidata.org/entity/")
GN = Namespace("https://www.geonames.org/ontology#")
SCHEMA = Namespace("https://schema.org/")

MINAS_GERAIS = WD.Q39109

PREFIXES = {
    "wb": WB, "ds": DS, "wf": WF, "geom": GEOM, "dsgeom": DSGEOM, "wfgeom": WFGEOM,
    "mun": MUN, "mungeom": MUNGEOM, "state": STATE, "stategeom": STATEGEOM,
    "st": STREAM, "stgeom": STREAMGEOM, "stf": STREAMF, "stfgeom": STREAMFGEOM,
    "wbo": WBO, "edgv": EDGV, "tmd": TMD, "reg": REG, "jur": JUR, "ttd": TTD, "scn": SCN, "escala": SCALE,
    "geo": GEO, "sf": SF, "envo": ENVO,
    "wd": WD, "gn": GN, "schema": SCHEMA, "dcat": DCAT, "dct": DCTERMS, "owl": OWL,
    "prov": PROV, "rdf": RDF, "rdfs": RDFS, "skos": SKOS, "xsd": XSD,
}
