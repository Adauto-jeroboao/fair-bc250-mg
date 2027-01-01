# Query page: SPARQL in the browser

`docs/query/` is a static web page that lets anyone query the FAIR BC250 MG data
with SPARQL and see the answer as a table and on a map, with one click and nothing
to install. It is at

**https://adauto-jeroboao.github.io/fair-bc250-mg/query/**

## What it does

- Downloads the water, the municipalities and the two ontologies as Turtle from the
  repository (raw.githubusercontent.com, branch `main`):
  `data/processed/waterbodies_mg.ttl`, `data/processed/municipalities_mg.ttl`,
  `ontology/wbmg.ttl`, `ontology/edgv-hidrografia.ttl` (about 91 MB, sent compressed;
  ~582,000 triples). A release made before the municipalities were added has no
  `municipalities_mg.ttl`; the page then works with the other three files.
- Loads the streams (córregos, ribeirões, ...; `streams_mg.ttl` and `stream_features_mg.ttl`, 110 MB, about 25 MB
  compressed) only on request: button "Add the streams", or `?streams=1` in the address. The
  same queries then find them too.
- Loads them into [Oxigraph](https://github.com/oxigraph/oxigraph), a SPARQL 1.1
  engine compiled to WebAssembly, inside a Web Worker. The page stays responsive
  and every query runs on the visitor's computer. There is no server, no account,
  no cookies and no analytics.
- Offers ready-made queries (all lakes on the map; the water of one municipality; the
  municipalities where only streams flow; the municipalities of one river; reservoirs shared by several municipalities; municipalities
  with the most lakes; the water two municipalities share; lakes by the ET-EDGV route and
  by `wbo:Lake`; a river by name; reservoirs; a feature's Wikidata and
  GeoNames links and IBGE provenance; IBGE vs gazetteer disagreements; polygons
  per type; rivers with the most parts; water bodies on the state border;
  instances per class) and a free editor.
- Shows the results in a table. Project IRIs open a list of all the
  triples about that resource, and external IRIs (Wikidata, GeoNames, IBGE WFS)
  open in a new tab. Any column of `geo:wktLiteral` values is drawn on a Leaflet
  map: polygons, lines and points, with a tooltip from a `?name`/`?label` column. A
  geometry column with `outline` in its name (`?outline`) is drawn as a navy outline
  under the water, and the map opens on the outlines.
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

Municipalities (`edgv:Municipio`, `mun:` plus the IBGE code) use the same two
properties: `geo:sfWithin` relates the water to the municipality that holds it entirely,
otherwise `geo:sfIntersects` relates it to each municipality that holds a piece of it.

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
| `.../query/?streams=1` | Loads the streams too, from the start |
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

- Loading into Oxigraph: 7 to 10 s in four runs (530,903 triples of water and 49,831 of
  municipalities, plus about 1,700 in the two ontologies: about 582,400 loaded), measured from a
  local server. The municipalities take about 0.3 s of it. Adding the streams (910,241 triples) takes about 10 s more. The download
  from raw.githubusercontent.com comes on top; it took about 2 s for the 20 MB of release 0.5.6. The example queries
  take from 1 ms to about 0.7 s; a river name shared by many rivers (Rio Preto) takes about 1 s.
- Results checked against the same queries run with rdflib (see also `docs/sparql-queries.md`):
  768 lakes by both routes (149 named); Rio das Velhas = 1 `wbo:River` feature with
  2 polygons and 272 drainage lines; Lagoa Santa = `wf:192868`,
  `wd:Q22074126`, GeoNames 9883624; 10 features where Wikidata and GeoNames contradict
  the IBGE type (Lagoa dos Ingleses among them).
  18 water bodies (`edgv:Massa_Dagua`) cross or touch the state border.
- Checked against `queries/07` to `11`: Lagoa Santa has 3 lakes and a stretch of the Rio das
  Velhas (24 parts); the Rio das Velhas lies in 26 municipalities; 9 reservoirs lie in five or
  more (Represa de Furnas in 27); Paracatu has the most lakes (84); Uberaba and Uberlândia share
  8 named rivers and reservoirs.

## Limits

- Unnamed drainage lines outside the water body polygons are not in the data, and rivers
  are complete only within Minas Gerais (see "Which rivers are in the data" in the main README).
- The whole dataset is downloaded to the visitor's browser (about 92 MB, about 24 MB compressed, without the streams; cached by
  the browser for a few minutes) and kept in its memory. This is fine on
  desktops and recent phones; a much larger dataset would need a SPARQL
  server instead.
- No OWL reasoning in the browser: the classes (`wbo:Lake`, ...) are queried as
  the converter asserted them in the data.
- Oxigraph cannot interrupt a running query. "Stop" restarts the engine and
  reloads the data already downloaded (about 8 s).
- GeoSPARQL functions (`geof:sfIntersects`, `geof:distance`, ...) are not
  available in Oxigraph; the map is drawn in the page from the WKT text.
