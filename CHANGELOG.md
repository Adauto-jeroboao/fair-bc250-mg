# Changelog

Releases of this repository (data, ontologies, pipeline and metadata). The ontology versions are
also recorded in `owl:versionInfo` of `ontology/wbmg.ttl`. Releases are archived on Zenodo under
the concept DOI [10.5281/zenodo.25374962](https://doi.org/10.5281/zenodo.25374962).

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
- **Demo script** `scripts/14_demo_queries.py`: lakes by both routes, every lake, one whole river by
  name and one lake's external links, with CSV files for QGIS in `data/demo/` (not in git).
- **requirements.txt** adds owlready2 (used by `08_check_reasoner.py`) and records the tested versions.
- Catalogue records (`metadata/catalog.ttl`) regenerated for 0.5.6; access URLs point at tag `v0.5.6`.
- **Licence and credit.** LICENSE is now the official CC BY 4.0 legal code (GitHub reported
  NOASSERTION); the copyright line, the IBGE source and the ET-EDGV note moved to the new NOTICE file.
  IBGE's credit text, in the wording of the BC250 terms of use ("Fonte: IBGE/DGC. Base Cartográfica
  Contínua do Brasil, escala 1:250.000 – BC250: versão 2025. Rio de Janeiro, 2025."), is in NOTICE,
  README ("Source and credit"), .zenodo.json, CITATION.cff and the DCAT records; whether IBGE's terms
  allow redistribution under CC BY 4.0 is still to be confirmed with IBGE.
- **Catalogue** (`scripts/12_catalog.py`, 282 -> 418 triples): SHA-256 `spdx:checksum` on every file
  distribution; a dataset-level PROV activity (sources used, author, pipeline at tag v0.5.6, start and
  end times); `dct:accessRights` PUBLIC; Portuguese titles, labels and keywords; `dct:spatial` with the
  Minas Gerais bounding box (CRS84 WKT) from the IBGE state boundary. FDP records republished.
- **.zenodo.json**: Portuguese summary and keywords, location (Minas Gerais, bounding box), notes with
  the IBGE credit. **CITATION.cff**: more keywords and a full reference for IBGE BC250 2025.
- **w3id rules**: a version IRI (`/ontology/0.5.4`, `/edgv/0.2.1`) now resolves to the files of the
  release tag that holds that version, not to the current files on `main` (147 local checks pass).
- **FAIR self-assessment** `docs/fair-assessment.md`, with F-UJI, FAIR-Checker and FOOPS! results.

## 0.5.5 (2026-12-18)

- `data/original/`: the IBGE water body layer as the WFS returned it (GML) and the drainage lines
  that cross the Minas Gerais water bodies (GeoJSON, features unchanged), with their XSDs
  (`scripts/13_original_data.py`); catalogued as distributions of the original data.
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

- First archived release. DCAT catalogue records (`scripts/12_catalog.py`, `metadata/catalog.ttl`),
  licence (CC BY 4.0, crediting IBGE), `CITATION.cff` and `.zenodo.json`.
- Earlier ontology changes (0.5.0 to 0.5.3: feature type from Wikidata and GeoNames, geometry axioms
  in the ET-EDGV layer, external links for the remaining terms) are listed in `owl:versionInfo`.
