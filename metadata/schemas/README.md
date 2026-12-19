# FAIR Data Point metadata schemas

Our own metadata schemas for the FAIR Data Point (FDP), one file per record type:

| File | Target class | Replaces the FDP default schema |
|---|---|---|
| [`dataset.shacl.ttl`](dataset.shacl.ttl) | `dcat:Dataset` | Dataset |
| [`distribution.shacl.ttl`](distribution.shacl.ttl) | `dcat:Distribution` | Distribution |

## How they fit in the FDP

An FDP metadata schema is a SHACL shapes graph. The FDP validates every record it receives
against the schema of its type, and builds its edit form from the same shapes
(`dash:editor`, `dash:viewer`, `sh:name`, `sh:order`).

The default Dataset and Distribution schemas of the FDP (1.16 to 1.18) extend the generic
**Resource** schema, which already requires `dct:title`, `dct:hasVersion` and `dct:publisher`
(with `foaf:name`), each exactly once, and allows at most one `dct:description`,
`dct:language`, `dct:license` and `dct:rights` (IRI). Our schemas keep that relation: they
hold only the Dataset- or Distribution-specific shape, keep every property and editor of the
FDP default, and add our requirements. To use them, paste each file over the definition of
the matching default schema in the FDP (Metadata schemas, Dataset / Distribution, edit,
publish a new version), keeping "Resource" as the parent. `scripts/06_publish_fdp.py` does the
same through the FDP REST API.

## What they require

Cardinality: `1` exactly one, `1..*` at least one, `0..1` optional and at most one,
`0..*` optional. **Bold** = added or tightened by us.

### Dataset (`dataset.shacl.ttl`)

| Property | Value | Card. | Why |
|---|---|---|---|
| `dct:license` | IRI | **1** | Reuse conditions must be machine-readable (FAIR R1.1; mandatory in our profile). |
| `dcat:theme` | IRI | 1..* | FDP default; we use INSPIRE `hy` and EU data theme `ENVI`. |
| `dcat:keyword` | literal | **1..*** | Findability (F2); recommended by DCAT-AP. |
| `dct:spatial` | IRI, or `dct:Location` with one `dcat:bbox` as `geo:wktLiteral` | **1..*** | Geospatial data: spatial coverage is mandatory in GeoDCAT-AP. |
| `dct:conformsTo` | IRI | **1..*** | The data model (ET-EDGV 3.0, GeoSPARQL 1.1, our ontology); FAIR R1.3. |
| `prov:wasDerivedFrom`, `dct:source` | IRI | **0..*, warning if both absent** | Provenance (R1.2): the IBGE source. Recommended, not required. |
| `dct:accessRights` | IRI | **0..1** | EU access-right authority (DCAT-AP). |
| `dct:issued`, `dct:modified` | `xsd:dateTime` | 0..1 | FDP default. |
| `dcat:landingPage` | IRI | 0..1 | FDP default. |
| `dcat:contactPoint` | IRI | 0..1 | FDP default. |

### Distribution (`distribution.shacl.ttl`)

| Property | Value | Card. | Why |
|---|---|---|---|
| `dcat:downloadURL` or `dcat:accessURL` | IRI, each 0..1 | **at least one of the two** | A distribution must say where to get the data (DCAT 3; FAIR A1). |
| `dcat:mediaType` | literal `type/subtype` | 1 | FDP default (the FDP wants a literal); **we check the IANA form**. |
| `dct:license` | IRI | **1** | Each file states its licence (R1.1). |
| `dct:format` | IRI | **0..1** | EU file-type authority (DCAT-AP). |
| `dcat:byteSize` | `xsd:nonNegativeInteger` | 0..1 | FDP default; **typed as in DCAT 3**. |
| `dct:conformsTo` | IRI | **0..*** | e.g. OWL 2 for the ontology files. |
| `dct:issued`, `dct:modified` | `xsd:dateTime` | 0..1 | FDP default. |
| `dcat:format` | literal | 0..1 | Kept only because the FDP default has it. |

## Basis

- [DCAT 3](https://www.w3.org/TR/vocab-dcat-3/) (W3C Recommendation): classes and properties.
- [DCAT-AP 3](https://semiceu.github.io/DCAT-AP/releases/3.0.0/): licence, access rights,
  file-type and data-theme authority tables.
- [GeoDCAT-AP 3](https://semiceu.github.io/GeoDCAT-AP/releases/3.0.0/): `dct:spatial` with
  `dct:Location` and `dcat:bbox` as GeoSPARQL WKT.
- [PROV-O](https://www.w3.org/TR/prov-o/): `prov:wasDerivedFrom`.

## Notes

- The records in [`../catalog.ttl`](../catalog.ttl) carry more than the FDP accepts (two
  languages per title, dates as `xsd:date`, media types as IRIs). `scripts/06_publish_fdp.py`
  (`fdp_profile`) reduces them before upload; validate the reduced form, not the raw file.
- The SHACL standard reports a warning as non-conformance. With pySHACL, use
  `allow_warnings=True` to accept records that only lack provenance.
