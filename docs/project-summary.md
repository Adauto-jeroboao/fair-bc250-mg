# Project summary: FAIRification of IBGE BC250 water bodies (Minas Gerais)

## Data
We FAIRified the water bodies layer (`CCAR:BC250_2025_hid_massa_dagua_a`) of IBGE's Continuous Cartographic Base of Brazil at 1:250,000 (BC250, 2025 edition). The source is GML 3.2 from IBGE's WFS 2.0 service, modelled after the national ET-EDGV 3.0 specification, in SIRGAS 2000 (EPSG:4674). We kept the water bodies of the state of Minas Gerais: **1,607 polygons, 421 of them named**. IBGE publishes no explicit licence. We reuse the data as open government data (Decree 8.777/2016) with attribution, and release our version under CC BY 4.0.

## What we did

1. **Data acquisition (reproducible).** A Python script downloads the layer and the official Minas Gerais boundary from the IBGE WFS, keeping the raw GML and XSD untouched as the original data. A second script keeps every water body whose representative point lies inside the state and cleans the attributes. IBGE's "Desconhecido" (unknown) values are turned into missing values, not kept as data.

2. **Survey of existing ontologies.** We found no RDF, ontology or SPARQL endpoint for BC250 or for ET-EDGV hydrography; the only EDGV OWL ontology (Souza & Camboim, 2026) covers *Buildings* only. We then compared 15 hydrography and cartography vocabularies on six criteria (type coverage, attribute coverage, cartographic authority, availability, licence, safe reuse). We link to INSPIRE Hydrography, IGN France `topo`, GeoNames, Wikidata, ENVO, WHOW and OGC HY_Features with SKOS mappings, and import none of them. INSPIRE and IGN `topo` are the most suitable for cartography. The decision process is in `docs/decisoes-ontologias.md` (Portuguese).

3. **Semantic model in two layers** (diagram in `docs/semantic-model.png`; both files open in Protégé):
   - **ET-EDGV made machine-readable** (`ontology/edgv-hidrografia.ttl`): the ET-EDGV 3.0 classes Massa_Dagua, Trecho_Drenagem, Barragem, Canal_Vala/Canal/Vala and Ilha, with their "is a kind of" hierarchy, attributes with the specified multiplicities, and the code lists as SKOS schemes, all with definitions and page numbers from the specification. The ET-EDGV 2.1.3 terms that changed are kept as deprecated, each with its 3.0 replacement. Each class states its geometry (`geo:hasGeometry`, e.g. exactly one polygon for Massa_Dagua), every term has Portuguese and English labels and definitions, and the six standard scales of Brazilian systematic mapping (Decree-Law 243/1967, Art. 8) are a SKOS list; every geometry states the scale it was acquired for (BC250: 1:250,000).
   - **Application ontology** (`ontology/wbmg.ttl`, v0.5.4): `wbo:WaterBody ≡ edgv:Massa_Dagua`. Lake, Reservoir, WideRiverStretch, AbandonedMeander, Lagoon and the other types are *defined* classes ("a Massa_Dagua whose tipoMassaDagua is X"), so a reasoner classifies every polygon from its ET-EDGV value. `wbo:WaterFeature` is the whole river or lake (after Brodaric, Hahmann & Gruninger, 2019): it groups the polygons and drainage lines that ET-EDGV keeps in separate classes. Its subclasses are River, LakeFeature and ReservoirFeature.
   - **Feature type from two gazetteers:** where IBGE gives no type (the Furnas and Três Marias reservoirs), each named feature is linked to its Wikidata item (`skos:closeMatch`), and what Wikidata (P31) and GeoNames (feature code) say is stored with the exact Wikidata revision read. A feature class is taken from them only when both agree; the IBGE value is never changed.
   - Unknown values produce no triple (open-world assumption). The term-by-term mapping is generated from the ontologies into `docs/term-mapping.md`.

4. **Persistent identifiers and RDF.**
   - Each water body, drainage line and water feature gets an IRI derived from its IBGE feature id, e.g. `https://w3id.org/fair-bc250-mg/waterbody/148829`, and each geometry a separate IRI.
   - Geometry is a GeoSPARQL WKT literal with the EPSG:4674 CRS IRI, in latitude/longitude order as the CRS requires.
   - Everything is linked to Minas Gerais in Wikidata (`geo:sfWithin wd:Q39109`) and back to its IBGE source record with `prov:wasDerivedFrom`.
   - 107 of the 1,987 named water features are linked to a Wikidata item whose GeoNames record is hydrographic; the two sources agree on 96 (78 rivers, 14 lakes, 4 reservoirs).
   - Result: 1,607 water bodies, the 6,837 drainage lines that cross them and 3,173 water features (1,937 rivers, 774 lake features, 405 reservoir features, 67 unclassified), 197,007 triples (`data/processed/waterbodies_mg.ttl`).

5. **Validation.**
   - **SHACL** (`shapes/hydrography.shacl.ttl`, pySHACL with RDFS inference): structure, code lists, IRI patterns, CRS and axis order, closed shapes. The data has 0 violations. The ET-ADGV 3.0 consistency rules are warnings: 1 river polygon breaks "Rio ⇒ possuiTrechoDrenagem", and 10 features where IBGE and the gazetteers give different types are reported. 13 deliberately broken records produce 35 violations, and every rule fires on the record written for it.
   - **Reasoning** (HermiT, `scripts/08_check_reasoner.py`): the ontologies are consistent; the classes HermiT infers for real example records equal the ones the converter asserts, including a reservoir class that comes only from the gazetteers. An ET-EDGV 2.1.3 record is mapped to 3.0, and a reservoir recorded as not artificial is rejected as inconsistent.
   - **SPARQL** (`docs/sparql-queries.md`): "all lakes" returns the same 768 polygons through the ET-EDGV route and through `wbo:Lake`; a river is returned with its polygons and drainage lines.

6. **Publication.** The repository is public on GitHub and archived on Zenodo (DOI 10.5281/zenodo.25374962). `data/original/` keeps the original IBGE data (the water body layer as the WFS returned it, and the drainage lines that cross the MG water bodies, features unchanged). `metadata/catalog.ttl` holds DCAT catalogue records (catalogue, three datasets, distributions of the original and of the FAIRified data, with licence, theme, bounding box and download links). The download URL of each file distribution is its own w3id identifier (`https://w3id.org/fair-bc250-mg/distribution/<name>`), which redirects to the file on GitHub; the rules are in `w3id/fair-bc250-mg/`, tested on a local Apache, and wait to be accepted by w3id.org. `metadata/schemas/` holds our FDP metadata schemas for Dataset and Distribution (SHACL, extending the FDP defaults), and `scripts/06_publish_fdp.py` loads those schemas and the records into a FAIR Data Point and saves each record as the FDP serves it in `metadata/fdp-records/`. It runs on a local FDP 1.18 (Docker Compose, `fdp/`). There is no public FDP yet.

## FAIR principles addressed
- **F1:** Globally unique IRIs for every water body (persistent once the w3id.org redirect is accepted) and a DOI for the whole release.
- **F2, F4:** Rich metadata (DCAT) and a DataCite record through Zenodo; indexing through a public FAIR Data Point is still to do.
- **A1:** Data and metadata retrievable over HTTPS (GitHub, Zenodo). Provenance links resolve to the IBGE service.
- **I1, I2:** RDF with shared, FAIR vocabularies (GeoSPARQL, SKOS, PROV-O), ET-EDGV itself in OWL/SKOS, and mappings to INSPIRE, IGN topo, GeoNames, Wikidata, ENVO, WHOW and HY_Features.
- **I3:** Qualified links to Minas Gerais, to the source features, to Wikidata items and to GeoNames records, with provenance.
- **R1.1:** Explicit licence (CC BY 4.0, attributing IBGE).
- **R1.2:** Provenance through PROV-O and a reproducible scripted pipeline.
- **R1.3:** Community standards (ET-EDGV, OGC GeoSPARQL, SHACL, DCAT).

## Limitations and next steps
- The w3id.org redirect rules are written and tested but not yet accepted by w3id.org. Until then the IRIs, including the download URLs, are stable names but do not resolve.
- Only 107 of 1,987 named features have a Wikidata item; most small streams have none. Wikidata has errors: 5 bot-created items mark reservoirs as lakes, and the Furnas reservoir has a duplicate item.
- Data-quality findings in the source: jurisdiction unknown for all records, "artificial" unknown for 1,595 (filled by inference for reservoirs), 43 polygons with no type (including the large Furnas and Três Marias reservoirs, now typed from Wikidata and GeoNames), 134 polygons whose `possuiTrechoDrenagem` contradicts the drainage lines, 319 drainage widths written as 0, and 4 coastal lagoons in a landlocked state.
- The URI scheme is still to be decided.
- Publish the DCAT records in a public FAIR Data Point (needs a server).
