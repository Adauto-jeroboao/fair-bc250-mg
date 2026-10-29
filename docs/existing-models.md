# Is there already a semantic model for BC250 / ET-EDGV hydrography?

Searched on 2026-10-29. Short answer: **no**. IBGE publishes BC250 only as GIS data (WFS/GML, shapefile)
with ISO 19115 metadata, and no RDF, ontology or SPARQL endpoint. The data model behind it, ET-EDGV 3.0
(CONCAR), is a UML/OMT-G specification, not an ontology.

| Candidate | What it is | Covers our data? | Use in this project |
|---|---|---|---|
| ET-EDGV 3.0 (CONCAR, [PDF](https://inde.gov.br/pdf/ET-EDGV_versao_3.0_2018_05_20.pdf)) | National vector data spec, OMT-G diagrams | Yes, it defines `Massa_Dagua` and its code lists | Source of our class and code-list definitions; linked with `rdfs:seeAlso` |
| EDGV OWL ontology, UFPR ([Souza & Camboim 2026](https://doi.org/10.3390/ijgi15020087), [repo](https://github.com/LabgeolivreUFPR/reasoning_ontology)) | OWL ontology derived from ET-EDGV | No, only the *Buildings* category; the paper names Hydrography as future work | None. Cite it as related work |
| OGC HY_Features ([hyf](https://www.opengis.net/def/schema/hy_features/hyf/HY_WaterBody)) | OGC hydrology feature model, published as SKOS concepts | Partly: `HY_WaterBody`, `HY_Lake` | `skos:closeMatch` from `wbo:WaterBody` and `wbo:Lake` |
| SAWGraph water ontology ([geoconnex](https://ontologies.geoconnex.us/sawgraph-water-ontology)) | OWL adaptation of HY_Features, HyFO and GWML2 | Partly (US-oriented) | Not used; could replace hyf links later |
| WHOW hydrography ([arXiv](https://arxiv.org/pdf/2305.11051)) | Water Framework Directive (EU) oriented | Partly | Not used |
| ENVO | Environment ontology (OBO) | Types: lake, reservoir, river, lagoon | `rdfs:subClassOf` targets |
| GeoSPARQL 1.1 | OGC standard for geometry in RDF | Geometry, spatial relations | `geo:Feature`, `geo:hasGeometry`, `geo:asWKT`, `geo:sfWithin` |

So we build a small application ontology (`ontology/wbmg.ttl`) that keeps the ET-EDGV class and code
lists and reuses GeoSPARQL, ENVO, PROV-O, SKOS, and HY_Features alignments instead of inventing
parallel terms (FAIR I2, R1.3).
