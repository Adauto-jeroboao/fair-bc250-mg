// Ready-made queries shown in the "Example query" list.
// {{NAME}} in a template is replaced by the text of the name field (as a SPARQL string).

const P = {
    edgv: "PREFIX edgv: <https://w3id.org/fair-bc250-mg/edgv/3.0/>",
    tmd: "PREFIX tmd:  <https://w3id.org/fair-bc250-mg/edgv/3.0/Tipo_Massa_Dagua/>",
    wbo: "PREFIX wbo:  <https://w3id.org/fair-bc250-mg/ontology#>",
    geo: "PREFIX geo:  <http://www.opengis.net/ont/geosparql#>",
    rdfs: "PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>",
    skos: "PREFIX skos: <http://www.w3.org/2004/02/skos/core#>",
    prov: "PREFIX prov: <http://www.w3.org/ns/prov#>",
    owl: "PREFIX owl:  <http://www.w3.org/2002/07/owl#>",
    rdf: "PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>",
    wd: "PREFIX wd:   <http://www.wikidata.org/entity/>",
};
const prefixes = (...names) => names.map((n) => P[n]).join("\n") + "\n\n";

export const EXAMPLES = [
    {
        id: "lakes-map",
        title: "All lakes on the map",
        description:
            "Every polygon that is a lake (wbo:Lake), with its name when IBGE gives one, drawn on the map.",
        query: prefixes("edgv", "wbo", "geo") +
`SELECT ?lake ?name ?wkt WHERE {
  ?lake a wbo:Lake ;
        geo:hasGeometry/geo:asWKT ?wkt .
  OPTIONAL { ?lake edgv:nome ?name }
}
ORDER BY DESC(BOUND(?name)) ?name`,
    },
    {
        id: "lakes-two-routes",
        title: "Lakes: the ET-EDGV route vs the application class",
        description:
            "In ET-EDGV a lake is a Massa_Dagua whose attribute tipoMassaDagua is \"Lago ou lagoa\"; " +
            "in the application ontology it is simply a wbo:Lake. Both routes must find the same polygons.",
        query: prefixes("edgv", "tmd", "wbo") +
`SELECT ?route (COUNT(DISTINCT ?wb) AS ?lakes) (COUNT(DISTINCT ?named) AS ?namedLakes) WHERE {
  {
    BIND ("ET-EDGV: Massa_Dagua with tipoMassaDagua = LagoOuLagoa" AS ?route)
    ?wb a edgv:Massa_Dagua ; edgv:tipoMassaDagua tmd:LagoOuLagoa .
  } UNION {
    BIND ("Application ontology: a wbo:Lake" AS ?route)
    ?wb a wbo:Lake .
  }
  OPTIONAL { ?wb edgv:nome ?n . BIND (?wb AS ?named) }
}
GROUP BY ?route`,
    },
    {
        id: "river",
        title: "A river by its name (polygons + drainage lines)",
        description:
            "In ET-EDGV a river is split between Massa_Dagua polygons (where it is wide) and Trecho_Drenagem lines. " +
            "The water feature (wbo:River) groups its parts, so one name finds the whole river within Minas Gerais.",
        param: { label: "River name", default: "Rio das Velhas", list: "rivers" },
        query: prefixes("edgv", "wbo", "geo", "rdfs") +
`SELECT ?river ?riverName ?part ?etEdgvClass ?wkt WHERE {
  VALUES ?riverName { {{NAME}}@pt }
  ?river a wbo:River ; rdfs:label ?riverName ; wbo:hasPart ?part .
  ?part a ?etEdgvClass ; geo:hasGeometry/geo:asWKT ?wkt .
  FILTER (?etEdgvClass IN (edgv:Massa_Dagua, edgv:Trecho_Drenagem))
}
ORDER BY ?river ?etEdgvClass ?part`,
    },
    {
        id: "reservoirs",
        title: "Reservoirs (polygons) on the map",
        description:
            "Polygons whose ET-EDGV type is \"Represa/açude\", i.e. members of the defined class wbo:Reservoir.",
        query: prefixes("edgv", "wbo", "geo", "skos") +
`SELECT ?reservoir ?name ?regime ?wkt WHERE {
  ?reservoir a wbo:Reservoir ;
             geo:hasGeometry/geo:asWKT ?wkt .
  OPTIONAL { ?reservoir edgv:nome ?name }
  OPTIONAL { ?reservoir edgv:regime/skos:prefLabel ?regime . FILTER (lang(?regime) = "en") }
}
ORDER BY DESC(BOUND(?name)) ?name`,
    },
    {
        id: "border",
        title: "Water bodies that cross or touch the state border",
        description:
            "The location in Minas Gerais (wd:Q39109) is stated per resource from the IBGE state boundary: geo:sfWithin when it lies " +
            "entirely in the state, geo:sfIntersects only when it is NOT entirely within it. So this finds the polygons on the border; " +
            "\"in or touching Minas Gerais\" is the path geo:sfWithin|geo:sfIntersects.",
        query: prefixes("edgv", "geo", "skos", "wd") +
`SELECT ?wb ?name ?type ?wkt WHERE {
  ?wb a edgv:Massa_Dagua ;
      geo:sfIntersects wd:Q39109 ;
      geo:hasGeometry/geo:asWKT ?wkt .
  OPTIONAL { ?wb edgv:nome ?name }
  OPTIONAL { ?wb edgv:tipoMassaDagua/skos:prefLabel ?type . FILTER (lang(?type) = "en") }
}
ORDER BY DESC(BOUND(?name)) ?name`,
    },
    {
        id: "links",
        title: "A water feature with Wikidata / GeoNames links and IBGE provenance",
        description:
            "The feature, its Wikidata item and class, its GeoNames record, and the IBGE WFS request each of its parts came from (prov:wasDerivedFrom).",
        param: { label: "Feature name", default: "Lagoa Santa", list: "linked" },
        query: prefixes("wbo", "geo", "rdfs", "skos", "prov") +
`SELECT ?feature ?name ?wikidata ?wikidataClass ?geonames ?geonamesCode ?part ?ibgeSource ?wkt WHERE {
  VALUES ?name { {{NAME}}@pt }
  ?feature a wbo:WaterFeature ; rdfs:label ?name ;
           skos:closeMatch ?wikidata ;
           wbo:externalClassification ?ec ;
           wbo:hasPart ?part .
  ?ec wbo:wikidataClass ?wikidataClass ;
      wbo:geonamesFeature ?geonames ;
      wbo:geonamesFeatureCode ?geonamesCode .
  ?part prov:wasDerivedFrom ?ibgeSource ;
        geo:hasGeometry/geo:asWKT ?wkt .
}`,
    },
    {
        id: "disagreements",
        title: "Where IBGE and the gazetteers (Wikidata + GeoNames) disagree",
        description:
            "Features that Wikidata and GeoNames agree are a river, lake or reservoir, while the IBGE type of their polygons says something else " +
            "(the same rule the SHACL shapes report as a warning). Example: Lagoa dos Ingleses is a \"Laguna\" in IBGE, a reservoir in both gazetteers.",
        query: prefixes("edgv", "tmd", "wbo", "geo", "rdfs", "skos") +
`SELECT ?feature ?name ?gazetteersSay
       (GROUP_CONCAT(DISTINCT ?ibgeType; separator = ", ") AS ?ibgeTypes)
       ?wikidata ?geonames (SAMPLE(?w) AS ?wkt)
WHERE {
  ?feature wbo:externalClassification ?ec ; rdfs:label ?name ;
           geo:hasGeometry/geo:asWKT ?w .
  ?ec wbo:wikidataItem ?wikidata ; wbo:geonamesFeature ?geonames .
  # what the two gazetteers agree on, and the IBGE polygon class that would match it
  VALUES (?gazetteerClass ?gazetteersSay ?matchingPolygonClass) {
    (wbo:RiverByGazetteers     "river"     wbo:WideRiverStretch)
    (wbo:LakeByGazetteers      "lake"      wbo:Lake)
    (wbo:ReservoirByGazetteers "reservoir" wbo:Reservoir)
  }
  ?ec a ?gazetteerClass .
  # no polygon of the feature has the matching IBGE type ...
  FILTER NOT EXISTS { ?feature wbo:hasPart/a ?matchingPolygonClass }
  # ... and the IBGE polygons have a type that points elsewhere
  ?feature wbo:hasPart/edgv:tipoMassaDagua ?code .
  FILTER (?code != tmd:Outros)
  ?code skos:prefLabel ?ibgeType . FILTER (lang(?ibgeType) = "en")
}
GROUP BY ?feature ?name ?gazetteersSay ?wikidata ?geonames
ORDER BY DESC(BOUND(?name)) ?name`,
    },
    {
        id: "count-by-type",
        title: "Water bodies per ET-EDGV type and the class each type defines",
        description:
            "Counts the polygons per tipoMassaDagua and reads, from the OWL ontology itself, which application class is defined by each code.",
        query: prefixes("edgv", "skos", "owl", "rdf") +
`SELECT ?etEdgvType ?wboClass ?polygons WHERE {
  {
    SELECT ?code (COUNT(?wb) AS ?polygons) WHERE {
      ?wb a edgv:Massa_Dagua .
      OPTIONAL { ?wb edgv:tipoMassaDagua ?c }
      BIND (COALESCE(?c, "none") AS ?code)
    } GROUP BY ?code
  }
  OPTIONAL { ?code skos:prefLabel ?label . FILTER (lang(?label) = "en") }
  # the application class whose OWL definition uses this code
  OPTIONAL {
    ?r owl:onProperty edgv:tipoMassaDagua ; owl:hasValue ?code .
    ?list rdf:first ?r .
    ?cls owl:equivalentClass/owl:intersectionOf/rdf:rest* ?list .
  }
  BIND (COALESCE(STR(?label), "(unknown: no value)") AS ?etEdgvType)
  BIND (COALESCE(?cls, "-") AS ?wboClass)
}
ORDER BY DESC(?polygons)`,
    },
    {
        id: "largest-rivers",
        title: "Rivers with the most parts",
        description:
            "Named rivers represented by the most polygons and drainage lines.",
        query: prefixes("edgv", "wbo", "rdfs") +
`SELECT ?feature ?river (SUM(?isPolygon) AS ?polygons) (SUM(?isLine) AS ?lines) WHERE {
  {
    SELECT ?feature (MIN(?name) AS ?river) WHERE {
      ?feature a wbo:River ; rdfs:label ?name .
      FILTER (STRSTARTS(?name, "Rio "))
    } GROUP BY ?feature
  }
  ?feature wbo:hasPart ?part .
  BIND (IF(EXISTS { ?part a edgv:Massa_Dagua }, 1, 0) AS ?isPolygon)
  BIND (IF(EXISTS { ?part a edgv:Trecho_Drenagem }, 1, 0) AS ?isLine)
}
GROUP BY ?feature ?river
ORDER BY DESC(SUM(?isPolygon) + SUM(?isLine))
LIMIT 10`,
    },
    {
        id: "class-overview",
        title: "What is in the dataset: instances per class",
        description: "A first look at any RDF dataset: how many resources of each class.",
        query:
`SELECT ?class (COUNT(?s) AS ?instances) WHERE {
  ?s a ?class .
}
GROUP BY ?class
ORDER BY DESC(?instances)`,
    },
];

// Prefixes used to shorten IRIs in the table and added to a query that uses them undeclared.
export const PREFIXES = {
    wb: "https://w3id.org/fair-bc250-mg/waterbody/",
    wf: "https://w3id.org/fair-bc250-mg/feature/",
    ds: "https://w3id.org/fair-bc250-mg/drainage/",
    geom: "https://w3id.org/fair-bc250-mg/geometry/",
    dsgeom: "https://w3id.org/fair-bc250-mg/drainage-geometry/",
    wfgeom: "https://w3id.org/fair-bc250-mg/feature-geometry/",
    tmd: "https://w3id.org/fair-bc250-mg/edgv/3.0/Tipo_Massa_Dagua/",
    ttd: "https://w3id.org/fair-bc250-mg/edgv/3.0/Tipo_Trecho_Drenagem/",
    reg: "https://w3id.org/fair-bc250-mg/edgv/3.0/Regime/",
    edgv: "https://w3id.org/fair-bc250-mg/edgv/3.0/",
    escala: "https://w3id.org/fair-bc250-mg/scn/Escala_Padrao/",
    scn: "https://w3id.org/fair-bc250-mg/scn/",
    wbo: "https://w3id.org/fair-bc250-mg/ontology#",
    geo: "http://www.opengis.net/ont/geosparql#",
    sf: "http://www.opengis.net/ont/sf#",
    rdf: "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    rdfs: "http://www.w3.org/2000/01/rdf-schema#",
    owl: "http://www.w3.org/2002/07/owl#",
    xsd: "http://www.w3.org/2001/XMLSchema#",
    skos: "http://www.w3.org/2004/02/skos/core#",
    prov: "http://www.w3.org/ns/prov#",
    dct: "http://purl.org/dc/terms/",
    wd: "http://www.wikidata.org/entity/",
    gn: "https://www.geonames.org/ontology#",
};
