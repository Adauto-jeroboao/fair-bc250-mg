# FAIR BC250 – Water bodies of Minas Gerais (Group 22)

FAIRification of the IBGE BC250 (2025) layer `CCAR:BC250_2025_hid_massa_dagua_a`
(water bodies), clipped to the state of Minas Gerais, published in a FAIR Data Point.

Group 22: Prajit Vijayyan (s3470458), Felipe Torres Schowantz (s3992004)

## Layout

| Folder | Contents |
|---|---|
| `data/raw/` | Untouched downloads from the IBGE WFS (GML 3.2 + XSD). Never edited. |
| `data/interim/` | Clipped and cleaned tables (CSV with WKT geometry). |
| `data/processed/` | Final RDF (Turtle) of the water bodies. |
| `scripts/` | Pipeline, run in numeric order. |
| `ontology/` | Semantic model and the project's SKOS vocabularies (`.ttl`, Protégé files). |
| `shapes/` | SHACL shapes for the data and for the FDP metadata. |
| `metadata/` | DCAT metadata for the FDP: catalog, dataset, distributions. |
| `fdp/` | Local FAIR Data Point (Docker Compose). |
| `docs/` | Report drafts, FAIRification plan, figures. |

## Pipeline

```
python scripts/01_fetch_ibge_wfs.py     # WFS -> data/raw/
python scripts/02_clip_clean.py         # clip to MG, clean -> data/interim/
python scripts/03_link_wikidata.py      # match named water bodies -> data/interim/
python scripts/04_to_rdf.py             # CSV -> data/processed/*.ttl
python scripts/05_validate_shacl.py     # pySHACL against shapes/
python scripts/06_publish_fdp.py        # push metadata to the FDP
```

## Setup

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

FAIR Data Point: see `fdp/README.md`.

## Licence

Source data: IBGE, BC250 2025, open government data (Decree 8.777/2016), reused with attribution.
This FAIRified version: CC BY 4.0, attributing IBGE.
