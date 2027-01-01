# FAIR BC250 – Water bodies of Minas Gerais

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25374962.svg)](https://doi.org/10.5281/zenodo.25374962)

Archived on Zenodo: [10.5281/zenodo.25374962](https://doi.org/10.5281/zenodo.25374962) (all versions, resolves to the latest; v0.5.9 is [10.5281/zenodo.25746703](https://doi.org/10.5281/zenodo.25746703), v0.5.8 is [10.5281/zenodo.25727434](https://doi.org/10.5281/zenodo.25727434), v0.5.7 is [10.5281/zenodo.25722634](https://doi.org/10.5281/zenodo.25722634), v0.5.6 is [10.5281/zenodo.25403055](https://doi.org/10.5281/zenodo.25403055), v0.5.5 is [10.5281/zenodo.25380824](https://doi.org/10.5281/zenodo.25380824), v0.5.3 is [10.5281/zenodo.25374963](https://doi.org/10.5281/zenodo.25374963)).
Catalogue records (DCAT): [`metadata/catalog.ttl`](metadata/catalog.ttl). Changes per release: [`CHANGELOG.md`](CHANGELOG.md).

FAIRification of the IBGE BC250 (2025) layer `CCAR:BC250_2025_hid_massa_dagua_a`
(water bodies), selected for the state of Minas Gerais (polygons kept whole, not cut at the border), with the drainage lines
(`CCAR:BC250_2025_hid_trecho_drenagem_l`) of its rivers and their relation to the 853 municipalities
(`CCAR:BC250_2025_lml_municipio_a`), with DCAT catalogue records
published as a FAIR Data Point without a server: <https://adauto-jeroboao.github.io/fair-bc250-mg/fdp/>
(`scripts/12_static_fdp.py`). `scripts/06_publish_fdp.py` loads the same records into the FDP software (local, `fdp/`).

Author: Felipe Torres Schowantz, with the project coordinator.
An extension of the FAIR Data course project (University of Twente).

## Query the data

The motivating question is "where do I find a lake or a river in Minas Gerais?". Three ways to ask it,
none of which needs the WFS layer name or the ET-EDGV attribute codes:

1. **In the browser, nothing to install:** the query page in [`docs/query/`](docs/query/README.md) loads the
   data and both ontologies into a SPARQL engine in the page, with ready-made queries, a results table,
   a map and CSV download: <https://adauto-jeroboao.github.io/fair-bc250-mg/query/>. Locally: run `python -m http.server 8765` from the repository root and
   open <http://localhost:8765/docs/query/?data=local>.
2. **Protégé:** open `ontology/wbmg-examples.owl` (the imports resolve to the local files through
   `ontology/catalog-v001.xml`), start the HermiT reasoner, and in the DL Query tab ask `Lake` with
   "Instances" ticked: the reasoner finds the lake polygons from their ET-EDGV type alone.
3. **A SPARQL server on your computer:** [Apache Jena Fuseki](https://jena.apache.org/documentation/fuseki2/) (Java 21
   or later). From its folder, with `P` the path of this repository (in PowerShell):

   ```powershell
   .\fuseki-server.bat --localhost --set arq:enablePropertyFunctions=false --file="$P\data\processed\waterbodies_mg.ttl" --file="$P\data\processed\municipalities_mg.ttl" --file="$P\ontology\wbmg.ttl" --file="$P\ontology\edgv-hidrografia.ttl" /bc250
   ```

   Then open <http://localhost:3030/#/dataset/bc250/query> and paste a query from `queries/`. Tested with Fuseki
   6.4.0: the twelve queries give the same results as rdflib. The `--set` option is needed: without it Fuseki replaces
   `geo:sfWithin` and `geo:sfIntersects` with its own spatial functions and does not find the relations stored in the data. GeoSPARQL functions are not needed, because the
   relations to Minas Gerais and to its municipalities are stored in the data.

The queries in `queries/` and their results are in [`docs/sparql-queries.md`](docs/sparql-queries.md). Six of them are
templates: change one name to ask, for example, which water a municipality has, through which municipalities a river
runs, or which reservoirs several municipalities share ([`queries/README.md`](queries/README.md)).

**Streams.** The other 14,911 named watercourses of the state (córregos, ribeirões, riachos, ...; 38,947 lines) are in
two files of their own, so that who needs only the lakes and rivers does not load them: `data/processed/streams_mg.ttl`
(the lines, `stream/`) and `data/processed/stream_features_mg.ttl` (the whole streams, `stream-feature/`). The model is the
same, so the same queries work when the files are loaded too: on the query page with the button "Add the streams", in
Fuseki with one more `--file` for each. With them every municipality of the state has water in the data.

**Municipalities.** `data/processed/municipalities_mg.ttl` has the 853 municipalities of the state (IBGE code, name,
boundary, Wikidata item) and relates every water body, drainage line and water feature to them: `geo:sfWithin` the one
that holds it entirely, otherwise `geo:sfIntersects` each one that holds a piece of it. Pieces under about 1 m are
ignored, because rivers are often the border and the two drawings differ there by millimetres. The same file has the
boundary of the state (`state/31`), the one used to compute the relation to Minas Gerais.

The persistent IRIs (`https://w3id.org/fair-bc250-mg/...`) resolve through w3id.org, with the redirect rules in
`w3id/fair-bc250-mg/`. The IRI of one water body, line or feature leads to the whole data file (Turtle) or, in a
browser, to this page.

**Which rivers are in the main file.** Every river of the state whose name starts with "Rio", and every other
named watercourse that crosses a water body polygon, complete within Minas Gerais (the Rio das Velhas has
its 817 km). The named streams that cross no polygon are in the two files
above. Not included: unnamed lines outside the polygons, and the rivers beyond the state border. Where IBGE gives a short stretch (up to 500 m) another
name, the river is still one feature; the 34 cases are in [`docs/name-gaps.csv`](docs/name-gaps.csv), and the 15 of the streams in [`docs/name-gaps-streams.csv`](docs/name-gaps-streams.csv). Where the
gap is longer, the river is more than one feature: the Rio Caratinga, for example, is three.
The 26 pairs of this kind, with the lines that lie between them, are in
[`docs/interrupted-rivers.csv`](docs/interrupted-rivers.csv).

## Layout

| Folder | Contents |
|---|---|
| `data/raw/` | Untouched downloads from the IBGE WFS (GML 3.2 + XSD). Never edited. Not in git (too large). |
| `data/original/` | The original IBGE data published with the repository: the water body layer as returned by the WFS, the drainage lines used in the FAIRified data (features unchanged), the municipalities, the state boundary, and their XSD. |
| `data/interim/` | Clipped and cleaned tables (CSV with WKT geometry). Not in git (regenerated by the pipeline). |
| `data/processed/` | Final RDF (Turtle): `waterbodies_mg.ttl` (water bodies, drainage lines, water features), `municipalities_mg.ttl` (municipalities, the state boundary and the relations to them), `streams_mg.ttl` and `stream_features_mg.ttl` (the other named streams). |
| `scripts/` | Pipeline, run in the order shown below. |
| `ontology/` | `edgv-hidrografia.ttl` (ET-EDGV 3.0 in OWL/SKOS), `wbmg.ttl` (application ontology), Protégé files. |
| `shapes/` | SHACL shapes (`hydrography.shacl.ttl`, `municipalities.shacl.ttl`) and test records (`tests/`). |
| `queries/` | SPARQL queries, six of them templates to reuse, and their full results (`results/`). |
| `metadata/` | `catalog.ttl`: DCAT 3 catalogue records (catalogue, datasets, distributions with the original and the FAIRified data, IBGE source). `schemas/`: our FDP metadata schemas for Dataset and Distribution (SHACL). |
| `w3id/` | Redirect rules for `https://w3id.org/fair-bc250-mg/` (copy of the folder in [perma-id/w3id.org](https://github.com/perma-id/w3id.org/pull/7593)). |
| `fdp/` | The FAIR Data Point software, to run locally (Docker Compose). |
| `docs/` | Diagram, term mapping, ontology decision report (pt), query results, validation reports; `query/`: the SPARQL query page; `fdp/`: the FAIR Data Point (both static, on GitHub Pages). |

## Pipeline

Run in this order: 14 and 15 make data that the later scripts read.

```
python scripts/01_fetch_ibge_wfs.py     # WFS -> data/raw/ (water bodies, MG boundary, municipalities, drainage lines)
python scripts/02_clip_clean.py         # clip to MG, clean, select the drainage lines -> data/interim/, docs/name-gaps*.csv
python scripts/03_link_wikidata.py      # named features -> Wikidata item + Wikidata/GeoNames type, docs/wikidata-links.md (cached, ~2.5 h first run)
python scripts/04_to_rdf.py             # CSV -> data/processed/*.ttl (location in MG computed from the IBGE state boundary)
python scripts/14_municipalities.py     # municipalities and the relation of the water to them -> data/processed/municipalities_mg.ttl
python scripts/15_streams.py            # the other named streams -> data/processed/streams_mg.ttl, stream_features_mg.ttl
python scripts/05_validate_shacl.py     # pySHACL against shapes/ (+ negative and warning tests)
python scripts/06_publish_fdp.py        # our schemas, root record + catalog.ttl -> FAIR Data Point; records -> metadata/fdp-records/ (not in git)
python scripts/07_protege_files.py      # .owl files + example individuals for Protégé
python scripts/08_check_reasoner.py     # HermiT: consistency and classification (needs Java); output kept in docs/reasoner-check.txt
python scripts/09_run_queries.py        # queries/*.rq -> docs/sparql-queries.md
python scripts/10_original_data.py      # original IBGE files -> data/original/
python scripts/11_catalog.py            # DCAT catalogue records -> metadata/catalog.ttl
python scripts/12_static_fdp.py         # metadata/catalog.ttl -> static FAIR Data Point, docs/fdp/
python scripts/13_check_geometry.py     # every published vertex = the one IBGE publishes (8 decimals)
python scripts/16_interrupted_rivers.py # rivers whose name IBGE interrupts -> docs/interrupted-rivers.csv (a list to review; changes no data)
```

## Setup

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

FAIR Data Point software (optional): see `fdp/README.md`.

HermiT runs on the Java bundled with Protégé; set `JAVA_EXE` to use another one.

## Documents

| File | Contents |
|---|---|
| `docs/semantic-model.png` | Diagram of both ontology layers |
| `docs/term-mapping.md` | ET-EDGV term → our IRI → external vocabularies |
| `docs/decisoes-ontologias.md` | Which ontologies were chosen and why (Portuguese) |
| `docs/sparql-queries.md` | Queries, how to reuse them, and their results (generated) |
| `docs/query/` | SPARQL query page with a map, runs in the browser (see [its README](docs/query/README.md)) |
| `docs/wikidata-links.md` | Every Wikidata/GeoNames link with clickable sources, to check by hand (generated) |
| `docs/shacl/findings.csv` | Findings from the SHACL warnings and infos (data quality; drainage lines and features outside Minas Gerais) |
| `docs/reasoner-check.txt` | HermiT output |
| `NOTICE` | Copyright, IBGE source and the credit text IBGE asks for, ET-EDGV 3.0 note (licence text: `LICENSE`, CC BY 4.0) |
| `CHANGELOG.md` | Changes per release |
| `docs/source-check.md` | 50 records compared with the live IBGE WFS, and 10 Wikidata links with Wikidata |

## Source and credit

Source data: IBGE, Base Cartográfica Contínua do Brasil 1:250.000 (BC250), 2025 edition, layers
`CCAR:BC250_2025_hid_massa_dagua_a`, `CCAR:BC250_2025_hid_trecho_drenagem_l`, `CCAR:BC250_2025_lml_municipio_a` and
`CCAR:BC250_2025_lml_unidade_federacao_a` of the
[IBGE WFS](https://geoservicos.ibge.gov.br/geoserver/wfs), open government data (Decree 8.777/2016),
reused with attribution. Any reuse of the data must credit IBGE with IBGE's credit text:

> Fonte: IBGE/DGC. Base Cartográfica Contínua do Brasil, escala 1:250.000 – BC250: versão 2025. Rio de Janeiro, 2025.

(the wording of the [BC250 terms of use](https://geoftp.ibge.gov.br/cartas_e_mapas/bases_cartograficas_continuas/bc250/versao2019/informacoes_tecnicas/BC250_termo_uso_2019.pdf),
with the 2025 edition). Details, and the ET-EDGV 3.0 note, in [`NOTICE`](NOTICE).

## Licence

This FAIRified version (data, ontologies, code and documents): [CC BY 4.0](LICENSE)
(Creative Commons Attribution 4.0 International), attributing IBGE as above. See [`NOTICE`](NOTICE).
