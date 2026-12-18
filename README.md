# FAIR BC250 – Water bodies of Minas Gerais

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25374962.svg)](https://doi.org/10.5281/zenodo.25374962)

Archived on Zenodo: [10.5281/zenodo.25374962](https://doi.org/10.5281/zenodo.25374962) (all versions, resolves to the latest; v0.5.3 is [10.5281/zenodo.25374963](https://doi.org/10.5281/zenodo.25374963)).
Catalogue records (DCAT): [`metadata/catalog.ttl`](metadata/catalog.ttl).

FAIRification of the IBGE BC250 (2025) layer `CCAR:BC250_2025_hid_massa_dagua_a`
(water bodies), clipped to the state of Minas Gerais, with the drainage lines
(`CCAR:BC250_2025_hid_trecho_drenagem_l`) that cross them, with DCAT catalogue records
ready for a FAIR Data Point (`scripts/06_publish_fdp.py` loads them; tested on the local FDP in `fdp/`).

Author: Felipe Torres Schowantz (s3992004), with the project coordinator.
An extension of the FAIR Data course project (University of Twente).

## Layout

| Folder | Contents |
|---|---|
| `data/raw/` | Untouched downloads from the IBGE WFS (GML 3.2 + XSD). Never edited. Not in git (too large). |
| `data/original/` | The original IBGE data published with the repository: the water body layer as returned by the WFS, the drainage lines that cross the MG water bodies (features unchanged), and their XSD. |
| `data/interim/` | Clipped and cleaned tables (CSV with WKT geometry). |
| `data/processed/` | Final RDF (Turtle): water bodies, drainage lines, water features. |
| `scripts/` | Pipeline, run in numeric order. |
| `ontology/` | `edgv-hidrografia.ttl` (ET-EDGV 3.0 in OWL/SKOS), `wbmg.ttl` (application ontology), Protégé files. |
| `shapes/` | SHACL shapes (`hydrography.shacl.ttl`) and test records (`tests/`). |
| `queries/` | SPARQL queries for the motivating question "where do I find a lake or a river?". |
| `metadata/` | `catalog.ttl`: DCAT 3 catalogue records (catalogue, datasets, distributions with the original and the FAIRified data, IBGE source). `schemas/`: our FDP metadata schemas for Dataset and Distribution (SHACL). `fdp-records/`: the records as the FAIR Data Point serves them (Turtle). |
| `w3id/` | Redirect rules for `https://w3id.org/fair-bc250-mg/` (copy of the folder submitted to perma-id/w3id.org). |
| `fdp/` | Local FAIR Data Point (Docker Compose). |
| `docs/` | Diagram, term mapping, ontology decision report (pt), query results, validation reports. |

## Pipeline

```
python scripts/01_fetch_ibge_wfs.py     # WFS -> data/raw/ (water bodies, MG boundary, drainage lines)
python scripts/02_clip_clean.py         # clip to MG, clean, select crossing drainage -> data/interim/
python scripts/03_link_wikidata.py      # named features -> Wikidata item + Wikidata/GeoNames type, docs/wikidata-links.md (cached, ~2.5 h first run)
python scripts/04_to_rdf.py             # CSV -> data/processed/*.ttl
python scripts/05_validate_shacl.py     # pySHACL against shapes/ (+ negative and warning tests)
python scripts/06_publish_fdp.py        # our schemas + catalog.ttl -> FAIR Data Point; records -> metadata/fdp-records/
python scripts/07_protege_files.py      # .owl files + example individuals for Protégé
python scripts/08_check_reasoner.py     # HermiT: consistency and classification (needs Java)
python scripts/09_run_queries.py        # queries/*.rq -> docs/sparql-queries.md
python scripts/10_term_mapping.py       # ontologies -> docs/term-mapping.md
python scripts/11_report_figures.py     # ontology figures for the report (Graphviz)
python scripts/12_catalog.py            # DCAT catalogue records -> metadata/catalog.ttl
python scripts/13_original_data.py      # original IBGE files -> data/original/
python scripts/14_demo_queries.py       # demo: lakes and a whole river by SPARQL -> data/demo/*.csv (open in QGIS)
```

## Setup

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

FAIR Data Point: see `fdp/README.md`.

HermiT runs on the Java bundled with Protégé; set `JAVA_EXE` to use another one.

## Documents

| File | Contents |
|---|---|
| `docs/semantic-model.png` | Diagram of both ontology layers |
| `docs/term-mapping.md` | ET-EDGV term → our IRI → external vocabularies (generated) |
| `docs/decisoes-ontologias.md` | Which ontologies were chosen and why (Portuguese) |
| `docs/sparql-queries.md` | Queries and results (generated) |
| `docs/wikidata-links.md` | Every Wikidata/GeoNames link with clickable sources, to check by hand (generated) |
| `docs/shacl/findings.csv` | Data-quality findings from the SHACL warnings |
| `docs/reasoner-check.txt` | HermiT output |

## Licence

Source data: IBGE, BC250 2025, open government data (Decree 8.777/2016), reused with attribution.
This FAIRified version: CC BY 4.0, attributing IBGE.
