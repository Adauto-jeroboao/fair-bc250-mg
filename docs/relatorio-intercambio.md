# Disciplina: [nome da disciplina] – [universidade], [semestre/ano]

**Carga:** [X ECTS]. **Avaliação:** prova escrita + projeto em dupla com apresentação final. **Nota:** [nota].

## Conteúdo da disciplina
A disciplina trata dos princípios FAIR. Eles orientam como publicar dados de pesquisa para que sejam **F**indable (localizáveis), **A**ccessible (acessíveis), **I**nteroperable (interoperáveis) e **R**eusable (reutilizáveis), tanto por pessoas quanto por máquinas.

As aulas cobriram:
- os 15 princípios FAIR e o processo de "FAIRificação" de um conjunto de dados, do planejamento à publicação;
- interoperabilidade semântica, Linked Data e Web Semântica (RDF, URIs, SPARQL);
- criação de ontologias em OWL com o Protégé;
- modelagem semântica de dados;
- metadados (DCAT) e validação com SHACL;
- publicação de dados e metadados em um FAIR Data Point.

## Projeto
Em dupla (eu e Prajit Vijayyan), aplicamos o processo a um dado brasileiro. Escolhemos a camada de **massas d'água da Base Cartográfica Contínua do Brasil 1:250.000 (BC250, edição 2025) do IBGE**, recortada para Minas Gerais: 1.607 lagos, represas e trechos largos de rio.

O dado original já é aberto, mas não é FAIR. Ele vem em formato GIS (GML), sem identificadores persistentes, sem vocabulário compartilhado, sem ligação com outras bases e sem licença explícita.

O que fizemos:
- **Download e preparação reprodutíveis:** scripts em Python baixam o dado diretamente do serviço WFS do IBGE e o recortam pelo limite oficial do estado.
- **Pesquisa de modelos existentes:** procuramos modelos semânticos já existentes e constatamos que não há ontologia para a hidrografia da norma brasileira ET-EDGV.
- **Ontologia própria em OWL:** criamos uma ontologia, editável no Protégé, que reaproveita padrões internacionais:
  - GeoSPARQL para a geometria;
  - ENVO para os tipos de massa d'água;
  - SKOS para as listas de códigos;
  - PROV-O para a procedência.
- **Conversão para RDF:** o dado virou Linked Data, com cerca de 22 mil triplas. Cada massa d'água ganhou um identificador persistente, uma ligação com o estado de Minas Gerais no Wikidata e uma ligação de volta ao registro original no IBGE.
- **Validação automática com SHACL:** os 1.607 registros foram validados. Também criamos registros com erros propositais para mostrar que as regras detectam falhas.
- **Publicação:** preparamos um FAIR Data Point (em Docker) para publicar os metadados do conjunto de dados.

## Avaliação pessoal
[Ajuste conforme sua experiência.]

A disciplina foi muito prática e complementou minha formação em [curso de origem]. Aprendi a tratar dados geoespaciais não só como arquivos para SIG, mas como dados ligados, legíveis por máquina e reutilizáveis por outros pesquisadores.

Trabalhar com um dado do IBGE mostrou que essas ferramentas se aplicam diretamente à infraestrutura de dados do Brasil (INDE). O principal desafio foi a modelagem semântica: decidir quais vocabulários reutilizar e como representar valores desconhecidos sem perder informação.
