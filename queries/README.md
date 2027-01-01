# Queries

Each `.rq` file answers one question. `scripts/09_run_queries.py` runs them all, saves the
full results in `results/` and writes the documentation, [`docs/sparql-queries.md`](../docs/sparql-queries.md),
where every question is shown with its query and its answer.

## Use a query as a template

Queries 03 and 07 to 11 have a line marked `# <- change here`. Change the value on that line
and run the query again:

| Question | File | What to change |
|---|---|---|
| What are all the parts of a river? | `03-river-parts.rq` | name of the river |
| What water does a municipality have? | `07-water-of-a-municipality.rq` | name of the municipality |
| Through which municipalities does a river run? | `08-municipalities-of-a-river.rq` | name of the river |
| Which reservoirs are shared by several municipalities? | `09-shared-reservoirs.rq` | minimum number of municipalities |
| Which municipalities have the most lakes? | `10-municipalities-with-most-lakes.rq` | class to rank by |
| What water do two municipalities share? | `11-water-shared-by-two-municipalities.rq` | names of the two municipalities |

Names are written as IBGE writes them, with accents and capitals (`Rio das Velhas`, `São João del Rei`).

Query 12 also needs the two files of the streams (`data/processed/streams_mg.ttl` and `stream_features_mg.ttl`), marked with
the line `# data: streams`. The other queries work with or without them.

## Add a query

Copy this into a new file, `13-short-name.rq`, and run `python scripts/09_run_queries.py`:

```sparql
# title: Short title
# question: The question in plain words, ending with a question mark?
# change: what a reader has to change to reuse the query
PREFIX edgv: <https://w3id.org/fair-bc250-mg/edgv/3.0/>
PREFIX wbo:  <https://w3id.org/fair-bc250-mg/ontology#>
PREFIX geo:  <http://www.opengis.net/ont/geosparql#>

SELECT ?name ?municipality WHERE {
    VALUES ?name { "Lagoa Santa" }                                   # <- change here
    ?water a edgv:Massa_Dagua ; edgv:nome ?name .
    ?water ?located ?m .
    FILTER (?located IN (geo:sfWithin, geo:sfIntersects))
    ?m edgv:geocodigo ?code ; edgv:nome ?municipality .
}
```

A resource entirely in one municipality is linked to it by `geo:sfWithin`; otherwise it is linked by
`geo:sfIntersects` to each municipality that holds a piece of it. The `FILTER` line finds both.
Apache Jena Fuseki needs one option for these two properties: see [Query the data](../README.md#query-the-data).
