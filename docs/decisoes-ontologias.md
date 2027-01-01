# Escolha de ontologias e vocabulários: processo de decisão

**Projeto:** FAIRificação da camada de massas d'água da BC250 2025 (IBGE) para Minas Gerais
**Autor:** Felipe Torres Schowantz (orientação: coordenador do projeto)
**Origem:** extensão do projeto da disciplina FAIR Data, Universidade de Twente
**Versão do documento:** dezembro de 2026, correspondendo à ontologia `wbmg` 0.7.0 e à camada `edgv` 0.4.0
(localização em Minas Gerais calculada por feição, seção 11.6; rios completos no estado, seção 11.7; coordenadas com as 8 casas do IBGE, seção 11.6; municípios, seção 11.8). As versões publicadas estão arquivadas no Zenodo, DOI
[10.5281/zenodo.25374962](https://doi.org/10.5281/zenodo.25374962) (todas as versões; a última publicada
é a 0.5.9, [10.5281/zenodo.25746703](https://doi.org/10.5281/zenodo.25746703)).

Este documento registra quais ontologias e vocabulários existentes foram avaliados, com que
critérios, quais foram adotados e por quê. Registra também a decisão sobre as versões da ET-EDGV.
A tabela termo a termo está em `docs/term-mapping.md` (termos das duas ontologias); as
consultas que mostram o resultado estão em `docs/sparql-queries.md`.

---

## 1. Pergunta de partida

O dado de origem é a camada `CCAR:BC250_2025_hid_massa_dagua_a`, publicada pelo IBGE como WFS/GML
e estruturada pela ET-EDGV 3.0. A ET-EDGV é uma especificação em diagramas OMT-G e tabelas em PDF;
não existe versão legível por máquina. Para tornar os dados interoperáveis (FAIR I1–I3, R1.3), era
preciso decidir:

1. se já havia um modelo semântico para a hidrografia da ET-EDGV que pudesse ser reutilizado;
2. quais vocabulários externos usar para que os conceitos sejam reconhecidos fora do Brasil;
3. como tratar as diferentes versões da ET-EDGV;
4. qual das opções é a mais adequada do ponto de vista cartográfico.

O problema prático que orientou as escolhas foi a consulta "onde encontro um lago ou um rio?".
Na ET-EDGV, o tipo de uma massa d'água não é uma classe, e sim o valor do atributo `tipoMassaDagua`;
e um rio aparece em duas classes, `Massa_Dagua` (polígono, onde o rio é largo) e `Trecho_Drenagem`
(linhas). O modelo precisava permitir perguntar diretamente por "rios" e "lagos".

## 2. Existe um modelo pronto? Não.

Busca feita em duas rodadas (29/10/2026 e 04/12/2026), em repositórios (GitHub, LOV, BioPortal/OLS),
literatura e sites das instituições:

- O IBGE publica a BC250 apenas como dado SIG (WFS, GML, shapefile) com metadados ISO 19115, sem RDF,
  ontologia ou endpoint SPARQL.
- Não foi encontrada nenhuma versão OWL ou SKOS da hidrografia da ET-EDGV.
- O trabalho mais próximo é a ontologia OWL da EDGV feita na UFPR (Souza e Camboim, 2026), que cobre
  apenas a categoria *Edificações* e cita a hidrografia como trabalho futuro. Conferida em 18/12/2026,
  ela não pode ser reutilizada nem alinhada formalmente: o IRI é o padrão do Protégé (não resolve),
  as listas de valores viram subclasses aninhadas, não há geometria, "Desconhecido", multiplicidades
  da norma nem licença. Foi feita como gabarito para testar alinhamento EDGV × OpenStreetMap com
  modelos de linguagem. É citada como trabalho relacionado; o próprio artigo afirma que não existe
  ontologia oficial da EDGV legível por máquina.
- A DSG publica a sua implementação da EDGV 3.0 em JSON (`master_file_300.json`, repositório
  `dsgoficial/modelagens`, versão 1.1.7, licença Apache-2.0): 174 classes em 19 categorias, 147 listas
  de valores com código e rótulo, atributos com tipo e multiplicidade, e a geometria de cada classe.
  Os atributos da Massa_Dagua batem exatamente com os da camada da BC250. Faltam definições (vêm como
  "-"), páginas da norma e a hierarquia "é um tipo de"; e há diferenças em relação à norma (por
  exemplo, `dominialidade` 1..1 na DSG e 0..1 na norma). É a melhor fonte para gerar a estrutura das
  demais categorias; a norma continua sendo a autoridade para definições e multiplicidades.
- Machado (2020, tese UFPR) alinhou a ET-EDGV 3.0 às etiquetas do OpenStreetMap; os quadros estão
  publicados como imagens, não como dados.

**Decisão 1:** construir uma camada própria que codifica a própria ET-EDGV em OWL + SKOS
(`ontology/edgv-hidrografia.ttl`), fiel ao texto da especificação, e uma ontologia de aplicação
separada (`ontology/wbmg.ttl`) que responde às perguntas dos usuários. Os vocabulários externos
entram por mapeamentos, não substituindo os termos da ET-EDGV.

A separação em duas camadas foi escolhida para que a codificação da norma não seja "contaminada"
por decisões nossas: quem quiser só a ET-EDGV legível por máquina usa a primeira camada; as
classes como `wbo:Lake` e `wbo:River`, que são interpretação nossa, ficam na segunda.

## 3. Critérios de avaliação

Cada candidato foi avaliado em seis critérios, com nota 0, 1 ou 2:

| Critério | O que se verificou | 0 | 1 | 2 |
|---|---|---|---|---|
| C1 Tipos | Cobre os tipos de `Tipo_Massa_Dagua` presentes nos dados (lago, represa, rio, meandro abandonado, laguna) | nenhum ou só classes genéricas | parte | quase todos |
| C2 Atributos | Tem equivalentes para os atributos (regime, artificial) | não | parcial | sim, como lista de códigos |
| C3 Cartografia | Foi feito por agência de mapeamento ou infraestrutura de dados espaciais, para dados topográficos | não | uso cartográfico indireto | sim |
| C4 Disponível | Os IRIs resolvem e o vocabulário é mantido | namespace morto | resolve, sem manutenção recente | resolve e é mantido |
| C5 Licença | Licença aberta declarada | nenhuma ou restritiva | não verificada | aberta |
| C6 Reuso seguro | Pode ser ligado sem trazer axiomas que contradigam o modelo | importação traria conflitos | exige cuidado | SKOS ou classes compatíveis |

Os critérios C3 e C1/C2 respondem diretamente a duas perguntas do projeto (o melhor vocabulário para
cartografia; os conceitos da ET-EDGV). C4 e C5 vêm dos princípios FAIR (identificadores persistentes,
licença clara). C6 evita um problema conhecido: importar uma ontologia traz todos os seus axiomas, e
alguns contradizem o nosso modelo (exemplos na seção 6).

## 4. Candidatos avaliados

**Primeira rodada (29/10/2026), vocabulários de base:** GeoSPARQL 1.1, PROV-O, SKOS, ENVO,
OGC HY_Features, WHOW Hydrography, HyFO (Brodaric, Hahmann e Gruninger, 2019) e a ontologia EDGV da
UFPR. Desta rodada saíram as escolhas de infraestrutura (GeoSPARQL para geometria, PROV-O para
proveniência, SKOS para listas de códigos) e os primeiros alinhamentos.

**Segunda rodada (04/12/2026):** 15 candidatos com foco em
cartografia e nos tipos da ET-EDGV. Cada IRI foi testado ao vivo; o que não foi possível verificar
está marcado como "não verificado".

| # | Candidato | O que é | Forma | Situação em 04/12/2026 |
|---|---|---|---|---|
| A | INSPIRE Hydrography | Especificação da infraestrutura de dados espaciais da UE | SKOS (feature concepts e code lists) | Registro transferido em 07/2026 para o EU Vocabularies; IRIs antigos redirecionam |
| B | IGN France `topo` | Ontologia da base topográfica da agência de mapeamento francesa | OWL | Resolve; versão 1.1 de 2019 |
| C | GeoNames | Gazetteer mundial, códigos de feição | OWL + SKOS (códigos são `skos:Concept`) | Resolve; v3.3, 2023 |
| D | Wikidata | Grafo de conhecimento aberto | RDF, não é ontologia | Resolve |
| E | schema.org | Vocabulário para a web | RDFS | Resolve |
| F | SWEET (realmHydroBody) | Ontologia de ciências da Terra (ESIP) | OWL | Resolve; última versão 2022 |
| G | USGS The National Map | Ontologias topográficas dos EUA | OWL em zip | Sem namespace resolvível; namespaces antigos mortos |
| H | Ordnance Survey Hydrology | Ontologia da agência de mapeamento britânica | OWL-DL | Só no Wayback Machine; OS Linked Data foi descontinuado |
| I | hydrOntology | Ontologia a partir dos catálogos do IGN da Espanha | OWL | Arquivo acessível, namespace morto (falha de DNS) |
| J | HyFO em OWL (SAWGraph, Geoconnex) | Adaptações OWL do HyFO | OWL | Dois namespaces divergentes, nenhum resolve para a ontologia |
| K | OSM, LinkedGeoData, OSMonto | Vocabulários do OpenStreetMap | Etiquetas; OWL antigo | Etiquetas sem IRIs estáveis; LinkedGeoData fora do ar |
| L | Trabalhos brasileiros (UFPR) | EDGV em OWL; alinhamento ET-EDGV ↔ OSM | OWL (só Edificações); imagens | Hidrografia não coberta |
| M | TOP10NL (Kadaster, Holanda) | Modelo topográfico nacional | OWL + SHACL | Resolve; listas de valores não resolvem |
| N | AGROVOC (FAO) | Tesauro agrícola com rótulos em português | SKOS | Resolve |
| O | GEMET; DGIWG DFDD / NSG | Tesauro ambiental europeu; dicionário de feições militar | - | Nenhum RDF verificável encontrado |

Além desses, ENVO, WHOW e HY_Features (primeira rodada) foram reavaliados com os mesmos critérios.

## 5. Matriz de pontuação

Notas atribuídas pela equipe a partir do que foi verificado em cada fonte (seção 4 e seção 9).
A soma serve para ordenar; a decisão final considera também o papel de cada vocabulário (seção 6).

| Candidato | C1 Tipos | C2 Atributos | C3 Cartografia | C4 Disponível | C5 Licença | C6 Reuso seguro | Total | Decisão |
|---|---|---|---|---|---|---|---|---|
| INSPIRE Hydrography | 1 | 2 | 2 | 2 | 1 | 2 | **10** | Adotado (atributos, classes gerais) |
| GeoNames | 2 | 1 | 1 | 2 | 2 | 2 | **10** | Adotado (tipos) |
| IGN France `topo` | 1 | 2 | 2 | 1 | 2 | 1 | **9** | Adotado (classe Massa_Dagua, atributos) |
| Wikidata | 2 | 1 | 0 | 2 | 2 | 2 | **9** | Adotado (tipos, rótulos em português) |
| ENVO | 2 | 0 | 0 | 2 | 2 | 1 | **7** | Mantido (superclasses semânticas) |
| HY_Features (OGC) | 1 | 0 | 1 | 2 | 1 | 2 | **7** | Mantido (alinhamento hidrológico) |
| WHOW Hydrography | 1 | 0 | 1 | 2 | 1 | 2 | **7** | Mantido (alinhamento hidrológico) |
| OS Hydrology | 2 | 1 | 2 | 0 | 0 | 1 | 6 | Só citado |
| hydrOntology | 2 | 1 | 2 | 0 | 0 | 1 | 6 | Só citado |
| USGS | 1 | 1 | 2 | 0 | 2 | 0 | 6 | Só citado |
| AGROVOC | 1 | 0 | 0 | 2 | 1 | 2 | 6 | Não usado |
| SWEET | 1 | 0 | 0 | 2 | 2 | 0 | 5 | Rejeitado |
| OSM / LinkedGeoData | 2 | 1 | 1 | 0 | 1 | 0 | 5 | Rejeitado (citado via Machado 2020) |
| TOP10NL | 0 | 0 | 2 | 1 | 1 | 1 | 5 | Só citado (precedente) |
| schema.org | 1 | 0 | 0 | 2 | 1 | 0 | 4 | Rejeitado |
| HyFO em OWL | 0 | 0 | 0 | 0 | 1 | 1 | 2 | Rejeitado (o artigo de 2019 é a base conceitual) |
| GEMET, DGIWG | 0 | 0 | 1 | 0 | 1 | 0 | 2 | Rejeitado |

Notas "1" em C5 indicam licença não verificada nesta busca (INSPIRE, HY_Features, WHOW, AGROVOC,
schema.org), não licença restritiva.

## 6. Decisões e justificativas

### 6.1 Ligar por mapeamentos SKOS, sem importar

**Decisão 2:** nenhuma ontologia externa é importada (`owl:imports`). As ligações são mapeamentos
SKOS (`exactMatch`, `closeMatch`, `broadMatch`). As exceções são deliberadas e poucas:
`rdfs:subClassOf` para classes do ENVO e `wbo:WaterFeature ⊑ whow:WaterFeature`, porque nesses casos
os axiomas da classe externa valem para as nossas.

Motivo: importar traz os axiomas da outra ontologia. Três exemplos concretos encontrados na avaliação:

- No **SWEET**, `River ⊑ BodyOfWater`. No nosso modelo, o polígono de rio (`wbo:WideRiverStretch`) é
  só um trecho largo, e o rio inteiro é uma feição (`wbo:River`). Importar o SWEET misturaria os dois.
- No **schema.org**, `BodyOfWater ⊑ Landform ⊑ Place`, uma hierarquia de lugares para a web que não
  corresponde à ET-EDGV.
- No **IGN `topo`**, a classe `topo:Reservoir` é um **reservatório construído (tanque, edificação)**,
  subclasse de `topo:Bati`, e não um lago de represa. Ligar `wbo:Reservoir` a ela seria um erro;
  a ligação correta é só no nível de `topo:SurfaceDEau`.

Com SKOS, a correspondência fica explícita e graduada (exata, próxima, mais ampla), sem que o
raciocinador tire conclusões erradas.

### 6.2 Papel de cada vocabulário adotado

| Para quê | Vocabulário | Como | Por quê |
|---|---|---|---|
| Atributo `regime` | INSPIRE `HydrologicalPersistenceValue` | `reg:Permanente = hp:perennial`, `reg:Temporario ≈ hp:intermittent`, `reg:Seco = hp:ephemeral` | É a lista oficial de uma infraestrutura de dados espaciais para a mesma informação. A ET-EDGV diz que "Seco" é "também conhecido como efêmero" |
| Atributo `artificial` | INSPIRE `OriginValue` (natural, manMade) e IGN `topo:artif` | `rdfs:seeAlso` com nota de correspondência | Mesmo conceito, mas booleano na ET-EDGV e lista de códigos no INSPIRE |
| Classe `Massa_Dagua` | IGN `topo:SurfaceDEau` | `skos:closeMatch` | A definição francesa ("superfície de água não marinha: canal largo, lago, rio largo...") é quase a mesma da ET-EDGV, e também vem de uma agência de mapeamento |
| Água parada | INSPIRE `StandingWater` | `broadMatch` a partir de Lake, Reservoir, AbandonedMeander, Lagoon | O INSPIRE não tem lago, represa ou laguna separados; só a classe geral |
| Tipos de massa d'água | GeoNames | `skos:closeMatch` para cada tipo (H.LK, H.PND, H.RSV, H.STMX, H.LKO, H.LGN, H.BAY) | Único vocabulário que cobre todos os tipos presentes nos dados, inclusive o trecho de rio (H.STMX) |
| Tipos e rótulos | Wikidata | `skos:closeMatch` (Q23397, Q131681, Q209333, Q187223, Q39594...) | Cobertura ampla, rótulos em português, CC0; permite ligar depois cada lago nomeado ao seu item |
| Tipos (semântica) | ENVO | `rdfs:subClassOf` (lake, reservoir, oxbow lake, lagoon, bay) | Ontologia de referência em ciências ambientais, estável e aberta; IDs conferidos no EBI OLS em 30/11/2026 |
| Hidrologia | WHOW, HY_Features | `closeMatch` / `broadMatch` | Padrões de hidrologia (Diretiva-Quadro da Água da UE e OGC). Não são cartográficos, mas são o vocabulário de quem usa os dados para gestão de recursos hídricos |
| Feição × massa d'água | HyFO (artigo de 2019) | Base conceitual de `wbo:WaterFeature` | Distingue a feição hídrica (o rio, o lago como um todo) da massa d'água que a compõe, que é exatamente o problema do rio dividido em polígonos e linhas |
| Geometria, proveniência | GeoSPARQL 1.1, PROV-O | Uso direto | Padrões W3C/OGC; sem alternativa equivalente |

### 6.3 Cuidados na direção dos mapeamentos

Durante a modelagem, três mapeamentos precisaram ser corrigidos, e a correção é parte da decisão:

- **Rio:** o polígono `Rio` da ET-EDGV não é um rio, é o trecho largo de um rio. Por isso
  `wbo:WideRiverStretch` tem `broadMatch` (e não `subClassOf`) para `envo:river` e `wd:Q4022`; quem é
  subclasse de rio é a feição `wbo:River`.
- **Baía:** a ET-EDGV 3.0 define baía como "reentrância da costa", ou seja, marinha. Uma versão
  anterior do nosso modelo dizia "baía interior"; foi corrigida.
- **Lagoa/laguna:** a ET-EDGV separa "Lago ou lagoa" de "Laguna" (costeira, separada do mar por uma
  restinga). GeoNames e Wikidata fazem a mesma separação (H.LK × H.LGN; Q23397 × Q187223), e o
  mapeamento segue isso, apesar de "lagoa" e "laguna" serem confundidas no uso comum.
  O rótulo em português de `wbo:Lagoon` é "Laguna", como na norma (a classe é definida pelo valor
  `Laguna`), e "Lago ou lagoa" é `wbo:Lake`. Nomes próprios como "Lagoa dos Patos" (uma laguna) ou
  "Lagoa dos Ingleses" (uma represa) não decidem a classe.

### 6.4 O que ficou de fora e por quê

- **OS Hydrology, hydrOntology, USGS:** feitos por agências de mapeamento e com boa cobertura de tipos,
  mas os namespaces não resolvem mais (e, no caso do OS e da hydrOntology, a licença não é aberta ou não
  está declarada). Ligar a
  IRIs mortos contraria o princípio F1/A1. São citados como trabalhos relacionados, com os endereços
  de arquivo.
- **HyFO em OWL:** existem duas versões (SAWGraph e Geoconnex) com namespaces diferentes, nenhum
  resolvendo. Citamos o artigo de 2019 em vez de IRIs instáveis.
- **SWEET, schema.org:** hierarquias incompatíveis (seção 6.1).
- **OSM:** as etiquetas (`water=lake|reservoir|oxbow|lagoon|river`) são a melhor correspondência
  conceitual com a ET-EDGV, mas não têm IRIs estáveis, e o LinkedGeoData está fora do ar.
- **AGROVOC:** tem rótulos em português, mas é um tesauro agrícola e não acrescenta nada que GeoNames
  e Wikidata não cubram.
- **TOP10NL:** precedente útil de um modelo topográfico nacional em OWL + SHACL, mas as listas de
  valores não resolvem.
- **Wikidata Q3253281 (pond):** o rótulo em inglês mudou para "artificial pond" durante a busca; por ser
  instável, não foi usado.

### 6.5 Lacunas conhecidas

Depois da seção 11.5, ficam sem equivalente externo, de propósito, só os termos para os quais nenhum
conceito publicado tem o mesmo significado: o valor Outros, os valores de Jurisdição e de Auxiliar
(Sim/Não/Desconhecido) e `possuiTrechoDrenagem`. Um mapeamento errado é pior que nenhum.

## 7. Qual é o mais adequado para cartografia

Ordenação pelo critério C3, desempatada por C4 e C5:

1. **INSPIRE Hydrography.** É a especificação oficial de uma infraestrutura de dados espaciais para dados
   hidrográficos e topográficos, com listas de códigos mantidas e resolvíveis. Tem papel equivalente ao
   da ET-EDGV na INDE. Limite: não separa lago, represa e laguna.
2. **IGN France `topo`.** Ontologia da base topográfica de uma agência nacional de mapeamento, ainda
   acessível e com licença aberta. É o análogo estrutural mais próximo da ET-EDGV: uma classe de
   superfície de água com atributos de regime e de origem artificial, em vez de uma classe por tipo.
3. **GeoNames.** Usado na tipificação de feições em gazetteers e mapas; melhor cobertura de tipos.

OS Hydrology e hydrOntology seriam os seguintes em autoridade cartográfica, mas estão fora do ar.

**Conclusão:** para cartografia, a combinação adotada é **INSPIRE + IGN `topo`** para a estrutura (classe
e atributos) e **GeoNames** para os tipos. Wikidata, ENVO, WHOW e HY_Features não são cartográficos;
entram para descoberta e para ligar os dados à hidrologia e às ciências ambientais.

## 8. Versões da ET-EDGV

### 8.1 Versões consideradas

| Versão | Documentos usados | Situação |
|---|---|---|
| ET-EDGV 2.1 / ET-ADGV 2.1.3 | ET-ADGV 2.1.3 (DSG, 2011) | Substituída |
| ET-EDGV 3.0 / ET-ADGV 3.0 | ET-EDGV 3.0, 1ª Parte, Anexos (CONCAR/DSG, 2017); ET-ADGV 3.0 (DSG, Portaria 115-DCT, 2018) | Vigente |

### 8.2 Decisão

**Decisão 3:** a versão 3.0 é a normativa do modelo. Os termos da 2.1.3 que foram fundidos, renomeados
ou removidos são mantidos como `owl:deprecated` no espaço `edgv213:`, cada um com o substituto
(`dct:isReplacedBy`), uma nota de mudança com a página da fonte e, quando possível, um axioma que
leva dados antigos para as classes novas.

Justificativa:

- **Os dados seguem a 3.0.** A BC250 2025 tem os atributos `salgada`, `artificial` e
  `possuiTrechoDrenagem`, que só existem na 3.0, e os tipos `Rio` e `Laguna` em `tipoMassaDagua`, que na
  2.1.3 ficavam em outra classe.
- **A 3.0 é a versão vigente** e é a usada na BC250 2025.
- **Manter a 2.1.3 tem uso:** podem existir dados produzidos pela 2.1.3. Com os axiomas de
  mapeamento, um registro antigo é lido no modelo novo sem conversão manual.

### 8.3 O que mudou de 2.1.3 para 3.0 (hidrografia)

| Mudança | Na 2.1.3 | Na 3.0 | Como foi modelado |
|---|---|---|---|
| Fusão | `Trecho_Massa_Dagua` (rio, canal, represa, laguna), especialização de `Massa_Dagua` | Fundido em `Massa_Dagua`; canal virou a classe `Canal` | `edgv213:Trecho_Massa_Dagua ⊑ (Massa_Dagua ⊓ ∃tipoMassaDagua.{Rio, Represa/açude, Laguna, Outros}) ⊔ Canal` |
| Renomeação | `salinidade` (Doce, Salgada, Desconhecida) | `salgada` (Sim, Não, Desconhecido) | Depreciado, substituído por `edgv:salgada` |
| Renomeação | `tipoTrechoMassa` | Valores passam para `tipoMassaDagua` | Depreciado, substituído por `edgv:tipoMassaDagua` |
| Novo | - | `artificial`, `possuiTrechoDrenagem` | Codificados na camada 3.0 |
| Removido | `Curso_Dagua`, `Trecho_Curso_Dagua` (classes complexas que agregavam um curso d'água) | Não existem | `Curso_Dagua` substituído por `wbo:River`, que reconstrói o curso d'água inteiro |
| Removido | `Reservatorio_Hidrico` (uso principal do reservatório) | Não existe | `closeMatch` com `wbo:ReservoirFeature` |
| Removido | `dentroDePoligono` (atributo da linha) | Não existe | Substituído pela relação `edgv:dentroDeMassaDagua`, que também diz qual polígono |

Teste: um registro sintético da 2.1.3 (`Trecho_Massa_Dagua` com tipo Rio) é classificado pelo HermiT
como `Massa_Dagua` da 3.0 e como `wbo:WideRiverStretch` (`docs/reasoner-check.txt`).

### 8.4 Qual versão é melhor para cartografia

A 3.0. Além de ser a vigente, ela simplifica o modelo (uma só classe de polígono de água em vez de
`Massa_Dagua` + `Trecho_Massa_Dagua`), declara explicitamente se a massa d'água é artificial e se tem
fluxo, e a ET-ADGV 3.0 traz regras de aquisição verificáveis: o limiar de 0,8 mm na escala para
adquirir como polígono e as regras de consistência entre atributos (Tabela 3). Essas regras foram
transformadas em validação automática (seção 10).

Em contrapartida, a 3.0 perdeu a classe que representava o curso d'água inteiro (`Curso_Dagua`). Para
a pergunta "onde está o rio X?", essa perda é justamente o problema; a ontologia de aplicação o
resolve com `wbo:WaterFeature` e `wbo:River`.

## 9. Como "é um tipo de" ficou legível por máquina

Os conceitos da ET-EDGV foram codificados como estão na norma:

- **Hierarquia de classes** ("é um tipo de" = `rdfs:subClassOf`): `Canal ⊑ Canal_Vala ⊑
  Alteracao_Fisiografica_Antropica ⊑ Elemento_Fisiografico`; `Ilha ⊑ Elemento_Fisiografico_Natural ⊑
  Elemento_Fisiografico`. `Massa_Dagua` e `Trecho_Drenagem` não têm superclasse na 3.0, e isso foi
  respeitado.
- **Atributos** com as multiplicidades das tabelas (restrições de cardinalidade OWL).
- **Listas de códigos** como esquemas SKOS, com todas as definições copiadas do Anexo B e o número da
  página.
- **Tipos como classes definidas:** `wbo:Lake ≡ Massa_Dagua ⊓ ∃tipoMassaDagua.{Lago ou lagoa}`, e o
  mesmo para represa, rio, meandro abandonado, laguna, baía, enseada, oceano e outros. Um raciocinador
  deduz a classe a partir do atributo, que é o "é um tipo de" que a ET-EDGV expressa só por valor de
  atributo.

## 10. Verificação

| Verificação | Ferramenta | Resultado |
|---|---|---|
| Consistência das duas ontologias com exemplos reais | HermiT (via owlready2, JRE do Protégé) | Consistente, nenhuma classe insatisfazível |
| Classes deduzidas = classes declaradas pelo conversor | HermiT | 12 de 12 instâncias iguais, inclusive uma represa classificada só pela evidência externa (Lagoa dos Ingleses) |
| Mapeamento 2.1.3 → 3.0 | HermiT | Registro sintético classificado corretamente |
| Represa com `artificial = falso` | HermiT | Inconsistente, como esperado |
| Estrutura e listas de códigos das 530.903 triplas | pySHACL | 0 violações |
| Regras da ET-ADGV 3.0, Tabela 3 | pySHACL (`sh:Warning`) | 1 registro viola "Rio ⇒ possuiTrechoDrenagem" |
| Tipo do IBGE × tipo de Wikidata e GeoNames | pySHACL (`sh:Warning`, `sh:Info`) | 10 feições com tipos diferentes; 11 ligações em que as duas fontes discordam |
| Consulta "todos os lagos" pelos dois caminhos | SPARQL | 768 = 768 |

## 11. Decisões tomadas durante a conversão

Decisões de modelagem menores, registradas para rastreabilidade:

- **"Desconhecido" não é escrito.** Valor desconhecido = ausência de tripla (mundo aberto). Os valores
  `Desconhecido` existem nas listas SKOS, mas não são usados nos dados.
- **`larguraMedia = 0` é tratado como ausente.** Dos 1.912 valores preenchidos, 1.910 são 0, que não é
  uma largura possível; a ET-EDGV define o atributo como 0..1 "a ser preenchido".
- **Represa é artificial.** Pela definição da ET-EDGV ("acúmulo das águas represadas"), a ontologia
  declara `wbo:Reservoir ⊑ artificial = verdadeiro`. Isso preenche por inferência os 419 casos em que o
  IBGE informa "Desconhecido", e é registrado como inferência, não como dado da fonte.
- **Agrupamento em feições:** polígonos e linhas com o mesmo nome que se tocam formam uma feição; uma
  linha sem nome entra na feição do polígono que contém a maior parte dela. Não se agrupa só pelo nome,
  porque há rios diferentes com o mesmo nome (duas feições "Rio Grande" nos dados).
- **Regra de rio (revista na versão 0.4.1):** uma feição é `wbo:River` se tiver um polígono do tipo Rio,
  ou se tiver linhas de drenagem e todos os seus polígonos forem do tipo Rio (ou nenhum polígono). Uma
  linha dentro de um lago é o fluxo através do lago, não um rio próprio. A regra anterior ("linhas e
  nenhuma massa d'água parada") classificava como rio as feições com polígonos sem tipo, como Furnas e
  Três Marias; a nova regra não atribui classe quando a geometria não decide.

### 11.1 Tipo das feições que o IBGE deixou sem tipo: Wikidata e GeoNames

**Problema.** Na Represa de Furnas, 12 dos 19 polígonos estão sem tipo (`tipoMassaDagua` desconhecido);
na Represa de Três Marias, todos os 12. Com a regra revista elas deixam de ser rio, mas ficam sem classe,
ou recebem a classe só pelos poucos polígonos com tipo.

**O que dizem as ontologias e fontes existentes** (consultadas em 13/12/2026):

| Fonte | Furnas / Três Marias | Represa dentro de um rio |
|---|---|---|
| Wikidata | Q18624357 "Furnas Reservoir" e Q22033747 "Três Marias Reservoir": instância de reservatório (Q131681); Três Marias tem afluente Paraopeba e efluente São Francisco | O rio e a represa são itens diferentes, ligados por afluente/efluente |
| GeoNames | 8477231, 3462778 (Furnas) e 3446095 (Três Marias): código `H.RSV` (reservatório) | Classes diferentes (`H.STM` × `H.RSV`) |
| ENVO | reservoir (ENVO_00000025): "corpo d'água artificial, geralmente contido por uma barragem", subclasse de *artificial lake* | Lago e rio em ramos diferentes (lentic × watercourse) |
| INSPIRE Hydrography | `StandingWater` "pode ser represada por barragem"; origem `manMade` inclui reservatórios | O `WatercourseLink` atravessa o lago como ligação fictícia ("link through a lake") |
| OGC HY_Features | Sem classe para represa; a rede hidrográfica é "agregado de rios, lagos e reservatórios" | Lagos e reservatórios são partes da rede, não do rio |
| Diretiva-Quadro da Água (CIS Guidance n.º 4) | Reservatório = corpo d'água fortemente modificado, classificado pela categoria a que mais se assemelha | Um rio represado passa a ser tratado como lago |

Todas as fontes tratam Furnas e Três Marias como reservatórios, e nenhuma trata a represa como parte do
rio. Isso confirma a regra de rio revista: a linha de drenagem dentro da represa é o fluxo através dela.

**Opções consideradas.**
1. *Inferir o tipo pelo nome* ("Represa ...", "Lagoa ..."): simples, mas é uma regra nossa que outra
   pessoa não pode conferir, e o nome nem sempre diz o tipo (muitas represas se chamam "Lagoa").
2. *Ligar ao Wikidata e usar o tipo de lá*: fonte aberta e consultável, mas o Wikidata tem erros. O item
   duplicado Q22041748 "Reprêsa de Furnas" está como lago (Q23397), enquanto o seu próprio registro
   GeoNames (3462778) diz reservatório.
3. *Ligar ao Wikidata e conferir com o GeoNames* (adotada): o tipo só é aceito quando as duas fontes
   concordam.

**Decisão.**
- Cada feição nomeada é ligada ao item do Wikidata de mesmo nome específico ("Represa de", "Lagoa", "Rio"
  etc. removidos; corrente × parada não pode se contradizer), com coordenada a até 10 km da geometria e
  com ID GeoNames (P1566). Havendo vários, vence o mais próximo.
- A ligação fica na feição (`skos:closeMatch`), não no polígono: o item do Wikidata é o lago ou o rio
  inteiro.
- O que as duas fontes dizem fica num nó `wbo:ExternalClassification` com o item, as classes P31, o
  registro GeoNames, o código de feição, a revisão exata do Wikidata lida (`oldid`) e a data
  (`prov:generatedAtTime`). Assim qualquer pessoa pode abrir a mesma versão que usamos.
- A ontologia define `wbo:ReservoirByGazetteers` ≡ P31 = Q131681 **e** código GeoNames em {H.RSV, H.RSVI};
  o mesmo para `LakeByGazetteers` (Q23397; H.LK, H.LKI, H.LKS) e `RiverByGazetteers` (Q4022; H.STM, H.STMI).
  `wbo:ReservoirFeature`, `LakeFeature` e `River` passam a ser satisfeitas também por essa evidência.
- O valor do IBGE nunca é alterado. O tipo externo é evidência separada, com proveniência.
- Divergências viram achados do SHACL: IBGE × gazetteers como aviso (`wbs:GazetteerVersusIbgeRule`),
  Wikidata × GeoNames como informação (`wbs:GazetteersDisagreeRule`).

**Duas correções descobertas ao conferir as ligações.**
- *Homônimos.* Na primeira rodada, 33 de 140 ligações apontavam para municípios ou povoados (GeoNames
  A.ADM2, P.PPL): "Rio Paraíba do Sul" → município de Paraíba do Sul, "Lagoa Santa" → município. Passou
  a valer só item cujo registro GeoNames é de classe H (hidrografia).
- *Palavra genérica.* "Córrego Lagoa Grande" é um córrego chamado "Lagoa Grande", não uma lagoa; o
  tipo passou a ser dado pela primeira palavra genérica do nome (ou pela última, nos rótulos em inglês).
  E um item descreve uma só feição: o alias "Represa da Codorna" de Q10315820 (Lagoa dos Ingleses)
  ligava também uma represa a 6,4 km; fica só a feição mais próxima.

**Resultado** (v0.5.7; Wikidata e GeoNames lidos em 19/12/2026):

| | Feições |
|---|---|
| Feições com nome | 2.453 |
| Ligadas a um item do Wikidata (hidrográfico no GeoNames) | 206 |
| As duas fontes concordam: rio / lago / represa | 177 / 14 / 4 |
| As duas fontes discordam ou o tipo não está nas três classes | 11 |

- Furnas (wf:243952 → Q18624357) e Três Marias (wf:241330 → Q22033747) passam a `wbo:ReservoirFeature`
  pela evidência externa. Lagoa dos Ingleses (Laguna no IBGE) também é represa segundo as duas fontes.
- Nos 11 casos de discordância, 5 são o mesmo padrão de Q22041748: itens criados por robô a partir do
  GeoNames, marcados como lago (Q23397) quando o GeoNames diz reservatório (H.RSV). Nos outros 6, o
  Wikidata usa outra classe que não rio (riacho Q47521, curso d'água Q355304, corpo d'água Q15324,
  Q63565252) ou o GeoNames usa o código de lagoa pequena (H.PND, H.PNDI).
- 11 feições ficam com duas classes: 6 "Lagoa ..." com polígono do tipo Rio no IBGE, 3 rios (Araguari,
  Quebra-Anzol, Uberaba) com um polígono de represa com o nome do rio, e o Córrego Piraquara e o Rio
  Jequitinhonha, que no IBGE já misturam os dois tipos. O SHACL avisa das 9 primeiras e da Lagoa dos
  Ingleses (10 avisos).
- Feições sem classe: de 70 para 67. Rio Paraíba do Sul continua sem classe: não há item hidrográfico
  com coordenada a até 10 km.

**Por que não a consulta SPARQL do Wikidata (WDQS).** Durante o trabalho o serviço estava limitado a uma
consulta por minuto ("criada durante uma interrupção ativa do WDQS"). Usou-se a API de busca do Wikidata
(`haswbstatement:P1566 nearcoord:...`), uma busca por feição, com cache local para que a execução seja
repetível sem rede.

### 11.2 Geometria ("tem geometria")

A ET-EDGV define a primitiva geométrica de cada classe (Massa_Dagua é polígono, Trecho_Drenagem é
linha). Até a versão 0.1.0 da camada ET-EDGV isso estava só em texto; a restrição de geometria existia
apenas na camada de aplicação, para `wbo:WaterBody` e `wbo:WaterFeature`, e faltava para as linhas.

**Decisão (camada ET-EDGV 0.2.0):** a primitiva passa a ser axioma na camada da norma, com a
propriedade do GeoSPARQL `geo:hasGeometry` (rótulo em português: "tem geometria") e as classes Simple
Features (`sf:Point`, `sf:LineString`, `sf:Polygon`):

| Classe | Geometria (exatamente uma) |
|---|---|
| Massa_Dagua | polígono |
| Trecho_Drenagem | linha |
| Barragem | ponto, linha ou polígono |
| Canal_Vala (Canal, Vala) | linha ou polígono |
| Ilha | ponto ou polígono |

Todas passam a ser `geo:Feature`. As primitivas conferem com o arquivo da DSG, que as armazena como
tipos Multi*. A camada de aplicação herda a restrição (`wbo:WaterBody ≡ edgv:Massa_Dagua`).
Desde a 0.5.4, `wbo:WaterBody` não leva mais as restrições de estar em Minas Gerais, ter código IBGE e
ter proveniência: elas descrevem este conjunto de dados, não o conceito, e ficaram só no SHACL.

### 11.3 Escala

A cartografia sistemática brasileira trabalha com escalas-padrão. O Decreto-Lei 243/1967, Art. 8,
lista seis: 1:1.000.000, 1:500.000, 1:250.000, 1:100.000, 1:50.000 e 1:25.000. A BC250 é a série
1:250.000.

**Decisão:**
- As seis escalas formam a lista SKOS `scn:Escala_Padrao/`, com o denominador como número
  (`scn:denominador`), para que uma consulta converta regras dadas em milímetros na carta em metros no
  terreno (0,8 mm × 250.000 = 200 m).
- A escala é da **representação**, não da feição do mundo real: cada geometria diz para qual escala
  foi adquirida (`scn:escalaPrevista`). Assim, a mesma massa d'água pode ter uma geometria por escala.
  O nome segue a ET-EDGV, que avalia `geometriaAproximada` em relação à "escala prevista para o
  produto cartográfico".
- O SHACL exige uma escala-padrão em cada geometria; um teste com escala 1:10.000 é rejeitado.
- O prefixo `scn:` (Sistema Cartográfico Nacional) é provisório, como os demais, até a decisão do
  esquema de URIs.

### 11.4 Definições em inglês

Todos os termos da camada ET-EDGV têm rótulo e definição em português e em inglês. As definições em
português são as da norma; as em inglês são tradução nossa. Os 17 termos que a norma não define (os
valores de Jurisdição e de Tipo_Trecho_Drenagem, os nomes das listas, alguns termos da 2.1.3) receberam
definição nas duas línguas, marcada como nossa (`skos:editorialNote`).

### 11.5 Ligações externas dos termos restantes da norma

As definições vêm da ET-EDGV e não foram trocadas; as ligações externas servem à interoperabilidade
(dizer que o nosso termo é o mesmo conceito, ou um conceito próximo, de outro vocabulário). Cada alvo
foi aberto e sua definição lida em 18/12/2026 (Wikidata API, lista de códigos do GeoNames, ENVO pelo
EBI OLS, registro INSPIRE). As ligações ficam na camada de aplicação (`wbmg.ttl` 0.5.2 a 0.5.4), como as
anteriores, para a camada ET-EDGV continuar uma codificação fiel da norma.

| Termo | Ligação | Tipo | Motivo |
|---|---|---|---|
| Ilha | Wikidata Q23442 (ilha) | exato | "porção de terra circundada de água", mesma definição |
| | GeoNames T.ISL | próximo | define "na maré alta" |
| | ENVO_00000098 | mais amplo | inclui terra cercada por área úmida |
| | Wikidata Q162602 (ilha fluvial) | mais estreito | caso particular |
| Canal | Wikidata Q12284, GeoNames H.CNL | próximo | a norma acrescenta finalidade e porte da obra |
| | INSPIRE Watercourse | mais amplo | o INSPIRE não tem Canal; canal é Watercourse de origem artificial |
| Vala | Wikidata Q2048319, GeoNames H.DTCH, ENVO_00000037 | próximo | pequena escavação para drenar ou irrigar |
| Canal_Vala | INSPIRE Watercourse | mais amplo | nenhuma fonte tem "canal artificial" como classe-mãe |
| Elemento_Fisiografico | Wikidata Q271669, ENVO_01001886 (landform) | próximo | forma do relevo natural ou antrópica |
| Elemento_Fisiografico_Natural | INSPIRE NaturalGeomorphologicFeature | próximo | |
| Alteracao_Fisiografica_Antropica | INSPIRE AnthropogenicGeomorphologicFeature, Wikidata Q12529452 | próximo | |
| Enseada | GeoNames H.BGHT, Wikidata Q17018380 (bight) | próximo | reentrância aberta da costa |
| | Wikidata Q31615 (rótulo pt "enseada") | próximo | é o item que quem fala português encontra; o Wikidata o descreve como "pequena baía", por isso não é exato |
| | Wikidata Q39594 (baía) | mais amplo | |
| Oceano | Wikidata Q9430 | exato | |
| | GeoNames H.OCN, ENVO_00000015 | próximo | |
| Curso d'água (tipo de trecho) | GeoNames H.STM | próximo | |
| | Wikidata Q355304, INSPIRE Watercourse | mais amplo | incluem cursos artificiais |
| nome | GeoNames name, schema.org name | ver também | atributo: o SKOS liga conceitos, não atributos |
| encoberto | INSPIRE VerticalPositionValue/underground, Wikidata Q108263503 | ver também | `true` = curso enterrado |
| salgada | INSPIRE WaterSalinityValue/salineWater, ENVO_00002010, Wikidata Q496805 | ver também | `true` (≥ 30‰) é caso particular de água salina (ENVO começa em 1 a 3‰) |
| Pluvial (tipo de trecho) | INSPIRE HydrologicalPersistenceValue/ephemeral, Wikidata Q16465938 (rio intermitente) | relacionado | INSPIRE: "cheio ou correndo durante e logo após a precipitação"; Wikidata: "totalmente dependente da chuva". Era próximo (`closeMatch`) até a 0.5.3; na 0.5.4 passou a relacionado (`relatedMatch`) |
| | ENVO_06105211 (runoff), Wikidata Q1444790 (escorrência superficial) | relacionado | descrevem o processo, não o trecho |
| geometriaAproximada | DGIWG FACC, atributo ACC "Accuracy Category", valor 2 "Approximate" | nota + fonte | mesma ideia: `true` = ACC Approximate; o NAS/MGCP chama de "Horizontal Accuracy Category" |
| | GeoSPARQL 1.1 `geo:hasSpatialAccuracy`, IGN `topo:precPlani` | ver também | dão a acurácia como número, na geometria; a ISO 19157 chama de acurácia posicional absoluta |
| navegavel | IGN BD TOPO v3, `TRONCON_HYDROGRAPHIQUE.navigabilite` (booleano); NAS/TDS NVS "Navigability Information" | nota | mesmo atributo, sem IRI |
| | Wikidata Q140596704 (via navegável) | ver também | `true` corresponde a uma via classificada como navegável |
| larguraMedia | Wikidata P2049 (largura), QUDT `quantitykind:Width`, PATO_0000921 (width) | ver também | o nosso é a média da largura, em metros |
| | INSPIRE `Watercourse.width` (WidthRange), DGIWG WID "Width" | nota | contrapartidas cartográficas; o INSPIRE dá um intervalo, não uma média |
| contemTrechoDrenagem / dentroDeMassaDagua | GeoSPARQL `geo:sfIntersects` | subpropriedade | a linha está dentro do polígono ou o atravessa, então sempre o intersecta; `sfContains`/`sfWithin` exigiriam contenção total, que não é garantida |

**Atributos sem IRI.** Vários padrões cartográficos definem exatamente os nossos atributos, mas só em
documentos ou esquemas XML, sem um IRI que se possa ligar: o catálogo DGIWG FACC/NAS (`ACC`, `NVS`,
`WID`), o BD TOPO do IGN (`navigabilite`), as especificações de dados do INSPIRE (`width`, `level`) e a
ISO 19157 (acurácia posicional). Esses são citados na nota do atributo (`skos:scopeNote`, e
`dct:source` no caso do FACC), e só os termos que têm IRI são ligados.

Rejeitados, e por quê:

- **ENVO_00000014 (canal):** o ENVO diz que o termo é a água contida no canal, não o canal.
- **GeoNames H.COVE para Enseada:** define uma enseada *pequena*, e a norma define Enseada como
  reentrância "ampla", entre promontórios distantes. O mesmo vale para Wikidata Q31615 ("pequena
  baía"), mas este foi ligado como próximo, por decisão do autor, porque seu rótulo em português é
  "enseada" e a ligação ajuda a encontrar o conceito.
- **Wikidata Q9261370 (anthropogenic landform):** quase duplicata de Q12529452, sem descrição.
- **INSPIRE `delineationKnown` para geometriaAproximada:** a especificação proíbe usá-lo para indicar
  acurácia baixa. O `fictitious` do INSPIRE e o `fictif` do BD TOPO também significam outra coisa
  (geometria sem significado).
- **Atributos do INSPIRE** (`width`, `level`, `geographicalName`, `fictitious`, `delineationKnown`): só
  existem no esquema XML, sem IRI; foram citados na nota do atributo quando úteis, mas não ligados.

### 11.6 Localização em Minas Gerais: `geo:sfWithin` ou `geo:sfIntersects` (versão 0.5.6)

**Problema.** Até a versão 0.5.5 (ontologia 0.5.4) o conversor (`scripts/04_to_rdf.py`) escrevia a mesma tripla
`geo:sfWithin wd:Q39109` em todo polígono, linha e feição, sem nenhum teste espacial. `sfWithin` é a
relação "dentro" das Simple Features do GeoSPARQL (matriz DE-9IM): a geometria inteira tem de estar
no estado. A seleção feita em `scripts/02_clip_clean.py` não garante isso: uma massa d'água entra
quando o seu ponto representativo está em Minas Gerais, e o polígono que atravessa a divisa é mantido
inteiro; as linhas de drenagem entram porque cruzam uma dessas massas d'água, não porque cruzam o
estado. A tripla era falsa para as feições de divisa (Rio Grande, Rio Paraíba do Sul, Represa de Volta
Grande, Represa de Igarapava, Represa São Simão...).

**Decisão.** A relação passa a ser calculada para cada recurso, a partir da sua geometria e do limite
estadual do IBGE (camada `lml_unidade_federacao_a` da BC250, a mesma usada no recorte, lida com
geopandas/shapely, na mesma ordem de eixos lon/lat das geometrias intermediárias):

| Situação da geometria | Tripla |
|---|---|
| inteiramente em Minas Gerais | `geo:sfWithin wd:Q39109` |
| intersecta a divisa (atravessa ou toca a divisa), sem estar inteiramente no estado | `geo:sfIntersects wd:Q39109` |
| inteiramente fora (não toca o estado) | nenhuma |

A feição hídrica segue as suas partes: `sfWithin` se todas estão dentro do estado; nenhuma relação se nenhuma
parte toca o estado; `sfIntersects` nos demais casos. Uma parte que corre exatamente sobre a divisa não está
"dentro" pela DE-9IM (não tem interior em comum com o estado), e a feição conta então como tocando a divisa; é o caso
do Rio Espigão e do Rio Alcobaça ou Itanhém. O teste é feito parte a parte porque os predicados do GEOS sobre
uma `GeometryCollection` não são confiáveis, e a regra pode ser refeita a partir das triplas publicadas (SHACL).

Escolheu-se `sfIntersects`, e não `sfOverlaps` ou `sfCrosses`, porque na DE-9IM `sfOverlaps` só se
aplica a geometrias da mesma dimensão (polígono com polígono) e `sfCrosses` a linha com polígono; uma
feição mistura polígonos e linhas. `sfIntersects` vale para qualquer dimensão. Nestes dados
`sfIntersects` só é declarado quando o recurso não está inteiramente no estado: no GeoSPARQL `sfWithin`
implica `sfIntersects`, mas essa implicação não é materializada; assim, "toca Minas Gerais" se consulta
com `geo:sfWithin|geo:sfIntersects`, e "atravessa ou toca a divisa" só com `geo:sfIntersects`.

**Resultado:**

| Recurso | `sfWithin` | `sfIntersects` | nenhuma | total |
|---|---|---|---|---|
| Massa_Dagua | 1.589 | 18 | 0 | 1.607 |
| Trecho_Drenagem | 6.197 | 365 | 275 | 6.837 |
| Feição hídrica | 2.990 | 103 | 80 | 3.173 |

As 841 triplas `sfWithin` falsas saíram e entraram 486 `sfIntersects`: o grafo passou de 197.007 para
196.652 triplas. As 275 linhas sem relação estão fora do estado, mas cruzam uma massa d'água de Minas
Gerais que atravessa a divisa; as 80 feições sem relação são formadas só por linhas desse tipo.

`sfIntersects` não quer dizer só "atravessa". Pela matriz DE-9IM de cada geometria com o limite estadual:

| Recurso com `sfIntersects` | atravessa a divisa (parte dentro, parte fora) | toca a divisa por fora (interiores disjuntos) | está sobre a divisa |
|---|---|---|---|
| Massa_Dagua (18) | 18 | 0 | 0 |
| Trecho_Drenagem (365) | 313 | 51 (45 só em pontos, 6 com um trecho em comum com a divisa) | 1 (ds:11459564, Rio Paranaíba) |
| Feição hídrica (103, união das partes) | 77 | 26 | 0 |

As 26 feições que só tocam a divisa por fora não têm nenhuma parte com interior dentro do estado: são
formadas por linhas que tocam a divisa e, eventualmente, linhas inteiramente fora. A linha que está sobre a
divisa (ds:11459564) faz parte de uma feição (wf:d9118997, 71 linhas) que tem partes dentro do estado e partes que
saem dele, e por isso atravessa a divisa.

**SHACL.** A massa d'água precisa ter `sfWithin` ou `sfIntersects` com `wd:Q39109` (violação; por
construção sempre tem). Para linhas e feições, a ausência é registrada como `sh:Info`. Declarar as duas
relações com `wd:Q39109` no mesmo recurso é violação (`wbs:WithinOrIntersects`, em massas d'água e linhas;
o teste olha só `wd:Q39109`, porque com inferência RDFS as massas d'água e as linhas também recebem
`sfIntersects` entre si, por `contemTrechoDrenagem` e `dentroDeMassaDagua`). Uma regra da feição confere
que a relação declarada decorre das partes (e com isso também recusa as duas relações juntas); ela
continua exigindo que todas as partes sejam `sfWithin` para a feição ser `sfWithin`, pois pelas triplas
não se distingue uma parte sobre a divisa de uma que a atravessa (caso que não ocorre nos dados). Três
registros de teste em `shapes/tests/invalid_examples.ttl` (e um em `warning_examples.ttl`) mostram que
essas regras são aplicadas.

**A relação é materializada, não calculada na consulta.** A geometria do limite estadual vem do IBGE
(`lml_unidade_federacao_a`) e não é publicada no RDF; `wd:Q39109` é o item do Wikidata, sem
geometria nos nossos dados. Por isso um motor GeoSPARQL não pode recalcular `sfWithin` ou
`sfIntersects` a partir dos dados publicados: as triplas são o resultado do teste feito no conversor,
registrado como dado.

**Precisão das coordenadas (versão 0.5.9).** O IBGE publica as coordenadas com até 8 casas decimais (cerca de
1 mm). Até a versão 0.5.8 o conversor gravava 7, um desvio de até 5 mm por coordenada, e a geometria das
feições hídricas era uma versão simplificada das partes. Desde a 0.5.9 são gravadas as 8 casas, e a feição leva todos os
vértices das suas partes. O script `scripts/13_check_geometry.py` compara os textos, dígito a dígito, com os
arquivos do IBGE: os 919.627 vértices são iguais.

O teste de localização usa agora as mesmas coordenadas do IBGE. Isso mudou a relação de 284 linhas que correm
sobre a divisa (e a de 55 feições delas), a menos de 1e-6 grau (cerca de 0,1 m) do limite, como o Rio Verde Pequeno, na divisa com a
Bahia; para as 1.607 massas d'água nada mudou. A conferência com o WFS está em `docs/source-check.md`.

### 11.7 Quais trechos de drenagem entram: rios completos no estado (versão 0.5.7)

**Problema.** Até a versão 0.5.6 só entravam os trechos que cruzam um polígono de massa d'água. Uma
`wbo:River` era, então, só uma parte do rio: do Rio das Velhas havia 193 dos 817 km (24%), e metade dos 134
rios com nome tinha 12% ou menos da sua extensão. Isso não responde à pergunta de partida ("onde encontro
um rio?").

**Decisão.** Um trecho entra quando cumpre uma destas condições:

| Regra | Trechos |
|---|---|
| 1. cruza uma massa d'água de Minas Gerais (a regra anterior) | 6.837 |
| 2. continua, em Minas Gerais, um curso d'água da regra 1 (mesmo nome e conectado) | 9.725 |
| 3. está em Minas Gerais e o nome começa por "Rio" | 8.442 |
| Total | 25.004 |

Ficam de fora os córregos e ribeirões que não cruzam nenhum polígono e os trechos sem nome. Incluir tudo
daria 102 mil trechos, demais para a página de consulta, que carrega os dados no navegador. Os rios estão
completos dentro do estado, não além da divisa.

**Rios que são a divisa.** Alguns trechos do Rio Grande e do Rio Paranaíba ficam a cerca de 1e-9 grau do limite
estadual, e o teste exato os descartava, cortando o rio. Aceita-se uma distância de até 1e-6 grau (cerca de
0,1 m); com 1e-5 a seleção é a mesma. Por isso 21 trechos não têm relação com Minas Gerais, embora façam
parte de um rio da divisa.

**Rios interrompidos por um nome errado.** Às vezes o IBGE dá outro nome a um trecho curto no meio de um rio:
"Rio Urupucã" no Rio Urupuca, "Córrego do Rocha" no Rio das Velhas. Dois cursos de mesmo nome são unidos
quando os separa um único trecho de até 500 m (2 mm na escala 1:250.000) que pertença a um curso menor que
eles. A segunda condição evita unir dois córregos homônimos que chegam a margens opostas de um rio maior. O
trecho do meio mantém o nome do IBGE e não é acrescentado ao rio. São 34 casos, listados em
`docs/name-gaps.csv`.

**Rios interrompidos por uma falha de desenho.** Dois trechos do Rio Grande passam a 24 cm um do outro sem se
tocar, e o rio ficava em duas feições. Trechos de mesmo nome a até 1e-5 grau (cerca de 1 m) contam como
conectados. Isso uniu o Rio Grande e completou o Ribeirão do Pinheirinho e o Ribeirão Capitão da Mata.

**O que continua separado.** Um rio ainda pode estar em mais de uma feição quando a interrupção não cumpre essas
regras, por exemplo quando tem mais de 500 m. Há 26 pares de feições "Rio ..." de mesmo nome a menos de
5 km uma da outra, com 21 nomes, por exemplo o Rio Caratinga (168, 35 e 21 km). Alguns podem ser rios homônimos,
e só o nome não permite decidir; por isso não foram unidos. `docs/interrupted-rivers.csv` lista cada par com o
caminho mais curto entre os dois pelos outros trechos e o nome que o IBGE dá a esses trechos: no Rio Caratinga, são
797 m com o nome Ribeirão Queiroga e 1.035 m com o nome Córrego Pega Bem (`scripts/16_interrupted_rivers.py`).

**Identificadores.** 47 feições se fundiram em outras. Como o IRI delas já estava publicado, ele continua nos
dados, com `owl:deprecated` e `dct:isReplacedBy` para a feição que as contém. Nenhuma feição foi dividida.

| Recurso | `sfWithin` | `sfIntersects` | nenhuma | total |
|---|---|---|---|---|
| Massa_Dagua | 1.589 | 18 | 0 | 1.607 |
| Trecho_Drenagem | 23.402 | 1.296 | 306 | 25.004 |
| Feição hídrica | 3.368 | 179 | 92 | 3.639 |

### 11.8 Municípios: classe da norma e relação calculada (versão 0.6.0)

**Classe.** A ET-EDGV 3.0 tem a classe `Municipio` (1.4.14), especialização de `Area_Politico_Administrativa` (1.4.7),
com `geocodigo` obrigatório. As duas foram codificadas na camada `edgv`, com o texto da norma. O IRI de cada município
usa o código do IBGE (`municipality/3106200` é Belo Horizonte), que é a chave única definida pela própria norma.

**Relação.** A norma não associa `Municipio` às classes de hidrografia. Por isso não foi criada uma propriedade nova: são
usadas as mesmas do GeoSPARQL que já ligam os dados ao estado. O recurso inteiro num município tem `geo:sfWithin`; os
demais têm `geo:sfIntersects` com cada município que contém um pedaço deles. Um rio que serve de divisa intersecta os
dois municípios.

**Contatos mínimos.** Onde um rio encontra a divisa, os dois desenhos do IBGE diferem por milímetros: 641 pedaços de
linha têm 10 cm ou menos. Pedaços com menos de cerca de 1 m são ignorados, valor muito abaixo da precisão da escala
1:250.000. Sem essa regra, o Rio das Velhas passaria também por Buritizeiro.

**Ligação externa.** O item do Wikidata vem do código do IBGE (propriedade P1585), e não do nome. Os 853 foram conferidos:
todos são do tipo "município do Brasil" e têm o mesmo código.

**Arquivo separado.** Os municípios ficam em `data/processed/municipalities_mg.ttl`, para que o arquivo das massas d'água
não mude e continue abaixo do limite de tamanho do GitHub.

### 11.9 Córregos, ribeirões e limite do estado (versão 0.7.0)

**Seleção.** Até a versão 0.6.0, um curso d'água cujo nome não começa com "Rio" só entrava se cruzasse um polígono de massa
d'água. Os outros 14.911 cursos com nome (38.947 trechos: córregos, ribeirões, riachos, veredas) entraram em arquivos
próprios. Trechos sem nome fora dos polígonos continuam de fora, porque não há como dizer a que curso pertencem.

**Mesmo modelo.** Cada trecho é um `edgv:Trecho_Drenagem` e cada curso inteiro é uma `wbo:WaterFeature`. Pela definição da
classe, uma feição formada só por trechos de drenagem é um `wbo:River`, seja o nome "Rio" ou "Córrego": o tamanho não faz
parte da definição, e a ET-EDGV 3.0 também não separa rio de córrego. O nome guarda essa diferença.

**IRIs próprios.** Os trechos usam `stream/` e os cursos inteiros `stream-feature/`. O motivo é prático: cada IRI precisa levar
ao arquivo que descreve o recurso, e o redirecionamento do w3id só enxerga o endereço, não o conteúdo.

**Dois arquivos.** O GitHub não aceita arquivo com mais de 100 MB. Os trechos têm 68 MB e os cursos inteiros, 42 MB.

**Limite do estado.** A classe `Unidade_Federacao` (1.4.21) e o atributo `sigla` foram codificados com o texto da norma, e o
limite de Minas Gerais usado no cálculo foi publicado (`state/31`, `skos:exactMatch wd:Q39109`). Assim, outra pessoa pode
recalcular a relação de cada recurso com o estado a partir dos próprios dados. As relações continuam apontando para
`wd:Q39109`, para não mudar as consultas existentes.

**Resultado.** Os 853 municípios têm água nos dados. Na versão 0.6.0, 41 não tinham.

## 12. Achados de qualidade nos dados de origem

Encontrados ao aplicar o modelo e as regras da norma:

| Achado | Registros | Origem da regra |
|---|---|---|
| Polígono tipo Rio com `possuiTrechoDrenagem = Não` (wb:204063) | 1 | ET-ADGV 3.0, Tabela 3 |
| `possuiTrechoDrenagem` em desacordo com as linhas que cruzam o polígono | 134 (133 "Não" com linha; 1 "Sim" sem linha) | Comparação atributo × geometria |
| `larguraMedia` preenchida com 0 | 1.910 linhas (1.066 no arquivo principal e 844 nos córregos) | Definição do atributo |
| Trecho curto com outro nome no meio de um rio (`docs/name-gaps.csv` e `docs/name-gaps-streams.csv`) | 49 linhas (34 e 15) | ET-ADGV 2.1.3: o nome do trecho é o do curso d'água |
| Polígonos sem tipo (`tipoMassaDagua` desconhecido), incluindo 12 dos 19 da Represa de Furnas e os 12 da Represa de Três Marias | 43 | - |
| Lagunas (tipo costeiro) em um estado sem litoral, incluindo a Lagoa dos Ingleses | 4 | Definição de Laguna, Anexo B 3.113 |
| `artificial` desconhecido em todas as represas | 419 | - |
| `dominialidade` desconhecida | 100% | - |

Consequência: as feições de Furnas e Três Marias só são classificadas como represa pela evidência do
Wikidata e do GeoNames (seção 11.1).

## 13. Próximos passos

- Registrar o FAIR Data Point num índice público. Desde a versão 0.5.8 os registros DCAT estão num FAIR Data
  Point estático, sem servidor (`docs/fdp/`, <https://adauto-jeroboao.github.io/fair-bc250-mg/fdp/>).
- Comunicar ao Wikidata o erro de Q22041748 (lago × reservatório) e a duplicata de Furnas.
- Verificar as licenças marcadas como não verificadas.
- Enviar os achados da seção 12 ao IBGE.
- Gerar a estrutura das demais camadas da BC250 (71 no WFS do IBGE, 15 de hidrografia) a partir do
  arquivo da DSG, completando definições, páginas e hierarquia com a norma.

## 14. Fontes (consultadas em 29/10/2026, 30/11/2026, 04/12/2026, 13/12/2026, 18/12/2026 e 19/12/2026)

**Normas**
- CONCAR/DSG. ET-EDGV 3.0, 1ª Parte, Anexos. 2017. <https://inde.gov.br/pdf/ET-EDGV_versao_3.0_2018_05_20.pdf>
- DSG. ET-ADGV 3.0 (EB80-N-72.005). Portaria 115-DCT, 2018.
- DSG. ET-ADGV 2.1.3. 2011.

**Vocabulários adotados**
- INSPIRE Hydrography, feature concepts e code lists: <http://inspire.ec.europa.eu/featureconcept/StandingWater>, <http://inspire.ec.europa.eu/codelist/HydrologicalPersistenceValue>, <http://inspire.ec.europa.eu/codelist/OriginValue>; registro: <https://op.europa.eu/en/web/eu-vocabularies/inspire-registry>
- IGN France, ontologia `topo` v1.1: <http://data.ign.fr/def/topo>
- GeoNames Ontology v3.3: <https://www.geonames.org/ontology/ontology_v3.3.rdf>; códigos: <https://www.geonames.org/export/codes.html>
- Wikidata: <https://www.wikidata.org>
- ENVO (via EBI OLS): <https://www.ebi.ac.uk/ols4/ontologies/envo>
- WHOW Hydrography: <https://w3id.org/whow/onto/hydrography>
- OGC HY_Features: <https://www.opengis.net/def/schema/hy_features/hyf/>
- OGC GeoSPARQL 1.1; W3C PROV-O; W3C SKOS.

**Avaliados e não adotados**
- SWEET realmHydroBody: <http://sweetontology.net/realmHydroBody/>
- schema.org: <https://schema.org/BodyOfWater>
- Ordnance Survey Hydrology v2.0 (arquivo): <http://web.archive.org/web/20120825081109id_/http://www.ordnancesurvey.co.uk/oswebsite/ontology/Hydrology/v2.0/Hydrology.owl>
- hydrOntology: <https://oeg.upm.es/files/hydrontology/hydrOntology_GeoLinkedData.owl>
- USGS Surface Water Ontology: <https://www.usgs.gov/media/files/surface-water-ontology>
- SAWGraph / Geoconnex: <https://github.com/SAWGraph/water-kg>, <https://github.com/internetofwater/ontologies.geoconnex.us>
- OpenStreetMap, chave `water`: <https://wiki.openstreetmap.org/wiki/Key:water>
- TOP10NL: <https://brt.basisregistraties.overheid.nl/def/top10nl>
- AGROVOC: <http://aims.fao.org/aos/agrovoc>

**Classificação de Furnas e Três Marias (seção 11.1)**
- Wikidata: <https://www.wikidata.org/wiki/Q18624357>, <https://www.wikidata.org/wiki/Q22033747>, <https://www.wikidata.org/wiki/Q22041748>; API de busca: <https://www.wikidata.org/w/api.php>
- GeoNames: <https://sws.geonames.org/8477231/>, <https://sws.geonames.org/3462778/>, <https://sws.geonames.org/3446095/>
- ENVO reservoir: <http://purl.obolibrary.org/obo/ENVO_00000025>
- INSPIRE Data Specification on Hydrography, Technical Guidelines: <https://inspire.ec.europa.eu/id/document/tg/hy>
- OGC 14-111r6, HY_Features: <https://docs.ogc.org/is/14-111r6/14-111r6.html>
- Comissão Europeia. WFD CIS Guidance Document No. 4, *Identification and Designation of Heavily Modified and Artificial Water Bodies*, 2003.

**Ligações dos atributos (seção 11.5)**
- DGIWG. DIGEST Part 4, Annex B, Feature and Attribute Coding Catalogue (FACC), ed. 2.1, 2000: <https://portal.dgiwg.org/files/3915>
- IGN. BD TOPO v3.4, Descriptif de contenu, julho de 2024, seção 9.11 (Tronçon hydrographique).
- OGC GeoSPARQL 1.1: <http://www.opengis.net/ont/geosparql>
- QUDT, quantity kind Width: <http://qudt.org/vocab/quantitykind/Width>
- PATO, width: <http://purl.obolibrary.org/obo/PATO_0000921>

**Escala e implementação da norma**
- Decreto-Lei nº 243, de 28/02/1967, Art. 8: <https://planalto.gov.br/ccivil_03/Decreto-Lei/1965-1988/Del0243.htm>
- DSG, EDGV 3.0 em JSON, versão 1.1.7: <https://github.com/dsgoficial/modelagens/blob/master/edgv_300/master_file_300.json>

**Literatura**
- Brodaric, B.; Hahmann, T.; Gruninger, M. Water features and their parts. *Applied Ontology* 14(1):1–42, 2019. <https://doi.org/10.3233/AO-190205>
- Ding et al. Regras de consistência baseadas em ontologia para geodados abertos. *GeoInformatica*, 2021. <https://doi.org/10.1007/s10707-019-00384-9>
- Machado. Tese de doutorado (alinhamento ET-EDGV 3.0 ↔ OpenStreetMap), UFPR, 2020. <https://acervodigital.ufpr.br/xmlui/handle/1884/67520>
- Souza e Camboim. Ontologia OWL da EDGV, categoria Edificações. *ISPRS International Journal of Geo-Information* 15(2):87, 2026. <https://doi.org/10.3390/ijgi15020087>; código: <https://github.com/LabgeolivreUFPR/reasoning_ontology>
