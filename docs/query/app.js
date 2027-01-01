// In-browser SPARQL over the FAIR BC250 MG water bodies.
// Downloads the Turtle files, loads them into Oxigraph (WebAssembly) in a Web
// Worker, runs SPARQL there and shows the results as a table and on a Leaflet map.
import { EXAMPLES, PREFIXES } from "./examples.js";
import { parseWkt } from "./wkt.js";

// ---------------------------------------------------------------- data source
// Default: the files on GitHub (branch main). ?ref=<tag or branch> pins a release,
// ?data=local reads the files of a local checkout (serve the repository root).
const REPO = "Adauto-jeroboao/fair-bc250-mg";
const params = new URLSearchParams(location.search);
const refParam = params.get("ref") || "";
const REF = /^[A-Za-z0-9._\/-]{1,100}$/.test(refParam) ? refParam : "main";
const LOCAL = params.get("data") === "local";
const BASE = LOCAL
    ? new URL("../../", location.href).href
    : `https://raw.githubusercontent.com/${REPO}/${REF}/`;
const FILES = [
    { name: "waterbodies_mg.ttl", path: "data/processed/waterbodies_mg.ttl", what: "data" },
    { name: "wbmg.ttl", path: "ontology/wbmg.ttl", what: "application ontology" },
    { name: "edgv-hidrografia.ttl", path: "ontology/edgv-hidrografia.ttl", what: "ET-EDGV ontology" },
    // Optional: releases made before the municipalities were added do not have this file.
    { name: "municipalities_mg.ttl", path: "data/processed/municipalities_mg.ttl", what: "municipalities", optional: true },
];
// The streams (córregos, ribeirões) are loaded only when asked for: "Add the streams" or ?streams=1.
const STREAM_FILES = [
    { name: "streams_mg.ttl", path: "data/processed/streams_mg.ttl", what: "streams, lines" },
    { name: "stream_features_mg.ttl", path: "data/processed/stream_features_mg.ttl", what: "streams, whole" },
];
const PROJECT_NS = "https://w3id.org/fair-bc250-mg/";
const WKT_DATATYPE = "http://www.opengis.net/ont/geosparql#wktLiteral";
const MAX_ROWS_SHOWN = 1000;
const MG_BOUNDS = [[-22.95, -51.1], [-14.2, -39.8]];

// ---------------------------------------------------------------- elements
const $ = (id) => document.getElementById(id);
const el = {
    progress: $("progress"), statusText: $("status-text"), source: $("data-source"),
    example: $("example"), exampleDesc: $("example-desc"),
    paramRow: $("param-row"),
    params: ["param", "param2"].map((id) => ({ field: $(`${id}-field`), label: $(`${id}-label`), input: $(id) })),
    editor: $("editor"), run: $("run"), stop: $("stop"), copyLink: $("copy-link"),
    summary: $("result-summary"), csv: $("download-csv"), table: $("results-table"),
    mapNote: $("map-note"), addStreams: $("add-streams"),
};

// ---------------------------------------------------------------- helpers
const fmt = (n) => Number(n).toLocaleString("en-US");
const secs = (ms) => (ms < 1000 ? `${Math.max(1, Math.round(ms))} ms` : `${(ms / 1000).toFixed(1)} s`);
const mb = (bytes) => `${(bytes / 1048576).toFixed(1)} MB`;
const clip = (s, n) => (s.length > n ? s.slice(0, n - 1) + "…" : s);

function shorten(iri) {
    for (const [p, ns] of Object.entries(PREFIXES)) {
        if (iri.startsWith(ns) && /^[\w.-]*$/.test(iri.slice(ns.length))) return `${p}:${iri.slice(ns.length)}`;
    }
    return iri;
}

function sparqlString(text) {
    return JSON.stringify(String(text).trim()); // JSON string escaping is valid SPARQL
}

// The query without IRIs, strings and comments, scanned left to right so that a
// '#' inside an IRI (namespaces such as .../ontology#) is not taken for a comment.
const SPARQL_TOKENS = /<[^<>"{}|^`\\\s]*>|"""[\s\S]*?"""|'''[\s\S]*?'''|"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*'|#[^\n]*/g;
function stripIrisStringsComments(query) {
    return query.replace(SPARQL_TOKENS, (t) => (t[0] === "<" ? "<>" : " "));
}

// Add PREFIX declarations for well-known prefixes that a query uses but does not
// declare. They go on their own lines in front of the query; returns the number of
// lines added, so that error positions can be mapped back to the user's text.
function addMissingPrefixes(query) {
    const body = stripIrisStringsComments(query);
    const declared = new Set([...body.matchAll(/PREFIX\s+([\w-]*):/gi)].map((m) => m[1]));
    const missing = Object.keys(PREFIXES).filter(
        (p) => !declared.has(p) && new RegExp(`(^|[^\\w:-])${p}:`).test(body));
    if (!missing.length) return { sparql: query, addedLines: 0 };
    const lines = missing.map((p) => `PREFIX ${p}: <${PREFIXES[p]}>\n`);
    return { sparql: lines.join("") + query, addedLines: lines.length };
}

function setStatus(text, { busy = false, value = null } = {}) {
    el.statusText.textContent = text;
    if (busy) {
        el.progress.hidden = false;
        if (value === null) el.progress.removeAttribute("value");
        else el.progress.value = value;
    } else {
        el.progress.hidden = true;
    }
}

// ---------------------------------------------------------------- worker
let worker = null;
let fileBytes = null;          // kept so the store can be rebuilt after "Stop"
let queryId = 0;
const pending = new Map();     // id -> {resolve, reject}
let readyResolve;
let ready = new Promise((r) => (readyResolve = r));

function startWorker() {
    worker = new Worker(new URL("./worker.js", import.meta.url), { type: "module" });
    worker.onmessage = (event) => {
        const msg = event.data;
        if (msg.type === "loaded") {
            loadLog.push(msg);
            setStatus(`Loaded ${msg.name}: ${fmt(msg.triples)} triples in ${secs(msg.ms)}…`, { busy: true });
        } else if (msg.type === "ready") {
            readyResolve(msg);
        } else if (msg.type === "result" || msg.type === "error") {
            const p = pending.get(msg.id);
            if (p) {
                pending.delete(msg.id);
                msg.type === "result" ? p.resolve(msg) : p.reject(new Error(msg.message));
            } else if (msg.type === "error") {
                setStatus(`Error: ${msg.message}`);
            }
        }
    };
    worker.onerror = (e) => setStatus(`The SPARQL engine failed to start: ${e.message || "see the browser console"}.`);
}
const loadLog = [];

function query(sparql) {
    const id = ++queryId;
    return new Promise((resolve, reject) => {
        pending.set(id, { resolve, reject });
        worker.postMessage({ type: "query", id, sparql });
    });
}

async function download(list) {
    const received = new Array(list.length).fill(0);
    const totals = new Array(list.length).fill(0);
    const report = () => {
        const got = received.reduce((a, b) => a + b, 0);
        const total = totals.reduce((a, b) => a + b, 0);
        // Content-Length is the compressed size when the server gzips: only show a
        // percentage while it is meaningful.
        const pct = total && got <= total ? got / total : null;
        setStatus(`Downloading the data… ${mb(got)}`, { busy: true, value: pct });
    };
    const files = await Promise.all(list.map(async (f, i) => {
        const url = BASE + f.path;
        const res = await fetch(url);
        if (res.status === 404 && f.optional) return null;
        if (!res.ok) throw new Error(`${url}: HTTP ${res.status}`);
        totals[i] = Number(res.headers.get("Content-Length")) || 0;
        const reader = res.body.getReader();
        const chunks = [];
        for (;;) {
            const { done, value } = await reader.read();
            if (done) break;
            chunks.push(value);
            received[i] += value.length;
            report();
        }
        const bytes = new Uint8Array(received[i]);
        let offset = 0;
        for (const c of chunks) { bytes.set(c, offset); offset += c.length; }
        return { name: f.name, url, bytes };
    }));
    return files.filter(Boolean);
}

async function loadStore() {
    ready = new Promise((r) => (readyResolve = r));
    loadLog.length = 0;
    setStatus("Loading the triples into the SPARQL engine…", { busy: true });
    worker.postMessage({ type: "load", files: fileBytes });
    return ready;
}

// Add the streams to the data already loaded, and run the current query again.
async function addStreams() {
    el.addStreams.disabled = true;
    try {
        await ready;
        const files = await download(STREAM_FILES);
        const start = performance.now();
        setStatus("Loading the streams into the SPARQL engine…", { busy: true });
        fileBytes = [...fileBytes, ...files];   // "Stop" reloads them too
        ready = new Promise((r) => (readyResolve = r));
        worker.postMessage({ type: "load", files, add: true });
        const info = await ready;
        el.addStreams.hidden = true;
        const url = new URL(location.href);
        url.searchParams.set("streams", "1");   // so that a copied link loads them too
        history.replaceState(null, "", url);
        setStatus(`Ready, with the streams: ${fmt(info.triples)} triples. Loading the streams took ${secs(performance.now() - start)}.`);
        await run();
        fillLists();
    } catch (err) {
        el.addStreams.disabled = false;
        setStatus(`Could not load the streams: ${err.message}. The rest of the data still works.`);
    }
}

// ---------------------------------------------------------------- map
const map = L.map("map", { preferCanvas: true, scrollWheelZoom: false, zoomSnap: 0.5 }).fitBounds(MG_BOUNDS);
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
}).addTo(map);
map.on("focus", () => map.scrollWheelZoom.enable());
map.on("blur", () => map.scrollWheelZoom.disable());
let resultLayer = null;
let rowLayers = new Map(); // row index -> array of layers

const STYLE = {
    polygon: { color: "#2251ff", weight: 2, fillColor: "#2251ff", fillOpacity: 0.4 },
    line: { color: "#2251ff", weight: 2.5, opacity: 0.9 },
    // The faint fill makes the inside of an outline answer to the mouse.
    outline: { color: "#051c2c", weight: 1.5, fillColor: "#051c2c", fillOpacity: 0.03 },
};

// A geometry column named ?outline (or ?municipalityOutline, ...) is drawn as an outline
// under the other shapes, for areas such as municipalities.
const isOutlineVar = (name) => /outline/i.test(name);

function flatten(geom, out = []) {
    if (!geom) return out;
    if (geom.type === "GeometryCollection") geom.geometries.forEach((g) => flatten(g, out));
    else out.push(geom);
    return out;
}

function isWktTerm(name, term) {
    if (!term || term.type !== "literal") return false;
    if (term.datatype === WKT_DATATYPE) return true;
    return /wkt/i.test(name) && /^\s*(<[^>]*>\s*)?[A-Za-z]+\s*(Z|M|ZM)?\s*\(/.test(term.value);
}

// The identifier shown for a shape: the first IRI of its row, or for an outline the
// municipality's when the row has one.
function rowIri(vars, row, outline) {
    const iris = vars.filter((v) => row[v] && row[v].type === "uri").map((v) => row[v].value);
    return (outline && iris.find((iri) => iri.startsWith(PREFIXES.mun))) || iris[0] || null;
}

function rowLabel(vars, row, outline) {
    const literal = (pattern) => vars.find((v) => pattern.test(v) && row[v] && row[v].type === "literal");
    const named = (outline && literal(/municipality(Name|Label)?$/i)) || literal(/name|label/i);
    if (named) return row[named].value;
    const iri = rowIri(vars, row, outline);
    return iri ? shorten(iri) : "";
}

function drawMap(vars, rows) {
    if (resultLayer) { resultLayer.remove(); resultLayer = null; }
    rowLayers = new Map();
    const wktVars = vars.filter((v) => rows.some((r) => isWktTerm(v, r[v])));
    if (!wktVars.length) {
        el.mapNote.textContent = "No geometry in these results. A column with geo:wktLiteral values (e.g. ?wkt) is drawn on the map.";
        return 0;
    }
    resultLayer = L.featureGroup();
    const outlineLayer = L.featureGroup(); // only used to know where the outlines are
    let drawn = 0, failed = 0;
    // Outlines go first: on the canvas later shapes lie on top and get the clicks.
    const drawRows = (geometryVars, outline) => rows.forEach((row, index) => {
        for (const v of geometryVars) {
            if (!isWktTerm(v, row[v])) continue;
            let geom;
            try { geom = parseWkt(row[v].value); } catch { failed++; continue; }
            const label = rowLabel(vars, row, outline);
            const iri = rowIri(vars, row, outline);
            for (const g of flatten(geom)) {
                const isLine = /LineString/.test(g.type);
                const layer = L.geoJSON(g, {
                    style: outline ? STYLE.outline : isLine ? STYLE.line : STYLE.polygon,
                    pointToLayer: (_, latlng) => L.circleMarker(latlng, { radius: 5, ...STYLE.polygon }),
                });
                // Leaflet inserts string content as HTML: pass a text node, since the
                // label comes from the query results (and #query= links run on load).
                if (label) layer.bindTooltip(document.createTextNode(label), { sticky: true });
                layer.bindPopup(() => popupContent(label, iri));
                layer.addTo(resultLayer);
                if (outline) layer.addTo(outlineLayer);
                if (!rowLayers.has(index)) rowLayers.set(index, []);
                rowLayers.get(index).push(layer);
                drawn++;
            }
        }
    });
    const outlineVars = wktVars.filter(isOutlineVar);
    drawRows(outlineVars, true);
    drawRows(wktVars.filter((v) => !isOutlineVar(v)), false);
    resultLayer.addTo(map);
    // With outlines, show their area: a river can run far beyond the municipality asked for.
    const focus = outlineLayer.getLayers().length ? outlineLayer : resultLayer;
    if (drawn) map.fitBounds(focus.getBounds(), { padding: [20, 20], maxZoom: 14 });
    el.mapNote.textContent = `${fmt(drawn)} geometr${drawn === 1 ? "y" : "ies"} drawn from ${wktVars.map((v) => "?" + v).join(", ")}` +
        (failed ? ` (${failed} could not be read)` : "") +
        (outlineVars.length ? ", with the outlines in navy" : "") + ". Click a shape for its identifier.";
    return drawn;
}

function popupContent(label, iri) {
    const div = document.createElement("div");
    if (label) { const b = document.createElement("strong"); b.textContent = label; div.append(b); }
    if (iri) {
        div.append(document.createElement("br"));
        div.append(iriLink(iri));
    }
    return div;
}

function zoomToRow(index) {
    const layers = rowLayers.get(index);
    if (!layers) return;
    const group = L.featureGroup(layers);
    map.fitBounds(group.getBounds(), { padding: [30, 30], maxZoom: 13 });
    layers[0].openPopup();
    document.getElementById("map").scrollIntoView({ behavior: "smooth", block: "center" });
}

// ---------------------------------------------------------------- table
function iriLink(iri) {
    const frag = document.createDocumentFragment();
    if (iri.startsWith(PROJECT_NS)) {
        // Project identifiers: show the resource's triples here, plus a link to the IRI itself.
        const a = document.createElement("a");
        a.href = "#";
        a.textContent = shorten(iri);
        a.title = `${iri}\nShow everything the data say about this resource`;
        a.addEventListener("click", (e) => { e.preventDefault(); describe(iri); });
        const ext = document.createElement("a");
        ext.href = iri;
        ext.target = "_blank";
        ext.rel = "noopener";
        ext.className = "ext";
        ext.textContent = "↗";
        ext.setAttribute("aria-label", `Open ${iri} in a new tab`);
        frag.append(a, " ", ext);
    } else if (/^https?:/.test(iri)) {
        const a = document.createElement("a");
        a.href = iri;
        a.target = "_blank";
        a.rel = "noopener";
        a.textContent = clip(shorten(iri), 60);
        a.title = iri;
        frag.append(a);
    } else {
        frag.append(shorten(iri));
    }
    return frag;
}

function cell(term, varName) {
    const td = document.createElement("td");
    if (!term) return td;
    if (term.type === "uri") {
        td.append(iriLink(term.value));
    } else if (term.type === "bnode") {
        td.textContent = `_:${term.value}`;
        td.className = "muted";
    } else if (isWktTerm(varName, term)) {
        const v = term.value.replace(/^<[^>]*>\s*/, "");
        td.textContent = v.length > 60 ? v.slice(0, 60) + "…" : v;
        td.className = "wkt";
    } else {
        td.textContent = term.value;
        const tag = term["xml:lang"] ? `@${term["xml:lang"]}` :
            (term.datatype && !/XMLSchema#(string|integer|decimal|double|boolean)$/.test(term.datatype)
                ? `^^${shorten(term.datatype)}` : "");
        if (tag) {
            const s = document.createElement("span");
            s.className = "tag";
            s.textContent = tag;
            td.append(" ", s);
        }
        if (/XMLSchema#(integer|decimal|double|float|long|int)$/.test(term.datatype || "")) td.className = "num";
    }
    return td;
}

function drawTable(vars, rows, hasMap) {
    el.table.replaceChildren();
    if (!vars.length) return;
    const thead = el.table.createTHead();
    const hr = thead.insertRow();
    if (hasMap) { const th = document.createElement("th"); const s = document.createElement("span"); s.className = "sr-only"; s.textContent = "Map"; th.append(s); hr.append(th); }
    for (const v of vars) {
        const th = document.createElement("th");
        th.scope = "col";
        th.textContent = "?" + v;
        hr.append(th);
    }
    const tbody = el.table.createTBody();
    rows.slice(0, MAX_ROWS_SHOWN).forEach((row, index) => {
        const tr = tbody.insertRow();
        if (hasMap) {
            const td = document.createElement("td");
            if (rowLayers.has(index)) {
                const b = document.createElement("button");
                b.type = "button";
                b.className = "zoom";
                b.textContent = "◎";
                b.title = "Show on the map";
                b.setAttribute("aria-label", `Show row ${index + 1} on the map`);
                b.addEventListener("click", () => zoomToRow(index));
                td.append(b);
            }
            tr.append(td);
        }
        for (const v of vars) tr.append(cell(row[v], v));
    });
}

// ---------------------------------------------------------------- CSV
let lastResult = null;
function csvValue(term) {
    if (!term) return "";
    const s = term.type === "bnode" ? `_:${term.value}` : term.value;
    return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}
function downloadCsv() {
    if (!lastResult) return;
    const { vars, rows } = lastResult;
    const lines = [vars.join(",")].concat(rows.map((r) => vars.map((v) => csvValue(r[v])).join(",")));
    const blob = new Blob([lines.join("\r\n") + "\r\n"], { type: "text/csv;charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "fair-bc250-mg-results.csv";
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

// ---------------------------------------------------------------- running
let running = false;
let rerunPending = false; // the editor changed (e.g. a new name) while a query was running
let stopTimer = null;

// Oxigraph reports positions as "line:column" (1-based). Shift the line numbers back
// by the PREFIX lines added in front, so that they point at the user's own text.
function userPositions(message, addedLines) {
    if (!addedLines) return message;
    return message.replace(/\b(\d+):(\d+)\b/g, (whole, line, col) =>
        Number(line) > addedLines ? `${Number(line) - addedLines}:${col}` : whole);
}

async function run() {
    if (running) { rerunPending = true; return; }
    rerunPending = false;
    const { sparql, addedLines } = addMissingPrefixes(el.editor.value);
    running = true;
    el.run.disabled = true;
    el.summary.className = "";
    el.summary.textContent = "Running…";
    stopTimer = setTimeout(() => { el.stop.hidden = false; }, 1500);
    try {
        await ready;
        const res = await query(sparql);
        if (rerunPending) return; // superseded: the newer query runs next (see finally)
        const json = res.json;
        if (typeof json.boolean === "boolean") {
            lastResult = { vars: ["result"], rows: [{ result: { type: "literal", value: String(json.boolean) } }] };
        } else {
            lastResult = { vars: json.head.vars || [], rows: json.results.bindings };
        }
        const { vars, rows } = lastResult;
        const drawn = drawMap(vars, rows);
        drawTable(vars, rows, drawn > 0);
        el.summary.textContent = `${fmt(rows.length)} result${rows.length === 1 ? "" : "s"} in ${secs(res.ms)}` +
            (rows.length > MAX_ROWS_SHOWN ? ` — the table shows the first ${fmt(MAX_ROWS_SHOWN)}; the map and the CSV have all of them.` : ".");
        el.csv.disabled = rows.length === 0;
    } catch (err) {
        if (rerunPending) return;
        lastResult = null;
        el.csv.disabled = true;
        el.table.replaceChildren();
        drawMap([], []);
        el.summary.className = "error";
        const message = userPositions(err.message, addedLines);
        el.summary.textContent = /^stopped/.test(message) ? "Query stopped." : `Query error: ${message}`;
    } finally {
        clearTimeout(stopTimer);
        el.stop.hidden = true;
        running = false;
        el.run.disabled = false;
        if (rerunPending) run();
    }
}

async function stop() {
    rerunPending = false; // "Stop" cancels a queued re-run too
    // A running query cannot be interrupted: restart the engine and reload the data.
    worker.terminate();
    for (const [, p] of pending) p.reject(new Error("stopped by the user."));
    pending.clear();
    startWorker();
    const start = performance.now();
    await loadStore();
    setStatus(`Ready again (data reloaded in ${secs(performance.now() - start)}).`);
}

function describe(iri) {
    el.example.value = "";
    showExample(null);
    const geometry = iri.startsWith(PREFIXES.mun) ? "?outline" : "?wkt";
    el.editor.value =
`# Everything the data say about one resource (outgoing and incoming triples)
PREFIX geo: <http://www.opengis.net/ont/geosparql#>

SELECT ?direction ?property ?value ${geometry} WHERE {
  { <${iri}> ?property ?value . BIND ("out" AS ?direction)
    OPTIONAL { ?value geo:asWKT ${geometry} } }
  UNION
  { ?value ?property <${iri}> . BIND ("in" AS ?direction) }
}
ORDER BY DESC(?direction) ?property
LIMIT 1000`;
    run();
    el.editor.scrollIntoView({ behavior: "smooth", block: "start" });
}

// ---------------------------------------------------------------- examples
function showExample(ex) {
    el.exampleDesc.textContent = ex ? ex.description : "Your own query. Pick an example to start from one.";
    const exParams = (ex && ex.params) || [];
    el.paramRow.hidden = !exParams.length;
    el.params.forEach(({ field, label, input }, i) => {
        const p = exParams[i];
        field.hidden = !p;
        if (!p) return;
        label.textContent = p.label;
        input.value = p.default;
        input.setAttribute("list", `list-${p.list}`);
    });
    if (ex) el.editor.value = fillTemplate(ex);
}

function fillTemplate(ex) {
    // {{NAME}} takes the first field and {{NAME2}} the second. A replacer function, so
    // that "$&", "$'" etc. in the name are not special patterns.
    const names = (ex.params || []).map((p, i) => el.params[i].input.value.trim() || p.default);
    return ex.query.replace(/\{\{NAME(2?)\}\}/g, (_, second) => sparqlString(names[second ? 1 : 0]));
}

function currentExample() {
    return EXAMPLES.find((e) => e.id === el.example.value) || null;
}

for (const ex of EXAMPLES) {
    const opt = document.createElement("option");
    opt.value = ex.id;
    opt.textContent = ex.title;
    el.example.append(opt);
}
const custom = document.createElement("option");
custom.value = "";
custom.textContent = "(your own query)";
el.example.append(custom);

el.example.addEventListener("change", () => {
    showExample(currentExample());
    if (currentExample()) run();
});
for (const { input } of el.params) {
    input.addEventListener("change", () => {
        const ex = currentExample();
        if (ex) { el.editor.value = fillTemplate(ex); run(); }
    });
    input.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); input.dispatchEvent(new Event("change")); } });
}
el.editor.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); run(); }
});
el.editor.addEventListener("input", () => { if (el.example.value) { el.example.value = ""; el.exampleDesc.textContent = "Edited query."; el.paramRow.hidden = true; } });
el.run.addEventListener("click", run);
el.stop.addEventListener("click", stop);
el.addStreams.addEventListener("click", addStreams);
el.csv.addEventListener("click", downloadCsv);
el.copyLink.addEventListener("click", async () => {
    const url = new URL(location.href);
    url.hash = "query=" + encodeURIComponent(el.editor.value);
    history.replaceState(null, "", url);
    try {
        await navigator.clipboard.writeText(url.href);
        el.copyLink.textContent = "Link copied";
    } catch {
        el.copyLink.textContent = "Link in the address bar";
    }
    setTimeout(() => (el.copyLink.textContent = "Copy link to this query"), 2500);
});

// Fill the name suggestions (river names, features with gazetteer links, municipalities).
async function fillLists() {
    const lists = {
        rivers: `PREFIX wbo: <${PREFIXES.wbo}> PREFIX rdfs: <${PREFIXES.rdfs}>
                 SELECT DISTINCT ?n WHERE { ?f a wbo:River ; rdfs:label ?n } ORDER BY ?n`,
        linked: `PREFIX wbo: <${PREFIXES.wbo}> PREFIX rdfs: <${PREFIXES.rdfs}>
                 SELECT DISTINCT ?n WHERE { ?f wbo:externalClassification ?c ; rdfs:label ?n } ORDER BY ?n`,
        municipalities: `PREFIX edgv: <${PREFIXES.edgv}>
                 SELECT DISTINCT ?n WHERE { ?m edgv:geocodigo ?c ; edgv:nome ?n } ORDER BY ?n`,
    };
    for (const [id, q] of Object.entries(lists)) {
        try {
            const res = await query(q);
            const dl = $(`list-${id}`);
            dl.replaceChildren(...res.json.results.bindings.map((b) => {
                const o = document.createElement("option");
                o.value = b.n.value;
                return o;
            }));
        } catch { /* suggestions are optional */ }
    }
}

// ---------------------------------------------------------------- start
async function main() {
    el.source.textContent = LOCAL ? "local files (?data=local)" : `GitHub, ${REF}`;
    el.source.title = BASE;
    // Initial query: from a shared link (#query=...) or the first example.
    const hash = new URLSearchParams(location.hash.slice(1));
    if (hash.get("query")) {
        el.example.value = "";
        showExample(null);
        el.editor.value = hash.get("query");
    } else {
        el.example.value = EXAMPLES[0].id;
        showExample(EXAMPLES[0]);
    }
    try {
        startWorker();
        const t0 = performance.now();
        fileBytes = await download(params.get("streams") === "1" ? [...FILES, ...STREAM_FILES] : FILES);
        const tDownload = performance.now() - t0;
        const totalBytes = fileBytes.reduce((a, f) => a + f.bytes.length, 0);
        const t1 = performance.now();
        const info = await loadStore();
        const tLoad = performance.now() - t1;
        setStatus(`Ready: ${fmt(info.triples)} triples from ${fileBytes.length} files (${mb(totalBytes)}). ` +
            `Download ${secs(tDownload)}, loading ${secs(tLoad)}.` +
            (fileBytes.some((f) => f.name === "municipalities_mg.ttl") ? "" :
                " This version of the data has no municipalities, so the examples about them find none."));
        window.__loadTimes = { downloadMs: tDownload, loadMs: tLoad, triples: info.triples, bytes: totalBytes, files: [...loadLog] };
        el.run.disabled = false;
        el.addStreams.hidden = params.get("streams") === "1";
        await run();
        fillLists();
    } catch (err) {
        setStatus(`Could not load the data: ${err.message}. Check your connection and reload the page.`);
    }
}
main();
