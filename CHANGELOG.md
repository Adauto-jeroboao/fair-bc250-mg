# Changelog

Releases of this repository (data, ontologies, pipeline and metadata). The ontology versions are
also recorded in `owl:versionInfo` of `ontology/wbmg.ttl`. Releases are archived on Zenodo under
the concept DOI [10.5281/zenodo.25374962](https://doi.org/10.5281/zenodo.25374962).

## Unreleased

- **Interrupted rivers.** `scripts/16_interrupted_rivers.py` (new) lists the 26 pairs of river features of one name that
  lie within 5 km of each other, with the lines between them: `docs/interrupted-rivers.csv`. The data do not change.
- **Faster validation.** `05_validate_shacl.py` checks the main file in parts at the same time, with the same results.
- The button that shows a row on the map is larger on the query page.
- README: the scripts are listed in the order in which they run.

## 0.7.0 (2027-01-01)

Application ontology `wbmg` 0.7.0 (notes and mappings), ET-EDGV layer `edgv` 0.4.0.

- **Streams.** `scripts/15_streams.py` (new) converts the other named watercourses of Minas Gerais (córregos, ribeirões,
  riachos, ...): 14,911 streams made of 38,947 lines, in `data/processed/streams_mg.ttl` (lines) and
  `stream_features_mg.ttl` (whole streams), with their relation to the state and to the municipalities. The 41
  municipalities that had no water in the data now have it. `waterbodies_mg.ttl` is unchanged.
- **State boundary.** The IBGE boundary of Minas Gerais is published in `municipalities_mg.ttl` as `state/31`
  (`edgv:Unidade_Federacao`, with `edgv:sigla`), so the relation of each resource to the state can be computed again.
- **New identifiers:** `stream/`, `stream-geometry/`, `stream-feature/`, `stream-feature-geometry/`, `state/` and
  `state-geometry/`.
- **Query 12** lists the municipalities where only streams flow. The query page loads the streams on request
  (button "Add the streams", or `?streams=1`).
- **Checks.** The streams pass the same SHACL shapes as the rivers, checked in parts at the same time
  (`05_validate_shacl.py --streams`); `13_check_geometry.py` also compares the streams and the state boundary with IBGE.

## 0.6.0 (2026-12-31)

Application ontology `wbmg` 0.6.0 (notes and mappings), ET-EDGV layer `edgv` 0.3.0.

- **Municipalities.** `scripts/14_municipalities.py` (new) writes `data/processed/municipalities_mg.ttl`: the 853
  municipalities of Minas Gerais from the IBGE layer `CCAR:BC250_2025_lml_municipio_a` (code, name, boundary), each with
  its Wikidata item (matched by the IBGE code), and the relation of every water body, drainage line and water feature to
  them (`geo:sfWithin` or `geo:sfIntersects`). `waterbodies_mg.ttl` is unchanged.
- **Query templates.** Five new queries (07 to 11) cross the water with the municipalities. They and query 03 are templates
  with one line to change. The documentation shows each question, query and result together, and the full results are
  in `queries/results/`.
- **ET-EDGV.** `edgv:Municipio`, `edgv:Area_Politico_Administrativa` and `edgv:geocodigo` (category 1.4) encoded from the
  specification.
- **Checks.** Own SHACL shapes for the municipalities, with records that must fail; `13_check_geometry.py` also compares
  the municipal boundaries with IBGE, digit by digit.
- **Fuseki.** The command in the README has a new option. Fuseki 6.4.0 replaces `geo:sfWithin` and `geo:sfIntersects` with
  its own spatial functions, so without the option a query that uses them finds nothing.
- The query page has the new queries and draws the municipal boundaries.

## 0.5.9 (2026-12-29)

Application ontology `wbmg` 0.5.9 (notes only), ET-EDGV layer `edgv` 0.2.1.

- **Coordinates exactly as IBGE publishes them.** The converter rounded to 7 decimals (up to 5 mm per coordinate); it now
  writes the 8 decimals of the IBGE WFS. `scripts/13_check_geometry.py` (new) compares the published text with the IBGE
  files digit by digit: 919,627 vertices of 26,611 geometries, no difference.
- **Water features keep every vertex.** Their geometry was simplified with a tolerance of 0.0005 degrees (about 50 m);
  it is now the collection of the unchanged geometries of their parts.
- **Location computed from the exact coordinates:** drainage lines 23,402 within / 1,296 intersecting / 306 outside (285 cross
  a border water body, 21 run along the border); water features 3,368 / 179 / 92. 284 lines along the state border
  and 55 features changed; the water bodies did not (1,589 within, 18 intersecting). A feature is within only when
  every part is, so the relation can be checked from the published triples.
- **SHACL.** The coordinate pattern accepts a value without decimals (IBGE has latitude -22 in the Rio Ingaí).
- The data file grew from 54 to 74 MB (17 MB compressed). Number of triples unchanged (530,903).
- **Repository contents.** The repository now holds only the data, the ontologies, the pipeline and the technical
  documentation. The scripts after `09` are renumbered: `10_original_data.py`, `11_catalog.py`, `12_static_fdp.py`,
  `13_check_geometry.py`. The older entries below use the new numbers.
- The query page draws the shapes in blue.

## 0.5.8 (2026-12-28)

Documents and metadata only: the data and both ontologies are the same as in 0.5.7 (`wbmg` 0.5.7, `edgv` 0.2.1).

- **Public FAIR Data Point without a server:** `scripts/12_static_fdp.py` writes the DCAT records as linked Turtle
  files to `docs/fdp/`, which GitHub Pages serves at <https://adauto-jeroboao.github.io/fair-bc250-mg/fdp/>. The
  script checks the links and validates the records against `metadata/schemas/`.
- **Apache Jena Fuseki:** the README explains how to query the data on a local SPARQL server. With Fuseki 6.4.0 the
  six queries of `queries/` give the same results as rdflib.

## 0.5.7 (2026-12-28)

Application ontology `wbmg` 0.5.7 (notes only), ET-EDGV layer `edgv` 0.2.1.

- **Rivers are complete within Minas Gerais.** Up to 0.5.6 only the drainage lines that cross a water body
  polygon were in the data, although the documents spoke of whole rivers: the Rio das Velhas had 193 of its
  817 km (24%), and half of the 134 named rivers had 12% or less. `scripts/02_clip_clean.py` now also keeps
  the rest of every watercourse that crosses a polygon, and every river whose name starts with "Rio".
  25,004 drainage lines (was 6,837), 3,639 water features (was 3,173): 2,404 rivers, 774 lake features, 405
  reservoir features, 67 unclassified. The water bodies, and so the lakes and reservoirs, did not change.
- **Rivers cut by a wrong name are joined.** Where IBGE gives a stretch of up to 500 m in the middle of a
  river another name, the two sides now form one feature; the 34 stretches are listed in
  `docs/name-gaps.csv`. The stretch keeps its IBGE name and is not added to the river.
- **Rivers cut by a drawing error are joined.** Lines of one name within 1e-5 degrees (about 1 m) count as
  connected: two lines of the Rio Grande miss each other by 24 cm. Longer gaps are left open, so some rivers
  are still more than one feature (28 pairs of same-name "Rio" courses less than 5 km apart).
- **Rivers on the state border** (Rio Grande, Rio Paranaíba...) are selected with a tolerance of 1e-6 degrees
  (about 0.1 m), because some of their lines miss the boundary polygon by about 1e-9 degrees.
- **Retired feature IRIs.** 47 water features merged into a larger one. Their IRIs stay in the data with
  `owl:deprecated true` and `dct:isReplacedBy` the new feature (`data/retired_features.csv`). All other
  feature IRIs are unchanged, and no feature was split.
- **Location:** drainage lines 23,326 within / 1,366 intersecting / 312 outside (275 cross a border water body, 37
  run along the border); water features 3,369 / 184 / 86.
- **SHACL.** A drainage line must cross a water body or have a name; new rule and test record for retired IRIs.
  The data has 0 violations (11 warnings, 543 infos, 398 of them the lines and features outside the state); the 15 broken
  test records give 38 violations.
- **Wikidata links searched again** for all 2,453 named features: 206 linked (was 107); Wikidata and GeoNames
  agree on 195 (177 rivers, 14 lakes, 4 reservoirs).
- **The w3id.org IRIs resolve**: perma-id/w3id.org accepted the redirect rules (pull request 7593).
- `scripts/03_link_wikidata.py` runs again (broken in 0.5.6 by a changed function) and records when each
  Wikidata item was read.
- The data file grew from 21 to 54 MB; the query page loads it in 3 to 7 s (was 1.6 s).

## 0.5.6 (2026-12-19)

Application ontology `wbmg` 0.5.6, ET-EDGV layer `edgv` 0.2.1.

- **Location in Minas Gerais computed per resource.** Up to 0.5.5, `scripts/04_to_rdf.py` wrote
  `geo:sfWithin wd:Q39109` on every polygon, line and feature without a spatial test, which was false
  for features that cross the state border. It now tests each geometry against the IBGE state boundary:
  `geo:sfWithin` when it lies entirely in the state, `geo:sfIntersects` when it intersects (crosses or
  touches) the border without lying entirely in the state, no triple when it lies outside.
  `sfIntersects` is stated only when the resource is not within (GeoSPARQL's sfWithin implies
  sfIntersects, but the implication is not materialised), so "touches Minas Gerais" is
  `geo:sfWithin|geo:sfIntersects`. A water feature takes the relation from its parts: within when
  every part is covered by the state and at least one is within it.
  Result: water bodies 1,589 within / 18 intersecting; drainage lines 6,197 / 365 / 275 outside;
  water features 2,990 / 103 / 80 outside. Of the 365 intersecting lines, 313 cross the border, 51
  touch it from outside and 1 lies along it; all 18 water bodies cross it; of the 103 features, 77
  cross it and 26 touch it from outside. The data graph has 196,652 triples (was 197,007).
  Reasons and alternatives: `docs/decisoes-ontologias.md`, section 11.6. The test runs on the
  published geometry (7 decimals), so it can be repeated from the data; for 97 drainage lines that run
  along the state border (within about 0.1 m of it) the IBGE geometry at full precision would give a
  different answer.
- **Source check** `docs/source-check.md`: 50 records compared with the live IBGE WFS (attributes,
  labels, identifiers, geometry, location) and 10 Wikidata links compared with Wikidata.
- **SHACL.** A water body must be `sfWithin` or `sfIntersects` Minas Gerais (violation); a drainage
  line or feature with no relation is reported as `sh:Info`; a new rule checks that a feature's
  relation follows from its parts; a water body or drainage line that states both `sfWithin` and
  `sfIntersects` Minas Gerais is a violation (`wbs:WithinOrIntersects`). New test records in
  `shapes/tests/` (three invalid, one warning).
  The data still has 0 violations (11 warnings, 500 infos, 355 of them the lines and features outside
  the state); the 18 invalid test records, 14 of them broken on purpose, give 37 violations (0.5.5: 35). `docs/shacl/findings.csv` now lists the infos too.
- **FAIR Data Point root record.** `scripts/06_publish_fdp.py` replaces the FDP's default root record
  ("My FAIR Data Point") with this FDP's title, description, publisher and licence, and saves it as
  `metadata/fdp-records/fdp.ttl`.
- **Query page** `docs/query/`: SPARQL in the browser (Oxigraph 0.5.14, WebAssembly) with example
  queries, a results table, a Leaflet map and CSV download; for GitHub Pages (`main`, `/docs`).
- **requirements.txt** adds owlready2 (used by `08_check_reasoner.py`) and records the tested versions.
- Catalogue records (`metadata/catalog.ttl`) regenerated for 0.5.6; access URLs point at tag `v0.5.6`.
- **Licence and credit.** LICENSE is now the official CC BY 4.0 legal code (GitHub reported
  NOASSERTION); the copyright line, the IBGE source and the ET-EDGV note moved to the new NOTICE file.
  IBGE's credit text, in the wording of the BC250 terms of use ("Fonte: IBGE/DGC. Base Cartográfica
  Contínua do Brasil, escala 1:250.000 – BC250: versão 2025. Rio de Janeiro, 2025."), is in NOTICE,
  README ("Source and credit"), .zenodo.json, CITATION.cff and the DCAT records.
- **Catalogue** (`scripts/11_catalog.py`, 282 -> 418 triples): SHA-256 `spdx:checksum` on every file
  distribution; a dataset-level PROV activity (sources used, author, pipeline at tag v0.5.6, start and
  end times); `dct:accessRights` PUBLIC; Portuguese titles, labels and keywords; `dct:spatial` with the
  Minas Gerais bounding box (CRS84 WKT) from the IBGE state boundary. FDP records republished.
- **.zenodo.json**: Portuguese summary and keywords, location (Minas Gerais, bounding box), notes with
  the IBGE credit. **CITATION.cff**: more keywords and a full reference for IBGE BC250 2025.
- **w3id rules**: a version IRI (`/ontology/0.5.4`, `/edgv/0.2.1`) now resolves to the files of the
  release tag that holds that version, not to the current files on `main` (147 local checks pass).

## 0.5.5 (2026-12-18)

- `data/original/`: the IBGE water body layer as the WFS returned it (GML) and the drainage lines
  that cross the Minas Gerais water bodies (GeoJSON, features unchanged), with their XSDs
  (`scripts/10_original_data.py`); catalogued as distributions of the original data.
- `metadata/schemas/`: our FDP metadata schemas for Dataset and Distribution (SHACL);
  `scripts/06_publish_fdp.py` loads them, publishes the records and saves them in
  `metadata/fdp-records/`. `fdp/`: FAIR Data Point 1.18 with MongoDB 7.0.
- The download URL of each file distribution is its own w3id identifier; the redirect rules are in
  `w3id/fair-bc250-mg/` (tested on a local Apache).

## 0.5.4 (2026-12-18)

- `wbmg` 0.5.4: `wbo:WaterBody` no longer carries the dataset rules (Minas Gerais, IBGE id, source
  record), which stay in the SHACL shapes; Pluvial is `skos:relatedMatch` to INSPIRE ephemeral and
  Wikidata Q16465938; translation and annotation fixes. `edgv` 0.2.1: header, salinity note, scale
  scheme typing, description.
- Catalogue: DOI, rights statements, access rights, EU language and file-type IRIs, CRS84 bounding
  box, the IBGE WFS as a data service. `scripts/06_publish_fdp.py` first version (FDP 1.16).

## 0.5.3 (2026-12-18)

- First archived release. DCAT catalogue records (`scripts/11_catalog.py`, `metadata/catalog.ttl`),
  licence (CC BY 4.0, crediting IBGE), `CITATION.cff` and `.zenodo.json`.
- Earlier ontology changes (0.5.0 to 0.5.3: feature type from Wikidata and GeoNames, geometry axioms
  in the ET-EDGV layer, external links for the remaining terms) are listed in `owl:versionInfo`.
