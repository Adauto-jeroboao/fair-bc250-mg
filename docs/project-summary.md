# Project summary – Group 22: FAIRification of IBGE BC250 water bodies (Minas Gerais)

## Data
We FAIRified the water bodies layer (`CCAR:BC250_2025_hid_massa_dagua_a`) of IBGE's Continuous Cartographic Base of Brazil at 1:250,000 (BC250, 2025 edition). The source is GML 3.2 from IBGE's WFS 2.0 service, modelled after the national ET-EDGV 3.0 specification, in SIRGAS 2000 (EPSG:4674). We kept the water bodies of the state of Minas Gerais: **1,607 polygons, 421 of them named**. IBGE publishes no explicit licence. We reuse the data as open government data (Decree 8.777/2016) with attribution, and release our version under CC BY 4.0.

## What we did

1. **Data acquisition (reproducible).** A Python script downloads the layer and the official Minas Gerais boundary from the IBGE WFS, keeping the raw GML and XSD untouched as the original data. A second script keeps every water body whose representative point lies inside the state and cleans the attributes. IBGE's "Desconhecido" (unknown) values are turned into missing values, not kept as data.

2. **Survey of existing semantic models.** We found no RDF, ontology or SPARQL endpoint for BC250 or for ET-EDGV hydrography. The only EDGV OWL ontology (Souza & Camboim, 2026) covers the *Buildings* category only. We therefore built a small application ontology that reuses existing vocabularies instead of inventing parallel terms:
   - GeoSPARQL for features and geometry;
   - ENVO for water body types;
   - SKOS for code lists;
   - PROV-O for provenance;
   - OGC HY_Features, aligned with `skos:closeMatch`.

3. **Semantic model and ontology** (`ontology/wbmg.ttl`, OWL, opens in Protégé; diagram in `docs/semantic-model.png`):
   - `wbo:WaterBody` is a subclass of `geo:Feature`, ENVO *water body* and `prov:Entity`.
   - It has seven disjoint subclasses, one per IBGE type (lake, reservoir, wide river stretch, abandoned meander, lagoon, bay, other), aligned to ENVO where a class exists.
   - The hydrological regime and the jurisdiction are SKOS concept schemes. We built the code lists from the values that actually occur in the data.
   - Yes/no attributes are `xsd:boolean`. Unknown values produce no triple (open-world assumption).
   - "Approximate geometry" describes the geometry, so it is attached to the geometry rather than to the water body.

4. **Persistent identifiers and RDF.**
   - Each water body gets an IRI derived from its IBGE feature id, e.g. `https://w3id.org/fair-bc250-mg/waterbody/148829`, and its geometry a separate IRI.
   - Geometry is a GeoSPARQL WKT literal with the EPSG:4674 CRS IRI, in latitude/longitude order as the CRS requires.
   - Every water body is linked to Minas Gerais in Wikidata (`geo:sfWithin wd:Q39109`).
   - Every water body is linked back to its IBGE source record with `prov:wasDerivedFrom`, a WFS request that returns exactly that feature.
   - Result: 22,081 triples in Turtle (`data/processed/waterbodies_mg.ttl`).

5. **Validation with SHACL** (`shapes/waterbody.shacl.ttl`, run with pySHACL using RDFS inference over the ontology). The shapes check:
   - cardinalities, datatypes and language tags;
   - that values come from the code lists;
   - the IRI patterns for identifiers, provenance and Wikidata links;
   - the CRS and axis order of the WKT;
   - closed shapes, so mistyped properties are rejected.

   All 1,607 records conform. A set of deliberately broken records produces 14 violations, each one the error it was designed to trigger. This shows the shapes actually catch errors.

6. **Publication setup.** We prepared a local FAIR Data Point (version 1.16, Docker Compose, persistent native RDF store) to publish the catalog, dataset and distribution metadata (DCAT).

## FAIR principles addressed
- **F1:** Globally unique, persistent IRIs for every water body.
- **F2, F4:** Rich metadata (DCAT), to be published and indexed through the FAIR Data Point.
- **A1:** Data and metadata retrievable over HTTP. Provenance links resolve to the IBGE service.
- **I1, I2:** RDF with shared, FAIR vocabularies (GeoSPARQL, ENVO, SKOS, PROV-O, HY_Features, Wikidata).
- **I3:** Qualified links to Minas Gerais, to the source features and to Wikidata.
- **R1.1:** Explicit licence (CC BY 4.0, attributing IBGE).
- **R1.2:** Provenance through PROV-O and a reproducible scripted pipeline.
- **R1.3:** Community standards (ET-EDGV, OGC GeoSPARQL, SHACL, DCAT).

## Limitations and next steps
- The w3id.org redirect for our IRIs still has to be registered. Until then the IRIs are stable names but do not resolve.
- Matching the 421 named water bodies to Wikidata items (`owl:sameAs` / `skos:closeMatch`) is designed into the model and the shapes but not yet run.
- Two IBGE attributes are almost entirely unknown in the source: jurisdiction for all records, and "artificial" for 1,595 records. FAIRification makes this gap explicit but cannot fill it.
