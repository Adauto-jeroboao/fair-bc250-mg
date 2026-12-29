# Query page: SPARQL in the browser

`docs/query/` is a static web page that lets anyone query the FAIR BC250 MG data
with SPARQL and see the answer as a table and on a map, with one click and nothing
to install. It is at

**https://adauto-jeroboao.github.io/fair-bc250-mg/query/**

## What it does

- Downloads the dataset and its two ontologies as Turtle from the repository
  (raw.githubusercontent.com, branch `main`):
  `data/processed/waterbodies_mg.ttl`, `ontology/wbmg.ttl`,
  `ontology/edgv-hidrografia.ttl` (about 70 MB, sent compressed; ~531,000 triples).
- Loads them into [Oxigraph](https://github.com/oxigraph/oxigraph), a SPARQL 1.1
  engine compiled to WebAssembly, inside a Web Worker. The page stays responsive
  and every query runs on the visitor's computer. There is no server, no account,
  no cookies and no analytics.
- Offers ready-made queries (lakes by the ET-EDGV route and by `wbo:Lake`; all
  lakes on the map; a river by name; reservoirs; a feature's Wikidata and
  GeoNames links and IBGE provenance; IBGE vs gazetteer disagreements; polygons
  per type; rivers with the most parts; water bodies on the state border;
  instances per class) and a free editor.
- Shows the results in a table. Project IRIs open a list of all the
  triples about that resource, and external IRIs (Wikidata, GeoNames, IBGE WFS)
  open in a new tab. Any column of `geo:wktLiteral` values is drawn on a Leaflet
  map: polygons, lines and points, with a tooltip from a `?name`/`?label` column.
- Downloads the results as CSV and copies a link that reopens the page with the
  same query (`#query=...`).
- Adds the common prefixes (`wbo:`, `edgv:`, `geo:`, `rdfs:`, `skos:`, `wd:`, ...)
  when a query uses them without declaring them.

Location: each water body, drainage line and water feature is linked to Minas
Gerais (`wd:Q39109`) by `geo:sfWithin` when it lies entirely in the state, and by
`geo:sfIntersects` only when it is *not* entirely within it (it crosses the
border). "In or touching Minas Gerais" is therefore queried with the path
`geo:sfWithin|geo:sfIntersects`; the example "Water bodies that cross or touch the
state border" uses `geo:sfIntersects` alone.

GeoSPARQL WKT here carries the CRS IRI of SIRGAS 2000
(`<http://www.opengis.net/def/crs/EPSG/0/4674>`), whose axis order is latitude
longitude. `wkt.js` drops the CRS IRI and swaps the axes for EPSG geographic CRSs
(4674, 4326, ...); WKT without a CRS IRI is read as CRS84 (longitude latitude).

## Files

| File | Role |
|---|---|
| `index.html` | Page structure and text |
| `style.css` | Layout, light and dark themes |
| `app.js` | Download, table, map, CSV, examples UI |
| `worker.js` | Oxigraph store: loads the Turtle files and runs the queries |
| `examples.js` | The example queries and the prefix table |
| `wkt.js` | WKT to GeoJSON parser (CRS prefix, axis order) |

## Libraries (from jsDelivr, pinned)

| Library | Version | Use |
|---|---|---|
| [oxigraph](https://www.npmjs.com/package/oxigraph) (`web.js` + `web_bg.wasm`) | 0.5.14 | SPARQL 1.1 engine (WebAssembly) |
| [Leaflet](https://leafletjs.com/) | 1.9.4 (with SRI hashes) | Map |
| OpenStreetMap standard tiles | - | Background map, © OpenStreetMap contributors |

No build step: the files are served as they are.

## How it is published

With GitHub Pages, set in the repository on GitHub: **Settings → Pages → Build and deployment →
Source: Deploy from a branch → Branch: `main`, folder `/docs` → Save**. A push
to `main` updates the page after a minute or two. The rest of `docs/` is published too (it is
documentation already public in the repository).

## Options in the URL

| URL | Effect |
|---|---|
| `.../query/` | Data from branch `main` (default) |
| `.../query/?ref=v0.5.6` | Data from a tag or branch, e.g. the release cited in a paper |
| `.../query/?data=local` | Data from the same server, `../../data/processed/` and `../../ontology/` (local testing) |
| `.../query/#query=...` | Opens with this query in the editor (made by "Copy link to this query") |

## Running locally

From the repository root (so that `?data=local` can reach `data/` and `ontology/`):

```bash
python -m http.server 8765
```

Then open <http://localhost:8765/docs/query/?data=local> (local files) or
<http://localhost:8765/docs/query/> (files from GitHub). A page opened as `file://`
does not work, because browsers do not start module workers from `file://` URLs.

## Measured (Chrome-based desktop browser)

- Loading into Oxigraph: 3 to 7 s in two runs (530,903 data triples, plus 705 in `wbmg.ttl` and 923
  in `edgv-hidrografia.ttl`: 532,531 loaded), measured from a local server. The download
  from raw.githubusercontent.com comes on top; it took about 2 s for the 20 MB of release 0.5.6. The example queries
  take from 1 ms to under 0.2 s.
- Results checked against the same queries run with rdflib (see also `docs/sparql-queries.md`):
  768 lakes by both routes (149 named); Rio das Velhas = 1 `wbo:River` feature with
  2 polygons and 272 drainage lines; Lagoa Santa = `wf:192868`,
  `wd:Q22074126`, GeoNames 9883624; 10 features where Wikidata and GeoNames contradict
  the IBGE type (Lagoa dos Ingleses among them).
  18 water bodies (`edgv:Massa_Dagua`) cross or touch the state border.

## Limits

- Streams (córregos, ribeirões) that cross no water body polygon are not in the data, and rivers
  are complete only within Minas Gerais (see "Which rivers are in the data" in the main README).
- The whole dataset is downloaded to the visitor's browser (about 70 MB, about 17 MB compressed, cached by
  the browser for a few minutes) and kept in its memory. This is fine on
  desktops and recent phones; a much larger dataset would need a SPARQL
  server instead.
- No OWL reasoning in the browser: the classes (`wbo:Lake`, ...) are queried as
  the converter asserted them in the data.
- Oxigraph cannot interrupt a running query. "Stop" restarts the engine and
  reloads the data already downloaded (about 7 s).
- GeoSPARQL functions (`geof:sfIntersects`, `geof:distance`, ...) are not
  available in Oxigraph; the map is drawn in the page from the WKT text.
