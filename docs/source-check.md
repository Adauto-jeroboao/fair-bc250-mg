# Source check: the RDF against the live IBGE WFS

Checked on 2026-12-18, data release 0.5.6 (`data/processed/waterbodies_mg.ttl`, 196,652 triples).
The IBGE GeoServer was up, so every record was compared with the live service, fetched from the
record's own `prov:wasDerivedFrom` URL (a WFS GetFeature by `featureID`; each returned exactly one
feature). The Minas Gerais boundary fetched live (`CCAR:BC250_2025_lml_unidade_federacao_a`,
`sigla='MG'`) is identical to the copy used by the pipeline (Hausdorff distance 0).

## Sample

50 records, drawn with `random.Random(42)` over the sorted IRIs, plus fixed cases:

| Group | Records |
|---|---|
| Random water bodies (`edgv:Massa_Dagua`) | 25 |
| Random drainage lines (`edgv:Trecho_Drenagem`) | 15 |
| Fixed: Lagoa dos Ingleses 204034, Lagoa Santa 192868, Lagoa Preta 154709 | 3 |
| Water bodies that cross the border (`geo:sfIntersects`): 243309 Rio Paraíba do Sul, 239363 Represa de Igarapava, 230274 | 3 |
| Drainage lines that intersect the border (`geo:sfIntersects`: cross or touch it) (2) or lie outside the state (2) | 4 |

## What was compared, and the result

| Check | Result |
|---|---|
| IRI pattern (`waterbody/{fid}`, `drainage/{fid}`, geometry IRIs) | 50/50 |
| `wbo:ibgeFeatureId` equals the `gml:id` suffix | 50/50 |
| `rdfs:label`@pt and `edgv:nome` equal the IBGE `nome`; no label when IBGE has none | 50/50 |
| Every attribute mapped as `scripts/04_to_rdf.py` says (code lists, Sim/Não as booleans, "Desconhecido" gives no triple; no sampled line has a mean width in the source, so that attribute was not tested) | 50/50 |
| Geometry: same type and vertex count; Hausdorff distance 2.2e-8 to 7.1e-8 degrees (the largest possible from rounding to 7 decimals); lat/lon order with the EPSG:4674 CRS IRI | 50/50 |
| Location (`sfWithin` / `sfIntersects` / none) recomputed from the live geometry | 49/50 (see below) |

## The one difference: drainage lines along the state border

Drainage line 15890718 (Rio Verde Pequeno) runs along the Minas Gerais–Bahia border. With the IBGE
geometry (8 decimals) it lies within the state; after rounding to 7 decimals one vertex falls about
5e-9 degrees outside, so the published geometry, and the triple computed from it, say
`geo:sfIntersects`.

The same test over the whole dataset, with the unrounded source geometry, agrees for all 1,607 water
bodies and differs for 97 of the 6,837 drainage lines (1.4%). All 97 lie within 1e-6 degrees (about
0.1 m) of the state boundary: they are rivers that form the border. The pipeline keeps the test on
the published geometry, so that anyone repeating it with our data and the IBGE boundary gets the same
triples (see `docs/decisoes-ontologias.md`, section 11.6).

## Wikidata links

10 random water features with `skos:closeMatch` were compared with the live Wikidata entity
(`Special:EntityData/{QID}.json`): 10/10 pass. In every case the name matches (some Wikidata labels are only in
English, such as "Alegre River" for Rio Alegre), the GeoNames ID
(P1566) is the one in our data, the classes (P31) equal the recorded `wbo:wikidataClass` values, there
is no redirect, and the Wikidata coordinate (P625) lies 0 to 2.3 km from the feature's geometry.

| Feature | Wikidata | Label | GeoNames | Distance |
|---|---|---|---|---|
| wf:228133 | Q22045952 | Lagoa Central | 3466466 | 2.26 km |
| wf:231840 | Q4783740 | Rio Araguari | 3471829 | 0.22 km |
| wf:d9413277 | Q7921055 | Rio Verde | 3445269 | 0.35 km |
| wf:d10502816 | Q4714390 | Rio Alegre | 3472647 | 0.28 km |
| wf:215407 | Q2598070 | Rio Paraopeba | 3455044 | 0.67 km |
| wf:210330 | Q22042057 | Lagoa Grande | 3462195 | 0.00 km |
| wf:d11269523 | Q5194751 | Rio Curimataí | 3464978 | 0.61 km |
| wf:211674 | Q22034863 | Lagoa Santa Rosa | 3449807 | 0.11 km |
| wf:d10665322 | Q4946547 | Rio Borrachudo | 3469155 | 0.08 km |
| wf:d10544354 | Q7923115 | Rio Veríssimo | 3445219 | 0.13 km |

## Source quirks the RDF keeps on purpose

The RDF repeats what IBGE says, also where it looks doubtful. Lagoa dos Ingleses (204034) is typed
`Laguna` by IBGE, although Wikidata and GeoNames say it is a reservoir; a SHACL warning reports this.
Lagoa da Tiririca (227789) is typed `Rio`; no SHACL rule reports it, because it has no Wikidata or
GeoNames link to compare with.

## Release 0.5.7: every drainage line against the IBGE download

The check above was made for release 0.5.6. Release 0.5.7 adds drainage lines (6,837 to 25,004), so all of
them were compared, on 2026-12-19, with the WFS answer in `data/raw/` (downloaded 2026-12-04, not the live
service), by a script that shares no code with the pipeline:

| Check | Result |
|---|---|
| Same vertices in the same order, within rounding to 7 decimals | 25,004/25,004 |
| Name equal to the IBGE `nome` | 24,957/25,004; the other 47 are " Rio Mogi Guaçu", written without the leading space |
| Each line belongs to exactly one water feature | 25,004/25,004 |

## Release 0.5.9: every vertex, digit by digit

Up to release 0.5.8 the coordinates were written with 7 decimals and the geometry of a water feature was a
simplified version of its parts. Release 0.5.9 writes the 8 decimals IBGE publishes and every vertex. On
2026-12-29 `scripts/13_check_geometry.py` compared the text of the coordinates with the IBGE files in
`data/raw/`, as decimal numbers, so without floating point:

| Check | Result |
|---|---|
| Water bodies: same vertices, same order, same digits | 1,607/1,607 (224,322 vertices) |
| Drainage lines: same vertices, same order, same digits | 25,004/25,004 (695,305 vertices) |
| Water features: their parts, unchanged | 3,639/3,639 |

The same script reports a difference in every geometry of release 0.5.8. The location is now computed from the
IBGE coordinates, so the difference described above for the lines along the border no longer exists: 284 drainage
lines along the border, and 55 water features made of them, have another relation than in 0.5.8; no water body has.

## Release 0.7.0: streams and state boundary

Checked on 2026-12-31, from the published files:

| Check | Result |
|---|---|
| Streams, lines: same vertices, same order, same digits as IBGE (`scripts/13_check_geometry.py`) | 38,947/38,947 (1,295,492 vertices) |
| Whole streams: their lines, unchanged | 14,911/14,911 |
| State boundary: same vertices as IBGE | 32,829/32,829 |
| Relation of 1,800 stream lines to the state and to the municipalities, recomputed in another way (DE-9IM matrix, and what is left of the line without the municipality), with the boundaries read from the published RDF | 1,800/1,800 |
| Relation of each whole stream follows from its lines | 14,911/14,911 |
| Municipalities with water in the data | 853/853 (812 without the streams) |

## Release 0.6.0: municipalities

The 853 municipalities and the relations of the water to them were checked on 2026-12-29:

| Check | Result |
|---|---|
| Boundaries: same vertices, same order, same digits as IBGE (`scripts/13_check_geometry.py`) | 853/853 (804,702 vertices) |
| Union of the municipalities = the IBGE state boundary | yes |
| Relation of 250 water bodies and 900 drainage lines, recomputed in another way (DE-9IM matrix, and what is left of the geometry without the municipality) | 1,150/1,150 |
| Wikidata item: type "municipality of Brazil" and the same IBGE code | 853/853 |
| The eleven queries in Apache Jena Fuseki 6.4.0 and in rdflib | same results (query 05 shows any one name as an example, so that name can differ) |
