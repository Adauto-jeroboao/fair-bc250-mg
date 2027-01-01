# Term mapping: ET-EDGV hydrography → ontology → external vocabularies

*This page lists the terms of the two ontologies, `ontology/edgv-hidrografia.ttl` and `ontology/wbmg.ttl` (state of 2026-12-29).*

**Sources.** ANEXOS = ET-EDGV 3.0, 1ª Parte, Anexos (CONCAR, 2017); ADGV 3.0 = ET-ADGV 3.0 (DSG, 2018); ADGV 2.1.3 = ET-ADGV 2.1.3 (DSG, 2011). Pages are PDF pages.

**Match symbols.** ≡ `owl:equivalentClass` · ⊑ `rdfs:subClassOf` (the external class is broader and its axioms apply) · = `skos:exactMatch` · ≈ `skos:closeMatch` · ↑ `skos:broadMatch` (the external concept is broader) · see `rdfs:seeAlso`.

**Prefixes.** `edgv:` ET-EDGV 3.0 layer; `edgv213:` ET-EDGV 2.1.3 terms; `tmd:`, `reg:`, `jur:`, `aux:`, `ttd:` its code lists; `wbo:` application ontology. External: envo = ENVO, gn = GeoNames, wd = Wikidata, inspire / hp / origin = INSPIRE Hydrography feature concepts and code lists, topo = IGN France topographic ontology, whow = WHOW Hydrography, hyf = OGC HY_Features. Why these vocabularies: `docs/decisoes-ontologias.md`.

## 1. Classes

ET-EDGV 3.0 classes encoded in `ontology/edgv-hidrografia.ttl` ("é um tipo de" = `rdfs:subClassOf`), the application class that corresponds to each, and external equivalents. Massa_Dagua, Trecho_Drenagem, Municipio and Unidade_Federacao are in the data; the others are encoded because the data or the rules refer to them.

| ET-EDGV 3.0 class | No. | Is a kind of | Source | Application class | ENVO | GeoNames | Wikidata | INSPIRE | IGN topo | WHOW | HY_Features |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `edgv:Barragem`<br>Barragem | 1.3.3 | `geo:Feature` | ANEXOS 1.3.3, PDF p.19; ADGV 3.0 PDF p.45 | - |  | ≈ [gn:S.DAM](https://www.geonames.org/ontology#S.DAM) | ≈ [wd:Q12323](http://www.wikidata.org/entity/Q12323) | ≈ [inspire:DamOrWeir](http://inspire.ec.europa.eu/featureconcept/DamOrWeir) |  |  |  |
| `edgv:Canal`<br>Canal | 1.3.4 | `edgv:Canal_Vala` | ANEXOS 1.3.4, PDF p.19 | - |  | ≈ [gn:H.CNL](https://www.geonames.org/ontology#H.CNL) | ≈ [wd:Q12284](http://www.wikidata.org/entity/Q12284) | ↑ [inspire:Watercourse](http://inspire.ec.europa.eu/featureconcept/Watercourse) |  |  |  |
| `edgv:Canal_Vala`<br>Canal ou vala | 1.3.5 | `edgv:Alteracao_Fisiografica_Antropica` | ANEXOS 1.3.5, PDF p.20 | - |  |  |  | ↑ [inspire:Watercourse](http://inspire.ec.europa.eu/featureconcept/Watercourse) |  |  |  |
| `edgv:Ilha`<br>Ilha | 1.3.11 | `edgv:Elemento_Fisiografico_Natural` | ANEXOS 1.3.11, PDF p.22 | - | ↑ [envo:00000098](http://purl.obolibrary.org/obo/ENVO_00000098) | ≈ [gn:T.ISL](https://www.geonames.org/ontology#T.ISL) | = [wd:Q23442](http://www.wikidata.org/entity/Q23442), ↓ [wd:Q162602](http://www.wikidata.org/entity/Q162602) |  |  |  |  |
| `edgv:Area_Politico_Administrativa`<br>Área político-administrativa | 1.4.7 | `geo:Feature` | ANEXOS 1.4.7, PDF p.31 | - |  |  |  |  |  |  |  |
| `edgv:Municipio`<br>Município | 1.4.14 | `edgv:Area_Politico_Administrativa` | ANEXOS 1.4.14, PDF p.34; ADGV 2.1.3 PDF p.194 | - |  | ≈ [gn:A.ADM2](https://www.geonames.org/ontology#A.ADM2) | = [wd:Q3184121](http://www.wikidata.org/entity/Q3184121) |  |  |  |  |
| `edgv:Unidade_Federacao`<br>Unidade da federação | 1.4.21 | `edgv:Area_Politico_Administrativa` | ANEXOS 1.4.21, PDF p.37 | - |  | ≈ [gn:A.ADM1](https://www.geonames.org/ontology#A.ADM1) | = [wd:Q485258](http://www.wikidata.org/entity/Q485258) |  |  |  |  |
| `edgv:Massa_Dagua`<br>Massa d'água | 1.3.12 | `geo:Feature` | ANEXOS 1.3.12, PDF p.22-23; ADGV 3.0 1.3.12, PDF p.52 | ≡ `wbo:WaterBody` | ⊑ [envo:00000063](http://purl.obolibrary.org/obo/ENVO_00000063) |  | ≈ [wd:Q15324](http://www.wikidata.org/entity/Q15324) |  | ≈ [topo:SurfaceDEau](http://data.ign.fr/def/topo#SurfaceDEau) | ≈ [whow:WaterBody](https://w3id.org/whow/onto/hydrography/WaterBody) | ≈ [hyf:HY_WaterBody](https://www.opengis.net/def/schema/hy_features/hyf/HY_WaterBody) |
| `edgv:Trecho_Drenagem`<br>Trecho de drenagem | 1.3.19 | `geo:Feature` | ANEXOS 1.3.19, PDF p.26-27; ADGV 3.0 1.3.19, PDF p.58-60 | - |  |  |  | ≈ [inspire:WatercourseLink](http://inspire.ec.europa.eu/featureconcept/WatercourseLink) |  |  |  |
| `edgv:Vala`<br>Vala | 1.3.20 | `edgv:Canal_Vala` | ANEXOS 1.3.20, PDF p.27 | - | ≈ [envo:00000037](http://purl.obolibrary.org/obo/ENVO_00000037) | ≈ [gn:H.DTCH](https://www.geonames.org/ontology#H.DTCH) | ≈ [wd:Q2048319](http://www.wikidata.org/entity/Q2048319) |  |  |  |  |
| `edgv:Alteracao_Fisiografica_Antropica`<br>Alteração fisiográfica antrópica | 1.6.1 | `edgv:Elemento_Fisiografico` | ANEXOS 1.6.1, PDF p.47 | - |  |  | ≈ [wd:Q12529452](http://www.wikidata.org/entity/Q12529452) | ≈ [inspire:AnthropogenicGeomorphologicFeature](http://inspire.ec.europa.eu/featureconcept/AnthropogenicGeomorphologicFeature) |  |  |  |
| `edgv:Elemento_Fisiografico`<br>Elemento fisiográfico | 1.6.9 | `geo:Feature` | ANEXOS 1.6.9, PDF p.49-50 | - | ≈ [envo:01001886](http://purl.obolibrary.org/obo/ENVO_01001886) |  | ≈ [wd:Q271669](http://www.wikidata.org/entity/Q271669) |  |  |  |  |
| `edgv:Elemento_Fisiografico_Natural`<br>Elemento fisiográfico natural | 1.6.10 | `edgv:Elemento_Fisiografico` | ANEXOS 1.6.10, PDF p.50 | - |  |  |  | ≈ [inspire:NaturalGeomorphologicFeature](http://inspire.ec.europa.eu/featureconcept/NaturalGeomorphologicFeature) |  |  |  |

## 2. Attributes

Attributes of Massa_Dagua and Trecho_Drenagem. Multiplicity as in the ET-EDGV attribute tables (encoded as OWL cardinality restrictions). Auxiliar (Sim / Não / Desconhecido) becomes `xsd:boolean`; Desconhecido is left out (open world).

| Attribute | Label (pt) | Class | Multiplicity | Range / code list | Source | External |
|---|---|---|---|---|---|---|
| `edgv:artificial` | artificial | `edgv:Massa_Dagua` | 1 | `xsd:boolean` | ANEXOS PDF p.23; new in 3.0 | see [inspire-codelist:OriginValue](http://inspire.ec.europa.eu/codelist/OriginValue), see [topo:artif](http://data.ign.fr/def/topo#artif) |
| `edgv:contemTrechoDrenagem` | contém trecho de drenagem | `edgv:Massa_Dagua` | - | `edgv:Trecho_Drenagem` | ADGV 3.0 PDF p.52 and p.58 | ⊑ `geo:sfIntersects` |
| `edgv:dentroDeMassaDagua` | dentro de massa d'água | - | - | - | ADGV 3.0 PDF p.58 | ⊑ `geo:sfIntersects` |
| `edgv:dominialidade` | dominialidade | `edgv:Massa_Dagua` | 0..1 | `edgv:Jurisdicao` | ANEXOS PDF p.23, domain section 3.29 |  |
| `edgv:encoberto` | encoberto | `edgv:Trecho_Drenagem` | 1 | `xsd:boolean` | ANEXOS PDF p.27 | see [inspire-codelist:VerticalPositionValue/underground](http://inspire.ec.europa.eu/codelist/VerticalPositionValue/underground), see [wd:Q108263503](http://www.wikidata.org/entity/Q108263503) |
| `edgv:geometriaAproximada` | geometria aproximada | `edgv:Massa_Dagua`, `edgv:Trecho_Drenagem` | 1, 1 | `xsd:boolean` | ANEXOS PDF p.23 and p.27 | see `geo:hasSpatialAccuracy`, see [topo:precPlani](http://data.ign.fr/def/topo#precPlani) |
| `edgv:sigla` | sigla | `edgv:Unidade_Federacao` | 1 | `xsd:string` | ANEXOS PDF p.37, domain section 3.51 |  |
| `edgv:geocodigo` | geocódigo | `edgv:Municipio`, `edgv:Unidade_Federacao` | 1, 1 | `xsd:string` | ANEXOS PDF p.34 and p.37 | see [wd:P1585](http://www.wikidata.org/entity/P1585) |
| `edgv:larguraMedia` | largura média | `edgv:Trecho_Drenagem` | 0..1 | `xsd:decimal` | ANEXOS PDF p.27 | see [wd:P2049](http://www.wikidata.org/entity/P2049), see `qudt-qk:Width`, see `pato:0000921` |
| `edgv:navegavel` | navegável | `edgv:Trecho_Drenagem` | 1 | `xsd:boolean` | ANEXOS PDF p.27, domain section 3.4 | see [wd:Q140596704](http://www.wikidata.org/entity/Q140596704) |
| `edgv:nome` | nome | `edgv:Massa_Dagua`, `edgv:Trecho_Drenagem` | 0..1, 0..1 | `xsd:string` | ANEXOS PDF p.23 and p.27 | see [gn:name](https://www.geonames.org/ontology#name), see `https://schema.org/name` |
| `edgv:possuiTrechoDrenagem` | possui trecho de drenagem | `edgv:Massa_Dagua` | 1 | `xsd:boolean` | ANEXOS PDF p.23; new in 3.0 |  |
| `edgv:regime` | regime | `edgv:Massa_Dagua`, `edgv:Trecho_Drenagem` | 1, 1 | `edgv:Regime` | ANEXOS PDF p.23 and p.27, domain section 3.47 | see [inspire-codelist:HydrologicalPersistenceValue](http://inspire.ec.europa.eu/codelist/HydrologicalPersistenceValue), see [topo:regime](http://data.ign.fr/def/topo#regime) |
| `edgv:salgada` | salgada | `edgv:Massa_Dagua` | 1 | `xsd:boolean` | ANEXOS PDF p.23 | see [inspire-codelist:WaterSalinityValue/salineWater](http://inspire.ec.europa.eu/codelist/WaterSalinityValue/salineWater), see [envo:00002010](http://purl.obolibrary.org/obo/ENVO_00002010), see [wd:Q496805](http://www.wikidata.org/entity/Q496805) |
| `edgv:tipoMassaDagua` | tipo de massa d'água | `edgv:Massa_Dagua` | 1 | `edgv:Tipo_Massa_Dagua` | ANEXOS PDF p.23, domain section 3.113 |  |
| `edgv:tipoTrechoDrenagem` | tipo de trecho de drenagem | `edgv:Trecho_Drenagem` | 1 | `edgv:Tipo_Trecho_Drenagem` | ANEXOS PDF p.27, domain section 3.141 |  |

## 3. Tipo_Massa_Dagua (code list 3.113) and the classes it defines

Each value defines an application class: `wbo:Lake ≡ wbo:WaterBody ⊓ ∃edgv:tipoMassaDagua.{tmd:LagoOuLagoa}`. A reasoner classifies every polygon from its ET-EDGV value (checked with HermiT, `docs/reasoner-check.txt`). The external columns list the mappings of that class.

| Code value | IBGE value in the WFS | Defines | ENVO | GeoNames | Wikidata | INSPIRE | IGN topo | WHOW | HY_Features |
|---|---|---|---|---|---|---|---|---|---|
| `tmd:Baia`<br>Baia | "Baía" | `wbo:Bay` | ⊑ [envo:00000032](http://purl.obolibrary.org/obo/ENVO_00000032) | ≈ [gn:H.BAY](https://www.geonames.org/ontology#H.BAY) | ≈ [wd:Q39594](http://www.wikidata.org/entity/Q39594) |  |  |  |  |
| `tmd:Desconhecido`<br>Desconhecido | not written (= unknown) | - |  |  |  |  |  |  |  |
| `tmd:Enseada`<br>Enseada | "Enseada" | `wbo:Inlet` |  | ≈ [gn:H.BGHT](https://www.geonames.org/ontology#H.BGHT) | ≈ [wd:Q17018380](http://www.wikidata.org/entity/Q17018380), ≈ [wd:Q31615](http://www.wikidata.org/entity/Q31615), ↑ [wd:Q39594](http://www.wikidata.org/entity/Q39594) |  |  |  |  |
| `tmd:LagoOuLagoa`<br>Lago ou lagoa | "Lago/Lagoa" | `wbo:Lake` | ⊑ [envo:00000020](http://purl.obolibrary.org/obo/ENVO_00000020) | ≈ [gn:H.LK](https://www.geonames.org/ontology#H.LK), ≈ [gn:H.PND](https://www.geonames.org/ontology#H.PND) | ≈ [wd:Q23397](http://www.wikidata.org/entity/Q23397) | ↑ [inspire:StandingWater](http://inspire.ec.europa.eu/featureconcept/StandingWater) |  | ≈ [whow:LakeWaterBody](https://w3id.org/whow/onto/hydrography/LakeWaterBody) | ≈ [hyf:HY_Lake](https://www.opengis.net/def/schema/hy_features/hyf/HY_Lake) |
| `tmd:Laguna`<br>Laguna | "Laguna" | `wbo:Lagoon` | ⊑ [envo:00000038](http://purl.obolibrary.org/obo/ENVO_00000038) | ≈ [gn:H.LGN](https://www.geonames.org/ontology#H.LGN) | ≈ [wd:Q187223](http://www.wikidata.org/entity/Q187223) | ↑ [inspire:StandingWater](http://inspire.ec.europa.eu/featureconcept/StandingWater) |  |  |  |
| `tmd:MeandroAbandonado`<br>Meandro abandonado | "Meandro abandonado" | `wbo:AbandonedMeander` | ⊑ [envo:00000202](http://purl.obolibrary.org/obo/ENVO_00000202) | ≈ [gn:H.LKO](https://www.geonames.org/ontology#H.LKO) | ≈ [wd:Q209333](http://www.wikidata.org/entity/Q209333) | ↑ [inspire:StandingWater](http://inspire.ec.europa.eu/featureconcept/StandingWater) |  |  |  |
| `tmd:Oceano`<br>Oceano | "Oceano" | `wbo:Ocean` | ≈ [envo:00000015](http://purl.obolibrary.org/obo/ENVO_00000015) | ≈ [gn:H.OCN](https://www.geonames.org/ontology#H.OCN) | = [wd:Q9430](http://www.wikidata.org/entity/Q9430) |  |  |  |  |
| `tmd:Outros`<br>Outros | "Outros" | `wbo:OtherWaterBody` |  |  |  |  |  |  |  |
| `tmd:RepresaAcude`<br>Represa/açude | "Represa/açude" | `wbo:Reservoir` | ⊑ [envo:00000025](http://purl.obolibrary.org/obo/ENVO_00000025) | ≈ [gn:H.RSV](https://www.geonames.org/ontology#H.RSV) | ≈ [wd:Q131681](http://www.wikidata.org/entity/Q131681) | ↑ [inspire:StandingWater](http://inspire.ec.europa.eu/featureconcept/StandingWater) |  | ↑ [whow:LakeWaterBody](https://w3id.org/whow/onto/hydrography/LakeWaterBody) |  |
| `tmd:Rio`<br>Rio | "Rio" | `wbo:WideRiverStretch` | ↑ [envo:00000022](http://purl.obolibrary.org/obo/ENVO_00000022) | ≈ [gn:H.STMX](https://www.geonames.org/ontology#H.STMX) | ↑ [wd:Q4022](http://www.wikidata.org/entity/Q4022) | ↑ [inspire:Watercourse](http://inspire.ec.europa.eu/featureconcept/Watercourse) |  | ≈ [whow:RiverWaterBody](https://w3id.org/whow/onto/hydrography/RiverWaterBody) |  |

## 4. Other code lists

| Code list | Value | Label (en) | IBGE value in the WFS | External |
|---|---|---|---|---|
| Regime 3.47 | `reg:Desconhecido`<br>Desconhecido | Unknown | not written (= unknown) |  |
| Regime 3.47 | `reg:Permanente`<br>Permanente | Permanent | "Permanente" | = [hp:perennial](http://inspire.ec.europa.eu/codelist/HydrologicalPersistenceValue/perennial) |
| Regime 3.47 | `reg:PermanenteComGrandeVariacao`<br>Permanente com grande variação | Permanent with large variation | "Permanente com grande variação" | ↑ [hp:perennial](http://inspire.ec.europa.eu/codelist/HydrologicalPersistenceValue/perennial) |
| Regime 3.47 | `reg:Seco`<br>Seco | Dry | "Seco" | = [hp:ephemeral](http://inspire.ec.europa.eu/codelist/HydrologicalPersistenceValue/ephemeral) |
| Regime 3.47 | `reg:Temporario`<br>Temporário | Temporary | "Temporário" | ≈ [hp:intermittent](http://inspire.ec.europa.eu/codelist/HydrologicalPersistenceValue/intermittent) |
| Regime 3.47 | `reg:TemporarioComLeitoPermanente`<br>Temporário com leito permanente | Temporary with permanent bed | "Temporário com leito permanente" | ↑ [hp:intermittent](http://inspire.ec.europa.eu/codelist/HydrologicalPersistenceValue/intermittent) |
| Jurisdicao 3.29 | `jur:Desconhecida`<br>Desconhecida | Unknown | not written (= unknown) |  |
| Jurisdicao 3.29 | `jur:EstadualDistrital`<br>Estadual/ Distrital | State/District | "Estadual/ Distrital", "Estadual" |  |
| Jurisdicao 3.29 | `jur:Federal`<br>Federal | Federal | "Federal" |  |
| Jurisdicao 3.29 | `jur:Internacional`<br>Internacional | International | "Internacional" |  |
| Jurisdicao 3.29 | `jur:Municipal`<br>Municipal | Municipal | "Municipal" |  |
| Jurisdicao 3.29 | `jur:PropriedadeParticular`<br>Propriedade particular | Private property | "Propriedade particular" |  |
| Tipo_Trecho_Drenagem 3.141 | `ttd:CursoDagua`<br>Curso d'água | Watercourse | "Curso d'água", "Curso dágua" | ≈ [gn:H.STM](https://www.geonames.org/ontology#H.STM), ↑ [wd:Q355304](http://www.wikidata.org/entity/Q355304), ↑ [inspire:Watercourse](http://inspire.ec.europa.eu/featureconcept/Watercourse) |
| Tipo_Trecho_Drenagem 3.141 | `ttd:Pluvial`<br>Pluvial | Pluvial (storm water) | "Pluvial" |  |
| Auxiliar 3.4 | `aux:Desconhecido`<br>Desconhecido | Unknown | not written |  |
| Auxiliar 3.4 | `aux:Nao`<br>Não | No | `false` |  |
| Auxiliar 3.4 | `aux:Sim`<br>Sim | Yes | `true` |  |

## 5. Application terms with no ET-EDGV 3.0 class

ET-EDGV 3.0 has no class for a whole river or lake (2.1.3 had Curso_Dagua). These terms answer the question "where do I find a river or a lake?".

| Term | Label (pt) | Definition | ET-EDGV 2.1.3 | ENVO | GeoNames | Wikidata | INSPIRE | IGN topo | WHOW | HY_Features |
|---|---|---|---|---|---|---|---|---|---|---|
| `wbo:WaterFeature` | Feição hídrica | A lake, reservoir or river as a whole: the real-world feature that one or more BC250 water body polygons and drainage lines represent. | - |  |  |  |  |  | ⊑ [whow:WaterFeature](https://w3id.org/whow/onto/hydrography/WaterFeature) |  |
| `wbo:River` | Rio | A water feature with a river polygon (Massa_Dagua tipo Rio) among its parts, or made only of drainage lines (and river polygons), or that Wikidata and GeoNames both call a river. A drainage line inside a lake or reservoir is the flow through that lake, not a river of its own; and a feature with a polygon of unknown or 'Outros' type is left unclassified rather than called a river. | `edgv213:Curso_Dagua` (replaced by this term) | ⊑ [envo:00000022](http://purl.obolibrary.org/obo/ENVO_00000022) | ≈ [gn:H.STM](https://www.geonames.org/ontology#H.STM) | ≈ [wd:Q4022](http://www.wikidata.org/entity/Q4022) | ≈ [inspire:Watercourse](http://inspire.ec.europa.eu/featureconcept/Watercourse) |  |  |  |
| `wbo:LakeFeature` | Lago (feição) | A water feature with at least one lake or pond polygon among its parts, or that Wikidata and GeoNames both call a lake. | - | ⊑ [envo:00000020](http://purl.obolibrary.org/obo/ENVO_00000020) |  |  |  |  |  |  |
| `wbo:ReservoirFeature` | Represa (feição) | A water feature with at least one reservoir polygon among its parts, or that Wikidata and GeoNames both call a reservoir. | ≈ `edgv213:Reservatorio_Hidrico` | ⊑ [envo:00000025](http://purl.obolibrary.org/obo/ENVO_00000025) |  |  |  |  |  |  |
| `wbo:StandingWaterBody` | Massa d'água parada | A lake, reservoir, abandoned meander or lagoon: water surrounded by land, without the current of a river. | - |  |  |  | ≈ [inspire:StandingWater](http://inspire.ec.europa.eu/featureconcept/StandingWater) |  |  |  |
| `wbo:hasPart` | tem parte | Links a water feature to a polygon or drainage line that represents part of it. | - |  |  |  |  |  |  |  |
| `wbo:isPartOf` | é parte de |  | - |  |  |  |  |  |  |  |
| `wbo:impoundedBy` | represada por | Links a reservoir to the dam that holds its water. | - |  |  |  |  |  |  |  |
| `wbo:ibgeFeatureId` | identificador da feição no IBGE | The feature id (FID) of the record in the IBGE WFS layer; the basis of the IRI. | - |  |  |  |  |  |  |  |

### 5.1 Feature type from Wikidata and GeoNames

Evidence for features that IBGE left without a type (Furnas, Tres Marias). A *ByGazetteers class holds only when both sources agree; the IBGE value is never changed.

| Term | Label (pt) | Definition |
|---|---|---|
| `wbo:ExternalClassification` | Classificação externa | What Wikidata and GeoNames say a water feature is, as read on a given date: the Wikidata item matched to the feature, its classes (P31), the GeoNames record it cites and that record's feature code. |
| `wbo:externalClassification` | classificação externa | Links a water feature to what Wikidata and GeoNames say it is. |
| `wbo:wikidataItem` | item do Wikidata | The Wikidata item matched to the water feature. The feature also links to it with skos:closeMatch (not owl:sameAs: IBGE splits some reservoirs into several features, which would all become one). |
| `wbo:wikidataClass` | classe no Wikidata | A value of 'instance of' (P31) of the Wikidata item, in the revision read. |
| `wbo:geonamesFeature` | registro GeoNames | The GeoNames record that the Wikidata item cites (P1566). |
| `wbo:geonamesFeatureCode` | código de feição GeoNames | The feature code of that GeoNames record. |
| `wbo:ReservoirByGazetteers` | Represa segundo Wikidata e GeoNames | Wikidata says reservoir (Q131681) and GeoNames says reservoir (H.RSV) or intermittent reservoir (H.RSVI). |
| `wbo:LakeByGazetteers` | Lago segundo Wikidata e GeoNames | Wikidata says lake (Q23397) and GeoNames says lake (H.LK), intermittent lake (H.LKI) or lakes (H.LKS). |
| `wbo:RiverByGazetteers` | Rio segundo Wikidata e GeoNames | Wikidata says river (Q4022) and GeoNames says stream (H.STM) or intermittent stream (H.STMI). |

## 6. ET-EDGV 2.1.3 terms and their 3.0 replacements

Version 3.0 is normative (BC250 2025 follows it). The 2.1.3 terms that were merged, renamed or dropped are kept as `owl:deprecated` in the `edgv213:` namespace, each with its replacement (`dct:isReplacedBy`) and, where possible, an axiom that maps old data to the new classes.

| 2.1.3 term | No. | Replaced by | What changed | Source |
|---|---|---|---|---|
| `edgv213:Curso_Dagua`<br>Curso d'água (ET-EDGV 2.1.3) | 1.02 | `wbo:River` | Complex class (aggregates the stretches of one watercourse); dropped in 3.0, which keeps only Trecho_Drenagem lines and Massa_Dagua polygons. The application ontology restores the whole watercourse as wbo:River. | ADGV 2.1.3 1.02, PDF p.31 |
| `edgv213:Massa_Dagua`<br>Massa d'água (ET-EDGV 2.1.3) | 1.04 | - | 3.0 keeps the class and widens it: the 2.1.3 specialization Trecho_Massa_Dagua (rivers, canals, reservoirs, lagoons) is merged into it, and tipoMassaDagua gains Rio, Laguna and Outros. Every 2.1.3 water body is therefore a 3.0 Massa_Dagua, except canal stretches, which became the class Canal. | ADGV 2.1.3 1.04, PDF p.33 |
| `edgv213:Reservatorio_Hidrico`<br>Reservatório hídrico (ET-EDGV 2.1.3) | 1.26 | - | Recorded a reservoir's main use at maximum level (data from ANEEL); dropped in 3.0, where a reservoir is only a Massa_Dagua with tipoMassaDagua = Represa/açude. | ADGV 2.1.3 1.26, PDF p.65 |
| `edgv213:Trecho_Curso_Dagua`<br>Trecho de curso d'água (ET-EDGV 2.1.3) | 1.03 | - | Complex class; dropped in 3.0. | ADGV 2.1.3 1.03, PDF p.32 |
| `edgv213:Trecho_Massa_Dagua`<br>Trecho de massa d'água (ET-EDGV 2.1.3) | 1.05 | `edgv:Massa_Dagua`, `edgv:Canal` | Merged into Massa_Dagua in 3.0. tipoTrechoMassa Rio, Represa/Açude, Laguna and Outros became tipoMassaDagua values; Canal became the class Canal (1.3.4). | ADGV 2.1.3 1.05, PDF p.34-35 |
| `edgv213:dentroDePoligono`<br>dentro de polígono (ET-EDGV 2.1.3) | - | `edgv:dentroDeMassaDagua` | A Trecho_Drenagem flag in 2.1.3 (Sim inside a polygon); dropped in 3.0. Replaced here by the explicit relation dentroDeMassaDagua, which also says which polygon. | ADGV 2.1.3 PDF p.39 |
| `edgv213:salinidade`<br>salinidade (ET-EDGV 2.1.3) | - | `edgv:salgada` | Values Doce / Salgada / Desconhecida became the boolean attribute salgada (Não / Sim / Desconhecido). | ADGV 2.1.3 PDF p.33-34 |
| `edgv213:tipoTrechoMassa`<br>tipo de trecho de massa d'água (ET-EDGV 2.1.3) | - | `edgv:tipoMassaDagua` | Values Rio, Represa/Açude, Laguna, Outros → tipoMassaDagua; value Canal → class edgv:Canal. | ADGV 2.1.3 PDF p.34 |
