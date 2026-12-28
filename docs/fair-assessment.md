# FAIR self-assessment

> **Section 1 gives the state of 2026-12-28 (release 0.5.8).** Sections 2 to 6 are the record of the first
> assessment, made on 2026-12-18 with release 0.5.5; the gaps they list were partly closed since then. What
> changed is noted at the end of section 5.

**Date of the first assessment:** 2026-12-18; summary updated on 2026-12-28
**Scope:** the dataset (water bodies, drainage lines and water features of Minas Gerais, `data/processed/waterbodies_mg.ttl`, with the original IBGE files in `data/original/`) and the two ontologies (`ontology/wbmg.ttl`, application ontology 0.5.6; `ontology/edgv-hidrografia.ttl`, ET-EDGV 3.0 hydrography 0.2.1).
**State assessed:** the published Zenodo release v0.5.5 (DOI [10.5281/zenodo.25380824](https://doi.org/10.5281/zenodo.25380824), concept DOI [10.5281/zenodo.25374962](https://doi.org/10.5281/zenodo.25374962)) and the working tree of release v0.5.6, which was still being prepared and was not yet committed. Line numbers (`file:line`) refer to that working tree on the date above. Other files were being edited at the same time, so a line number may have moved by a few lines.

Every URL below was requested on 2026-12-18 with the User-Agent `fair-bc250-mg/0.1`. The HTTP status shown is the one received. Anything not checked is marked **not verified**.

Status values: **met**, **partly** (met for one part of the resource or only after a pending step), **not yet**.

---

## 1. Summary

| Principle | Dataset | Ontologies | Main evidence | Main gap |
|---|---|---|---|---|
| F1 Globally unique, persistent identifier | met | met | Concept and version DOIs resolve. Every record and term has a `https://w3id.org/fair-bc250-mg/...` IRI, and these resolve since [pull request 7593](https://github.com/perma-id/w3id.org/pull/7593) was merged | The ontologies have no DOI of their own, only that of the whole package |
| F2 Rich metadata | met | partly | DataCite: title, creator, 23 subjects, licence, 5 related identifiers, place, descriptions in English and Portuguese. DCAT: titles and keywords in two languages, bounding box, themes | No ORCID. Ontology headers lack `dct:title`, publisher, issued date, citation and DOI (FOOPS!) |
| F3 Metadata names the data identifier | met | partly | Zenodo and schema.org list the zip file with its MD5. DCAT: `dcat:downloadURL` and SHA-256 for every file, and the DOI (`adms:identifier`) | Ontology headers do not carry the DOI |
| F4 Registered in a searchable resource | met (DataCite, Zenodo); partly (DCAT) | not yet | DataCite search: the five DOIs of the record are ranks 1 to 5 for `BC250`, `ET-EDGV`, `water bodies Minas Gerais` and `hydrography ontology` (2026-12-28). The DCAT records are public as a static FAIR Data Point (<https://adauto-jeroboao.github.io/fair-bc250-mg/fdp/>) | The FAIR Data Point is not registered in an FDP index. The ontologies are in no registry (LOV, BioPortal, EarthPortal) |
| A1 Retrievable by identifier over a standard protocol | met | met | DOI → landing page → zip. The w3id IRIs lead to the files; version IRIs lead to the file at that release tag | The IRI of one record leads to the whole data file (54 MB). GitHub raw serves Turtle as `text/plain` |
| A1.1 Open, free protocol | met | met | HTTPS everywhere | – |
| A1.2 Authentication where needed | met (not needed) | met (not needed) | Open access; HTTPS supports authentication | – |
| A2 Metadata kept when the data are gone | met (Zenodo, DataCite); partly (DCAT) | partly | DataCite metadata is independent of the files. The DCAT records are in every Zenodo release | The repository is not in Software Heritage (origin 404 on 2026-12-28) |
| I1 Formal, shared language | met | met | RDF 1.1 Turtle, OWL 2 (HermiT: consistent), GeoSPARQL WKT, DCAT 3, DataCite, schema.org JSON-LD | Turtle is served as `text/plain` by raw.githubusercontent.com |
| I2 FAIR vocabularies | partly | partly | GeoSPARQL, SKOS, PROV-O, DCAT, Wikidata, GeoNames, IGN topo and HY_Features dereference as RDF. Our encoding of the ET-EDGV resolves through w3id | There is no official machine-readable ET-EDGV, and our encoding is not in a registry |
| I3 Qualified references | met | met | 26,611 records with `prov:wasDerivedFrom` to their IBGE WFS record, 206 links to Wikidata, `geo:sfWithin`/`geo:sfIntersects wd:Q39109`. DataCite relations | FAIR-Checker I3 0/2 on the DOI: the Zenodo JSON-LD has fewer than 3 URL authorities |
| R1 Rich description | met | partly | Scale, version notes, SHACL report (0 violations), every drainage line compared with the IBGE download, decision report | 8 of 36 `wbo:` terms have no label (all deprecated ones). There is no HTML documentation of the ontologies |
| R1.1 Clear licence | partly | partly | CC BY 4.0 in DataCite, Zenodo, DCAT (every distribution), ontology headers, `LICENSE` (recognised by GitHub), `CITATION.cff`. IBGE's credit text in `NOTICE` | **Possible conflict with IBGE terms** (see R1.1 in section 4): not confirmed with IBGE. The data file itself carries no licence triple |
| R1.2 Provenance | met | partly | Every record links to its exact WFS GetFeature URL. Dataset-level `prov:Activity` in the catalogue. Gazetteer typings carry `prov:generatedAtTime` and the Wikidata revision | Zenodo's own metadata has no formal PROV |
| R1.3 Community standards | partly | partly | ET-EDGV 3.0, GeoSPARQL 1.1, DCAT 3 / DCAT-AP / GeoDCAT-AP bbox, FDP metadata schemas (SHACL), OWL 2, SKOS | No ISO 19115 / INDE (Perfil MGB) record. The DCAT-AP conformance was not checked with the official DCAT-AP SHACL (**not verified**) |

**Automated scores:**

| Tool | Target | 2026-12-18 | 2026-12-28 |
|---|---|---|---|
| FOOPS! | `https://w3id.org/fair-bc250-mg/ontology` | 0.08 (did not resolve) | **0.76** |
| FOOPS! | `https://w3id.org/fair-bc250-mg/edgv` | not measured (0.53 for the raw file) | **0.72** |
| FAIR-Checker | version DOI | 17/24 (v0.5.5) | not measured (the service did not answer) |
| FAIR-Checker | `metadata/catalog.ttl` (raw file) | 20/24 | not measured (the service did not answer) |
| F-UJI 4.0.1, metrics v0.8 | version DOI | **23/26** (v0.5.5; F 7/7, A 6/7, I 4/6, R 6/6) | not measured again |

The details in §3 are those of 2026-12-18.

---

## 2. How someone who doesn't know the project finds the data today

This answers the question "how would a random person find this?" with what was actually tested on 2026-12-18.

1. **DataCite search** (used by DataCite Commons, OpenAIRE and other aggregators): `https://api.datacite.org/dois?query=...`. The three DOIs of the record (concept, v0.5.5, v0.5.3) are **ranks 1, 2 and 3** for every query tried:

   | Query | Total hits |
   |---|---|
   | `BC250` | 66 |
   | `"Minas Gerais" AND hydrography` | 9 |
   | `ET-EDGV` | 17 |
   | `water bodies Minas Gerais` | 70 |
   | `hydrography ontology` | 12 |
   | `IBGE hydrography` | 12 |
   | `Minas Gerais linked data` | 223 |

2. **Zenodo search** (`https://zenodo.org/api/records?q=...`, 25 results per page without login):

   | Query | Total hits | Rank of the record |
   |---|---|---|
   | `BC250` | 10 | 3 |
   | `"ET-EDGV"` | 5 | 2 |
   | `EDGV` | 4 | 3 |
   | `hydrography AND ontology AND Brazil` | 2 | 2 |
   | `"linked data" AND "Minas Gerais"` | 2 | 2 |
   | `IBGE AND hydrography` | 7 | 6 |
   | `water bodies Minas Gerais` | 274,981 | not in the top 25 |
   | `"water bodies" AND "Minas Gerais"` | 69 | not in the top 25 |
   | `hydrography ontology` | 32,961 | not in the top 25 |
   | `IBGE hydrography` | 3,914 | not in the top 25 |
   | `lagoa Minas Gerais` | 32,731 | not in the top 25 |
   | `massas d agua Minas Gerais` | 1,034,143 | not in the top 25 |
   | `Brazil water bodies RDF` | 441,729 | not in the top 25 |

   Specialists who type `BC250` or `ET-EDGV` find the record. A general user typing plain words in English or in Portuguese does not, at least not on the first page.
3. **Web search engines and Google Dataset Search:** the Zenodo landing page embeds schema.org `Dataset` JSON-LD (checked: `@type` Dataset, name, description, keywords, licence, `distribution` with `contentUrl`, version). F-UJI scored FsF-F4-01M 2/2 ("can be ingested by major search engines"). Whether Google has actually indexed the record was **not verified**.
4. **The persistent IRIs and the browser query page are not live yet:**
   - `https://w3id.org/fair-bc250-mg/...` returns 404 until PR #7593 is merged.
   - `https://adauto-jeroboao.github.io/fair-bc250-mg/query/` returns 404: GitHub Pages is off, and the GitHub API reports `has_pages: false`.
5. **GitHub search:**
   - The repository description reads "An atempt to make Brazillian hidrography data FAIR" (three typos).
   - It has no topics and no homepage.
   - GitHub detects the licence as `NOASSERTION`.

   All four weaken findability on GitHub.
6. **Brazilian channels** (dados.gov.br, the INDE catalogue, the IBGE catalogue): the dataset is not registered in any of them.

---

## 3. Automated assessment tools

### 3.1 F-UJI (public instance https://www.f-uji.net)

- No account was needed: the public "Assess" form posts to `inc_result.php`. The JSON REST API (`/fuji/api/v1/evaluate`) is not exposed on the public host (404).
- Settings: F-UJI 4.0.1, metric specification v0.8 ([10.5281/zenodo.15045911](https://doi.org/10.5281/zenodo.15045911)), DataCite support on.
- F-UJI itself warns that its results are preliminary.

| Metric | DOI v0.5.5 | Concept DOI, run 1 | Concept DOI, run 2 |
|---|---|---|---|
| Findable | 7/7 (advanced) | 4/7 | 7/7 |
| Accessible | 6/7 (moderate) | 3/7 | 6/7 |
| Interoperable | 4/6 (moderate) | 4/6 | 4/6 |
| Reusable | 6/6 (moderate) | 4/6 | 6/6 |
| **Total** | **23/26 (88 %)** | 15/26 | **23/26** |

In run 1 on the concept DOI, F-UJI logged "The read operation timed out" for the landing page. It then "could not determine landing page", so F3, F4, A1-02 (data), R1-01M-2 and R1.3-02D failed. The rerun minutes later scored the same as the version DOI. Run 1 is a transient network effect, not a property of the record.

Points still lost, and why:

| Test | Result | Cause |
|---|---|---|
| FsF-A1-01M (access level in metadata) | 0/1 | Neither DataCite nor schema.org states the access level. DataCite `rightsList` holds only the CC BY 4.0 entry, with no `info:eu-repo/semantics/openAccess` |
| FsF-I2-01M (registered semantic resources) | 0/2 | The Zenodo metadata uses only schema.org and Dublin Core, which F-UJI excludes as default namespaces |
| FsF-R1.2-01M-2 (formal provenance ontology) | 0 | No PROV or PAV in the repository metadata. The metric still reached 1/1 through the PROV-DC mapping of DataCite `IsDerivedFrom` |
| FsF-R1.3-01M (community metadata standard) | level "initial" | Only multidisciplinary standards (DataCite, schema.org) were detected |

### 3.2 FAIR-Checker (https://fair-checker.france-bioinformatique.fr)

- Public API, no account: `GET /api/check/metrics_all?url=...`, run 2026-12-18 16:30 (server time).
- Each metric scores 0, 1 (weak) or 2 (strong).

| Metric | F1A | F1B | F2A | F2B | A1.1 | A1.2 | I1 | I2 | I3 | R1.1 | R1.2 | R1.3 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DOI v0.5.5 | 2 | 2 | 1 | 1 | 2 | 2 | 1 | 1 | 0 | 2 | 2 | 1 | **17/24** |
| Concept DOI | 2 | 2 | 1 | 1 | 2 | 2 | 1 | 1 | 0 | 2 | 2 | 1 | **17/24** |
| `metadata/catalog.ttl` (raw GitHub URL) | 2 | 1 | 2 | 1 | 2 | 2 | 2 | 1 | 2 | 2 | 2 | 1 | **20/24** |

For the DOIs, FAIR-Checker reads Zenodo's metadata, which the project cannot change much. The DCAT catalogue scores higher on I1, I3 and F2A. That is a reason to make the DCAT records reachable from the DOI: link them from the Zenodo record, or serve them through a public FDP.

### 3.3 FOOPS! (ontology FAIRness, https://foops.linkeddata.es, `POST /assessOntology`)

| Input | Overall score | Passed | Failed |
|---|---|---|---|
| `https://w3id.org/fair-bc250-mg/ontology` | 0.083 | persistent URI scheme; HTTP | everything else (the IRI is not resolvable) |
| raw `main/ontology/wbmg.ttl`. Branch `main` still holds ontology 0.5.4, i.e. release v0.5.5 | 0.574 | licence (resolvable), prefix `wbo`, version IRI and info, basic provenance, reuse of vocabularies | `dct:title` missing (only `rdfs:label`); citation, DOI, publisher, status, issued; version IRI not resolvable; not in a public registry; no HTML documentation; labels on 28 of 36 terms, descriptions on 27 of 36 |
| raw `main/ontology/edgv-hidrografia.ttl` | 0.535 | licence, labels and descriptions on 37 of 37 terms, version IRI and info | `dct:title`; `vann:preferredNamespacePrefix`/`Uri` missing; citation, DOI, publisher, status, issued; not in a registry; no HTML documentation |

The 8 `wbo:` terms without a label are all deprecated terms, checked locally with rdflib on the 0.5.6 working tree:

- `hasRegime`, `isSaline`, `isArtificial`, `hasDrainageStretch`, `hasJurisdiction`, `isApproximate`, `HydrologicalRegime`, `Jurisdiction`.
- See `ontology/wbmg.ttl:525-532`. They have `owl:deprecated` and `dct:isReplacedBy` but no label.

---

## 4. Principle by principle

### F1 – (Meta)data are assigned a globally unique and persistent identifier

**Dataset: met at archive level, partly at record level.**

- The DOIs resolve:
  - `https://doi.org/10.5281/zenodo.25374962` → **302** → `https://zenodo.org/doi/10.5281/zenodo.25374962` → 302 → `https://zenodo.org/records/25380824` (**200**).
  - `10.5281/zenodo.25380824` → 302 → 200.
  - `10.5281/zenodo.25374963` (v0.5.3) → 302.
- DataCite state of each DOI is `findable`.
- The concept DOI is cited in `README.md:3-5`, `CITATION.cff:6` and `metadata/catalog.ttl:178-181` (`adms:identifier`, schema agency DataCite).
- Every record has a w3id IRI, e.g. `wb:148829` = `https://w3id.org/fair-bc250-mg/waterbody/148829`. The pattern follows the IBGE feature id, so it is unique and stable across releases.
- **Gap:** all w3id IRIs return **404** today. Tested: `/`, `/ontology`, `/edgv`, `/waterbody/148829`, `/catalog`, `/distribution/wbmg-ttl`.
- State of [perma-id/w3id.org PR #7593](https://github.com/perma-id/w3id.org/pull/7593) via the GitHub API:
  - Title "Add /fair-bc250-mg/ (FAIR BC250 MG hydrography Linked Data)".
  - `state: open`, `merged: false`, `draft: false`.
  - Created 2026-12-18T12:20:06Z, 0 comments, 0 review comments.
  - `mergeable_state: unstable`; the combined commit status is `pending` with no checks reported.
  - Files: `ids/fair-bc250-mg/.htaccess` (102 lines) and `README.md` (51 lines).
  - For reference, the 10 most recent closed PRs in that repository were merged the same day they were opened, apart from one that was closed without merging.

**Ontologies: partly.**

- Ontology IRIs:
  - `https://w3id.org/fair-bc250-mg/ontology` with version IRI `.../ontology/0.5.6` (`ontology/wbmg.ttl:44-49`).
  - `https://w3id.org/fair-bc250-mg/edgv` with version IRI `.../edgv/0.2.1` (`ontology/edgv-hidrografia.ttl:40-44`).
  - Both have `owl:priorVersion`.
- Both are covered by the Zenodo DOI of the whole package but have no DOI of their own.
- **Gap:** the version IRIs are not resolvable. Even after the merge, the rule at `w3id/fair-bc250-mg/.htaccess:51-59` sends `/ontology/<x.y.z>` to the file on `main`, not to the file at tag `v<x.y.z>`. A version IRI would then return the current version, not the one it names.

### F2 – Data are described with rich metadata

**Dataset: met.**

- DataCite record of 10.5281/zenodo.25380824 (`https://api.datacite.org/dois/10.5281/zenodo.25380824`, 200):
  - title; creator "Torres Schowantz, Felipe" with affiliation University of Twente;
  - publisher Zenodo; year 2026; type Dataset; language `en`; version 0.5.5;
  - full description;
  - 10 subjects: hydrography, water body, linked data, ontology, ET-EDGV, BC250, IBGE, Minas Gerais, GeoSPARQL, FAIR;
  - rights CC BY 4.0 (SPDX `cc-by-4.0`);
  - 5 related identifiers: 2 × `IsDerivedFrom` (the IBGE WFS DescribeFeatureType URLs), `References` (the ET-EDGV 3.0 PDF), `IsSupplementTo` (**the GitHub repository is linked**) and `IsVersionOf` (the concept DOI).
- DCAT (`metadata/catalog.ttl:242-297`):
  - titles and descriptions in English and Portuguese;
  - 18 keywords (9 en, 9 pt);
  - INSPIRE theme `hy` and EU theme `ENVI`;
  - `dct:spatial` with Wikidata Minas Gerais (Q39109) and two `dcat:bbox` (CRS84 and EPSG:4674);
  - `dct:conformsTo` ET-EDGV 3.0, GeoSPARQL 1.1 and our ontology;
  - version and version notes; contact point; publisher; dates.
- **Gaps:**
  - DataCite has no ORCID (`nameIdentifiers: []`), no `geoLocations`, and no `formats` or `sizes`.
  - There is no Portuguese title or description, although most likely users of BC250 data search in Portuguese (§2).
  - Subjects have no scheme (e.g. no GEMET or INSPIRE theme URI).
  - `.zenodo.json:5-9` and `CITATION.cff:10-13` have no ORCID.

**Ontologies: partly.**

- `ontology/wbmg.ttl:45-62` has:
  - `rdfs:label` in en and pt, `dct:description`, `dct:creator` (a literal), `dct:created`, `dct:modified`, `dct:license`, `dct:source`, `dct:references`;
  - `vann:preferredNamespacePrefix` and `vann:preferredNamespaceUri`;
  - `owl:versionInfo` with a change log.
- `ontology/edgv-hidrografia.ttl:41-53` has the same, without `vann:`.
- **Gaps (FOOPS!):** no `dct:title`, no `dct:publisher`, no `dct:issued`, no status, no `dct:bibliographicCitation`, no DOI. The creator is a literal, not an ORCID IRI.

### F3 – Metadata clearly and explicitly include the identifier of the data they describe

**Dataset: met in Zenodo, partly in DCAT.**

- Zenodo record JSON (`https://zenodo.org/api/records/25380824`, 200):
  - `doi` 10.5281/zenodo.25380824 and `conceptdoi` 10.5281/zenodo.25374962;
  - one file `Adauto-jeroboao/fair-bc250-mg-v0.5.5.zip`, 13,959,050 bytes, checksum `md5:dd35ed41883a950a5e5ca533e887cd37`.
- The schema.org JSON-LD names the same file as `distribution.contentUrl`.
- The tag v0.5.5 contains the data. Checked via the GitHub contents API:
  - `data/processed/waterbodies_mg.ttl`, 21,082,733 bytes;
  - `ontology/wbmg.ttl`;
  - `metadata/catalog.ttl`;
  - `LICENSE`.
- DCAT distributions (`metadata/catalog.ttl:70-156`) have `dcat:downloadURL`, `dcat:accessURL`, `dcat:mediaType`, `dct:format` and `dcat:byteSize`.
- **Gaps:**
  - The download URLs are w3id IRIs (404 now).
  - The access URLs and the `dct:conformsTo` XSD point to tag `v0.5.6`, which is not pushed yet. `https://github.com/Adauto-jeroboao/fair-bc250-mg/blob/v0.5.6/ontology/wbmg.ttl` and `https://raw.githubusercontent.com/.../v0.5.6/data/original/CCAR_BC250_2025_hid_massa_dagua_a.xsd` both returned **404**. The same paths at v0.5.5 return 200.
  - The DCAT datasets carry no `dct:identifier` or `adms:identifier` with the DOI; only the catalogue does, at line 178.
  - No `spdx:checksum` on the distributions.

**Ontologies: partly.** The ontology files do not state the DOI of the archive that contains them.

### F4 – (Meta)data are registered or indexed in a searchable resource

**Dataset: met through DataCite and Zenodo; partly for the DCAT records.**

- DataCite and Zenodo indexing, with ranks: see §2.
- F-UJI FsF-F4-01M: 2/2.
- The DCAT records are loaded into a FAIR Data Point, but only a local one. Their subjects are `http://localhost:8080/...` (`metadata/fdp-records/fdp.ttl:7`, `metadata/fdp-records/dataset-waterbodies-mg.ttl:10`). They are not in the FDP Index or any public catalogue.
- Not registered in dados.gov.br, the INDE catalogue (`metadados.inde.gov.br`) or the IBGE catalogue.
- OpenAIRE indexing: **not verified** (the API call timed out).

**Ontologies: not yet.** FOOPS! FIND3 reports "Ontology not found in a public registry". They are in none of LOV, BioPortal, EarthPortal or OLS. Registry membership was checked only through FOOPS!: the LOV API returned 404 to direct queries.

### A1 – Retrievable by their identifier using a standardised protocol

**Dataset: met for the DOI path, partly for the linked-data IRIs.**

- DOI → HTTPS landing page (200) → file `https://zenodo.org/api/records/25380824/files/.../content`. F-UJI FsF-A1-02MD 2/2.
- The redirect rules are written (`w3id/fair-bc250-mg/.htaccess`, documented in `w3id/fair-bc250-mg/README.md:10-47`). Every target URL in them was requested and all **12 targets answer**:
  - 10 × 200: GitHub repository page, `docs/term-mapping.md`, and the raw files `waterbodies_mg.ttl`, `waterbodies_mg_sample.ttl`, both originals, `catalog.ttl`, `wbmg.ttl/.owl`, `edgv-hidrografia.ttl/.owl`;
  - 1 × the DOI (302 to Zenodo).
- **Gaps:**
  - All w3id IRIs return 404 until the PR is merged.
  - `docs/decisoes-ontologias.md:613-614` says the rules were "testadas num Apache local". No log or script of that test is kept in the repository, and `w3id/fair-bc250-mg/README.md` does not describe it (**not verified**). It was not reproduced here.
  - Every instance IRI, e.g. `/waterbody/148829`, will return the whole 21 MB Turtle file rather than a description of that one record. The `text/html` variant goes to the repository home page, not to a page about the record.
  - raw.githubusercontent.com serves `.ttl` and `.owl` as `text/plain; charset=utf-8`, not `text/turtle` or `application/rdf+xml`. Strict clients may refuse the response.
  - The IBGE WFS distributions in DCAT use `count=10` (`metadata/catalog.ttl:29,32`). This is documented in an `rdfs:comment`.

**Ontologies: partly.** Same situation. The `.ttl` and `.owl` files are downloadable from GitHub and from the Zenodo zip.

### A1.1 – The protocol is open, free and universally implementable

**Met (both).** Only HTTPS is used: doi.org, zenodo.org, github.com, raw.githubusercontent.com, w3id.org and geoservicos.ibge.gov.br. F-UJI FsF-A1.1-01MD 2/2, FAIR-Checker A1.1 2/2, FOOPS! HTTP1 pass.

### A1.2 – The protocol allows authentication where necessary

**Met (both; not needed).** All content is open (`access_right: open` in `.zenodo.json:12`; `dct:accessRights .../access-right/PUBLIC` in `metadata/catalog.ttl:205,243,300`). HTTPS supports authentication. F-UJI FsF-A1.2-01MD 2/2.

### A2 – Metadata remain accessible even when the data are no longer available

**Dataset: met through Zenodo and DataCite, partly for the DCAT records.**

- The DataCite metadata of each DOI is kept by DataCite independently of the files.
- Zenodo keeps a landing page (tombstone) for withdrawn records. This is Zenodo policy and was not tested.
- **Gaps:**
  - The richer DCAT records exist only in the GitHub repository and inside the Zenodo zip.
  - The repository is not archived in Software Heritage: `https://archive.softwareheritage.org/api/1/origin/https://github.com/Adauto-jeroboao/fair-bc250-mg/get/` returned **404**, "Origin ... not found". The Zenodo record's `swh` field is empty.

**Ontologies: partly.** Same situation.

### I1 – A formal, accessible, shared and broadly applicable language for knowledge representation

**Met (both).**

- Data: RDF 1.1 Turtle, 196,652 triples (parsed with rdflib). Geometries are GeoSPARQL `geo:wktLiteral` with the EPSG:4674 CRS IRI.
- Metadata: DCAT 3 in Turtle; DataCite JSON; schema.org JSON-LD. Content negotiation `Accept: application/ld+json` on `https://zenodo.org/api/records/25380824` returns 200 `application/ld+json`. The same JSON-LD is embedded in the landing page HTML; the landing page itself ignores the Accept header and returns `text/html`.
- Ontologies: OWL 2 in Turtle and RDF/XML. HermiT reports consistent and no unsatisfiable classes (`docs/reasoner-check.txt:2-3`).
- SHACL report on the data: `Conforms: True` (`docs/shacl/waterbodies_mg_report.txt:2`).
- F-UJI FsF-I1-01M 2/2. FAIR-Checker I1: 1/2 on the DOIs, 2/2 on `catalog.ttl`.

### I2 – (Meta)data use vocabularies that follow FAIR principles

**Partly (both).** Reused vocabularies were dereferenced with `Accept: text/turtle, application/rdf+xml`:

| Vocabulary | Namespace / sample IRI | Result |
|---|---|---|
| GeoSPARQL 1.1 (OGC) | `http://www.opengis.net/ont/geosparql` | 200, Turtle |
| SKOS (W3C) | `http://www.w3.org/2004/02/skos/core` | 200, RDF/XML |
| PROV-O (W3C) | `http://www.w3.org/ns/prov` | 200, Turtle |
| DCAT (W3C) | `http://www.w3.org/ns/dcat` | 200, Turtle |
| Wikidata | `http://www.wikidata.org/entity/Q39109` | 200, Turtle |
| GeoNames ontology / features | `https://www.geonames.org/ontology`, `https://sws.geonames.org/3462202/about.rdf` | 200, RDF/XML |
| IGN France topo | `http://data.ign.fr/def/topo` | 200, RDF/XML |
| OGC HY_Features | `https://www.opengis.net/def/schema/hy_features/hyf/` | 200, Turtle |
| WHOW Hydrography | `https://w3id.org/whow/onto/hydrography` | 200, but `text/plain` |
| ENVO (OBO) | `http://purl.obolibrary.org/obo/ENVO_00000020` | 200, but HTML for this Accept header |
| INSPIRE feature concepts / code lists | `http://inspire.ec.europa.eu/featureconcept/StandingWater` | 200, but HTML for this Accept header |
| **ET-EDGV 3.0 (DSG/CONCAR)** | – | **No official machine-readable version exists.** DSG publishes a JSON model (`dsgoficial/modelagens`, `master_file_300.json`, 200). Our OWL/SKOS encoding (`ontology/edgv-hidrografia.ttl`) is the only RDF form, and it is not resolvable or registered yet |

**Gaps:**

- The central domain vocabulary is our own encoding. Until the w3id IRIs resolve and the ontology is registered, it does not itself meet F1/F4/A1.
- In the Zenodo metadata, F-UJI FsF-I2-01M scored 0/2 and FAIR-Checker I2 scored 1/2: only schema.org and Dublin Core are used there.
- Registry status in LOV/BioPortal of the W3C/OGC vocabularies was **not verified** live (the LOV API answered 404).

### I3 – (Meta)data include qualified references to other (meta)data

**Met (both).** Counted with rdflib on the 0.5.6 working tree.

Data:

- 8,444 `prov:wasDerivedFrom` links to IBGE WFS records, one per water body and drainage line (1,607 + 6,837).
- 107 `skos:closeMatch` to Wikidata items, with 107 GeoNames features in `wbo:externalClassification`.
- `geo:sfWithin` / `geo:sfIntersects` `wd:Q39109` (Minas Gerais), computed from the IBGE state boundary.
- `wbo:isPartOf` / `wbo:hasPart` between polygons, drainage lines and water features.

Ontologies:

- `owl:imports <https://w3id.org/fair-bc250-mg/edgv>` (`ontology/wbmg.ttl:46`).
- SKOS mappings to ENVO, GeoNames, Wikidata, INSPIRE, IGN topo, WHOW and HY_Features (see `docs/term-mapping.md`).
- `dct:references` (`ontology/wbmg.ttl:53-55`).

Metadata:

- DataCite relation types `IsDerivedFrom`, `References`, `IsSupplementTo`, `IsVersionOf`.
- DCAT `dct:source`, `prov:wasDerivedFrom`, `dct:conformsTo`, `dcat:accessService`.
- F-UJI FsF-I3-01M 2/2.
- **Gap:** FAIR-Checker I3 is 0/2 on the DOIs, because the Zenodo JSON-LD has fewer than 3 URL authorities. It is 2/2 on `catalog.ttl`.

### R1 – (Meta)data are richly described with a plurality of accurate and relevant attributes

**Dataset: met.**

- Description, scale 1:250,000 and version notes (`metadata/catalog.ttl:268`).
- Spatial coverage. SHACL shapes with negative tests (`shapes/`).
- Data-quality findings (`docs/shacl/findings.csv`).
- A source check of 50 records against the live WFS: attributes and geometry match in all 50, the location relation in 49 (`docs/source-check.md`).
- The decision report (`docs/decisoes-ontologias.md`). F-UJI FsF-R1-01M 2/2.
- **Gaps:**
  - Data quality is documented in Markdown and CSV, not in a machine-readable form such as DQV.
  - IBGE's own use limitation, quoted in Portuguese in the INDE ISO record, is not repeated in our metadata. In English: "due to the scale of representation (1:250,000) … recommended for spatial analysis at a macro level". The record also says the water body class "presents restrictions in the northern region".

**Ontologies: partly.** Definitions are in Portuguese and English. FOOPS!: `edgv` has labels and descriptions on 37/37 terms; `wbmg` (main, 0.5.4) on 28/36 and 27/36, the missing ones being the deprecated terms (see §3.3). There is no HTML documentation (FOOPS! DOC1). The planned `text/html` target is a Markdown page on GitHub (`.htaccess:56-57`).

### R1.1 – (Meta)data are released with a clear and accessible data usage licence

**Dataset: partly. Ontologies: partly.**

Our side is clear and machine-readable:

- DataCite `rightsList`: CC BY 4.0, `rightsUri` `https://creativecommons.org/licenses/by/4.0/legalcode`, SPDX `cc-by-4.0`.
- Zenodo `license.id = cc-by-4.0`. schema.org `license`.
- DCAT `dct:license` on the catalogue, on every dataset and on every distribution (`metadata/catalog.ttl:48,56,74,...,255`), plus `dct:rights` statements (`:220,258,306`).
- Ontology headers (`ontology/wbmg.ttl:59`, `ontology/edgv-hidrografia.ttl:51`).
- `LICENSE:1-15`, `CITATION.cff:8`, `README.md:103-106`.
- The licence URL returns 200. F-UJI FsF-R1.1-01M 1/1, FAIR-Checker R1.1 2/2, FOOPS! OM4.1 and OM4.2 pass.

Gaps:

1. **The upstream IBGE terms for BC250 are not clearly compatible with CC BY 4.0.**
   - The only BC250 terms of use found on the IBGE server are for the **2019** edition: `https://geoftp.ibge.gov.br/cartas_e_mapas/bases_cartograficas_continuas/bc250/versao2019/informacoes_tecnicas/BC250_termo_uso_2019.pdf` ("Termo de Compromisso de Uso"). In summary, it:
     - grants use of the data "somente no apoio a projetos de trabalho" (only in support of work projects);
     - forbids renting or selling the product, and makes any commercialisation subject to written authorisation from IBGE;
     - treats the data as protected by copyright;
     - requires the credit "Fonte: IBGE/DGC. Base Cartográfica Contínua do Brasil, escala 1:250.000 – BC250: versão …".
   - CC BY 4.0 allows commercial reuse. If those terms still applied, relicensing IBGE-derived content under CC BY 4.0 would grant more than IBGE grants.
   - The directories `versao2023/informacoes_tecnicas/` and `versao2025/informacoes_tecnicas/` contain only the technical documentation (`documentacao_tecnica__bc250_2025_12_04.pdf`), with no terms of use. Searching the text of the 2025 documentation found no licence or terms clause.
   - The WFS GetCapabilities states `ows:Fees NONE` and `ows:AccessConstraints NONE`.
   - The INDE ISO 19115 record of the layer (`metadados.inde.gov.br` CSW, id `989025b8-dc07-4bcb-b6bb-f6ae3ec9a82c`, from the WFS `MetadataURL`) has only a `useLimitation` about scale and the northern region. It has no licence.
   - The IBGE GeoNetwork copy of the record answered 403.
   - In favour of openness: IBGE's *Plano de Dados Abertos 2024-2025* lists "Base Cartográfica Contínua do Brasil na escala 1:250.000 (BC250), versão 2023" for publication on dados.gov.br in an open format (table "Produtos Geoespaciais"). Its glossary defines *licença aberta* as one that lets anyone use, reuse and redistribute, "sujeito a, no máximo, a exigência de creditar a sua autoria e compartilhar pela mesma licença".
   - The 2025 edition is not named in that plan. The licence shown on dados.gov.br for BC250 was **not verified**.
   - The project's statement "open government data (Decree 8.777/2016)" (`README.md:105`, `LICENSE:10-12`, `metadata/catalog.ttl:259,307`) is consistent with the plan. The decree's text was **not verified** here.
   - **Conclusion:** CC BY 4.0 with attribution to IBGE is defensible on the basis of the open data plan. The older product terms conflict with it, and no current IBGE text confirms it for BC250 2025.
2. The exact credit text IBGE asks for is not used anywhere in the repository. The repository writes "IBGE, BC250 2025 …" instead of "Fonte: IBGE/DGC. Base Cartográfica Contínua do Brasil, escala 1:250.000 – BC250: versão 2025".
3. `data/processed/waterbodies_mg.ttl` contains no licence triple: 0 occurrences of `creativecommons`. Someone who downloads only that file through `/distribution/waterbodies-mg-ttl` gets no machine-readable licence.
4. GitHub reports the repository licence as "Other / `NOASSERTION`" (`api.github.com/repos/Adauto-jeroboao/fair-bc250-mg`). `LICENSE` is a short custom notice, not the canonical CC BY 4.0 text, so GitHub and tools that read GitHub do not recognise it.
5. Ontologies: CC BY 4.0 on an encoding of ET-EDGV 3.0. The licence of the ET-EDGV specification itself was not established. The project lists this as open: "Verificar as licenças marcadas como não verificadas" (`docs/decisoes-ontologias.md:619`).

### R1.2 – (Meta)data are associated with detailed provenance

**Dataset: met for the data, partly for the metadata. Ontologies: partly.**

- **Per-record provenance:** each water body and drainage line has `prov:wasDerivedFrom` to the exact WFS GetFeature URL of its source feature. There are 8,444 such links, all distinct: 1,607 + 6,837, i.e. every record. Example at `data/processed/waterbodies_mg.ttl:75037`. Two were tested:

  | Record | Source URL | Result |
  |---|---|---|
  | `wb:148829` | `https://geoservicos.ibge.gov.br/geoserver/wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=CCAR%3ABC250_2025_hid_massa_dagua_a&featureID=BC250_2025_hid_massa_dagua_a.148829` | **200** `application/gml+xml; version=3.2`, `numberReturned="1"`, `gml:id="BC250_2025_hid_massa_dagua_a.148829"`, `CCAR:nome` "Lagoa Exu" (our `rdfs:label` is "Lagoa Exu"@pt) |
  | `ds:10000477` | `...typeNames=CCAR%3ABC250_2025_hid_trecho_drenagem_l&featureID=BC250_2025_hid_trecho_drenagem_l.10000477` | **200**, `numberReturned="1"`, `gml:id="BC250_2025_hid_trecho_drenagem_l.10000477"`, `CCAR:nome` "Rio Grande" |

  `docs/source-check.md` records a larger check of 50 records on the same day: attributes and geometry match in all of them.
- **External typings:** each of the 107 gazetteer classifications carries `prov:generatedAtTime` and `prov:wasDerivedFrom` to the GeoNames RDF and to the exact Wikidata revision (`oldid=`), e.g. `data/processed/waterbodies_mg.ttl:50958-50960`.
- **Dataset level:** DCAT `prov:wasDerivedFrom` and `dct:source` to the IBGE source dataset (`metadata/catalog.ttl:260,297`). The original IBGE files are published in `data/original/` (`data/original/README.md`). The pipeline is in `scripts/01-14`. DataCite has `IsDerivedFrom`.
- **Gaps:**
  - There is no `prov:Activity` or `prov:wasGeneratedBy` for the dataset: retrieval date of the WFS data, software and commit, script names. `metadata/catalog.ttl` has 0 `prov:wasGeneratedBy` or `generatedAtTime`.
  - The provenance URLs are live service queries, not snapshots. If IBGE republishes or renumbers the `BC250_2025` layers they stop resolving. The copies in `data/original/` mitigate this but are not linked per record.
  - The water features (`wf:`) carry no provenance of their own. They are grouped by our scripts, which is described in the ontology and the docs, not in PROV.
  - F-UJI FsF-R1.2-01M-2 is 0: no formal PROV in the repository metadata.
  - Ontologies: `dct:source` and `dct:created`/`modified`, but FOOPS! OM5.2 fails for lack of `dct:issued` and publisher.

### R1.3 – (Meta)data meet domain-relevant community standards

**Dataset: partly. Ontologies: partly.**

Standards followed:

- **ET-EDGV 3.0** (DSG/CONCAR), the Brazilian national standard for vector geospatial data. BC250 2025 itself is built on it, as the WFS abstract says. Declared with `dct:conformsTo` (`metadata/catalog.ttl:206,244-246`); the PDF returns 200.
- **OGC GeoSPARQL 1.1** (`dct:conformsTo`; the spec URL returns 200).
- **W3C DCAT 3** with **DCAT-AP 3** authority tables (file type, access right, language, data theme) and **GeoDCAT-AP** `dcat:bbox` in GeoSPARQL WKT.
- **FAIR Data Point** metadata schemas written by us as SHACL (`metadata/schemas/dataset.shacl.ttl`, `distribution.shacl.ttl`, explained in `metadata/schemas/README.md`). They were tested on a local FDP 1.18 only (`fdp/README.md`).
- OWL 2, SKOS, PROV-O, DataCite and Citation File Format (`CITATION.cff`).

Gaps:

- There is no ISO 19115 / INDE metadata record. The Brazilian geospatial community uses the *Perfil de Metadados Geoespaciais do Brasil* (MGB), and IBGE describes BC250 that way.
- F-UJI FsF-R1.3-01M is "initial": no community-specific metadata standard was detected in the repository metadata.
- Conformance of `metadata/catalog.ttl` with the official DCAT-AP 3 / GeoDCAT-AP SHACL was **not verified** in this assessment.
- Ontologies: no Widoco/pyLODE-style documentation. Missing MOD / FOOPS! recommended metadata (status, issued, publisher, citation). `vann:` is missing in `edgv-hidrografia.ttl`.

---

## 5. Prioritised gaps and actions

| # | Gap | Principles | Action | Who |
|---|---|---|---|---|
| 1 | w3id IRIs return 404 | F1, A1, I2 | Follow [PR #7593](https://github.com/perma-id/w3id.org/pull/7593) (open, 0 comments, status pending) and answer any review. After the merge, request every rule with each `Accept` value and keep the output in the repository as the record of the test. Today the "tested on a local Apache" claim has no artefact | maintainer (GitHub account) |
| 2 | Version IRIs resolve to `main` | F1, R1 | Change `.htaccess:51-59` and `:67-76` so that `/ontology/<x.y.z>` and `/edgv/<x.y.z>` redirect to `raw.githubusercontent.com/.../v<release>/ontology/...` (needs a version → tag table, or naming tags after the ontology version). Amend the PR before it is merged | maintainer |
| 3 | IBGE licence terms | R1.1 | Write to IBGE (e.g. ibge@ibge.gov.br) asking for the current terms for BC250 2025 and whether CC BY 4.0 redistribution of a derived RDF version is allowed. Until then, cite the *Plano de Dados Abertos 2024-2025* in `LICENSE` and the DCAT `dct:rights`, and use IBGE's credit text: "Fonte: IBGE/DGC. Base Cartográfica Contínua do Brasil, escala 1:250.000 – BC250: versão 2025" | author (external message) |
| 4 | Tag `v0.5.6` not pushed; DCAT access URLs and XSD `conformsTo` are 404 | F3, A1 | Push the tag and publish the release (Zenodo v0.5.6) before announcing the catalogue | maintainer |
| 5 | No licence or metadata inside the data file | R1.1, F3 | Have `04_to_rdf.py` write a header into `waterbodies_mg.ttl`: `<.../dataset/waterbodies-mg> a dcat:Dataset ; dct:license <CC BY 4.0> ; dct:source ... ; dcat:version ...`, or a `void:inDataset` link per record | code |
| 6 | Not found by plain-language search on Zenodo; nothing in Portuguese | F2, F4 | Add keywords (lake, river, reservoir, Brazil, lago, rio, represa, "massa d'água", hidrografia). Add a Portuguese description paragraph. Add "Brazil" to the title. Add the ORCID and a Zenodo `locations` entry (Minas Gerais, bbox). Fix the GitHub description typos, add topics, set the homepage to the DOI | metadata |
| 7 | GitHub Pages off; no HTML for ontologies or records | A1, R1 | Turn on Pages (`docs/`, see `docs/query/README.md:58-63`). Generate HTML ontology documentation (pyLODE or Widoco) and point the `text/html` rules there. Optionally add per-record HTML pages, or point record IRIs at the query page with a DESCRIBE query | maintainer |
| 8 | Ontology metadata incomplete; not registered | F2, F4, R1.3 | Add `dct:title`, `dct:publisher`, `dct:issued`, `bibo:status`, `dct:bibliographicCitation`, the DOI, the creator as ORCID IRI and `vann:` in `edgv`. Add `rdfs:label` to the 8 deprecated `wbo:` terms. Then submit to LOV and EarthPortal or BioPortal and re-run FOOPS! | ontology |
| 9 | DCAT records only on a local FDP | F4, A2, R1.3 | Deploy the FDP publicly (or use a hosted one) and register it in the FDP Index. Consider an ISO 19115 / MGB record in INDE | maintainer |
| 10 | Dataset-level provenance | R1.2 | Add a `prov:Activity` (retrieval time from `data/raw/external/retrieved.json` and the WFS fetch, scripts, git commit) linked by `prov:wasGeneratedBy` from the dataset and distributions. Link the `data/original/` files as the snapshot of the WFS sources | code |
| 11 | No checksums in DCAT | F3, R1 | Add `spdx:checksum` (SHA-256) to each file distribution in `12_catalog.py` | code |
| 12 | Licence not recognised by GitHub | R1.1 | Replace `LICENSE` with the canonical CC BY 4.0 legal code and move the IBGE and ET-EDGV notices to `NOTICE` or `README` | maintainer |
| 13 | Repository not in Software Heritage | A2 | Request "Save Code Now" for the repository URL | maintainer (external request) |
| 14 | Turtle served as `text/plain` | I1, A1 | Accept for now, or serve the files from GitHub Pages: on Pages `.ttl` is served as `text/turtle` (**not verified**). Point the w3id rules there | maintainer |

Items 1, 3 and 13 involve an external party (w3id maintainers, IBGE, Software Heritage) and are for the project author to decide and do.

**Release, after this assessment (items 2, 4, 7; 2026-12-19).** Tag `v0.5.6` is pushed and the release is
on Zenodo, DOI [10.5281/zenodo.25403055](https://doi.org/10.5281/zenodo.25403055); the eight files in the catalogue
match their SHA-256 checksums at that tag. GitHub Pages is on, so the query page is live (HTML pages for the
ontologies are still missing). The w3id rules in pull request 7593 now send version IRIs to the release tags.
GitHub reports the licence as `CC-BY-4.0`.

**w3id, after this assessment (item 1; 2026-12-27).** Pull request 7593 was merged. The ontology, version, catalogue
and download IRIs and one IRI of each kind of resource were requested and answered 200 after the redirect. The
scores of the tools were measured again on 2026-12-28 (section 1).

**FAIR Data Point, after this assessment (item 9; 2026-12-28).** The DCAT records are published as a static FAIR
Data Point: Turtle files in `docs/fdp/`, written by `scripts/15_static_fdp.py` and served by GitHub Pages, so no
server is needed. Static FAIR Data Points are also used by other projects ([Lean FDP](https://github.com/LeanFDP)).
It has no REST API and no content negotiation. Registering it in an FDP index is still the author's action.

**Licence compatibility, after this assessment (items 3, 6, 10, 11, 12).**

- `LICENSE` is now the official CC BY 4.0 legal code (`creativecommons.org/licenses/by/4.0/legalcode.txt`). The copyright line, the IBGE source and the ET-EDGV note moved to `NOTICE`.
- IBGE's credit text is now in `NOTICE`, `README.md` ("Source and credit"), `.zenodo.json` (description and notes), `CITATION.cff` (message and the BC250 reference) and `metadata/catalog.ttl` (`dct:bibliographicCitation` of the IBGE source, and the rights statements of the source and of the derived dataset). The text is "Fonte: IBGE/DGC. Base Cartográfica Contínua do Brasil, escala 1:250.000 – BC250: versão 2025. Rio de Janeiro, 2025.", which is the wording of `BC250_termo_uso_2019.pdf` with 2025 in place of 2019.
- These texts say that compatibility of CC BY 4.0 redistribution with IBGE's terms has not been confirmed. Nothing in this change settles gap R1.1-1.
- Confirming the terms with IBGE (item 3) is still the author's action.
- Also done in `scripts/12_catalog.py`:
  - SHA-256 `spdx:checksum` on every file distribution (item 11);
  - a dataset-level `prov:Activity` (item 10);
  - `dct:accessRights` on the catalogue, datasets, distributions and the WFS service;
  - Portuguese titles, keywords and labels;
  - a Minas Gerais `dcat:bbox` from the IBGE state boundary.
- Also done in `.zenodo.json`: Portuguese keywords and summary, plus `locations` (item 6, in part).

---

## 6. Method and reproducibility

- **Identifiers and metadata:** `curl` against doi.org, `api.datacite.org/dois/...`, `zenodo.org/api/records/...` (JSON, and `application/ld+json`) and the Zenodo landing page (embedded JSON-LD). Also `api.github.com` for PR #7593, its files and commit status, and the repository metadata.
- **Search:** Zenodo `api/records?q=...&size=25` (the anonymous page size is limited to 25), with and without `sort=bestmatch`. DataCite `api.datacite.org/dois?query=...&page[size]=50`.
- **Tools:**
  - F-UJI public web form (`inc_result.php`, metrics v0.8).
  - FAIR-Checker `GET /api/check/metrics_all?url=...`.
  - FOOPS! `POST /assessOntology` with `{"ontologyUri": ...}`.
  - None required an account.
- **Provenance:** two WFS GetFeature URLs taken from the data were requested and the GML was inspected for `gml:id`, `numberReturned` and `nome`.
- **Licence:**
  - WFS GetCapabilities (`ows:Fees`, `ows:AccessConstraints`, `MetadataURL`).
  - The INDE CSW ISO record.
  - The geoftp directory listings for BC250 `versao2019` to `versao2025`.
  - The texts of `BC250_termo_uso_2019.pdf`, the BC250 2025 technical documentation and IBGE's *Plano de Dados Abertos 2024-2025*, extracted with `pdftotext`.
- **Local counts:** rdflib on `data/processed/waterbodies_mg.ttl` and `ontology/wbmg.ttl` (working tree, release 0.5.6 in preparation).
- **Not verified:**
  - Google / Google Dataset Search indexing; OpenAIRE (timeout); the BC250 licence on dados.gov.br.
  - The text of Decree 8.777/2016.
  - The local Apache test of the w3id rules.
  - DCAT-AP SHACL conformance.
  - LOV registry status of the reused vocabularies (LOV API 404).
  - How GitHub Pages would serve `.ttl`.
