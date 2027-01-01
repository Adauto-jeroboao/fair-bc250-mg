// SPARQL engine worker: holds the Oxigraph store so that loading and querying
// never freeze the page. Messages in:  {type: "load", files: [{name, bytes}], add}   (add: keep what is loaded)
//                                      {type: "query", id, sparql}
// Messages out: {type: "loaded", name, triples, ms} / {type: "ready", triples}
//               {type: "result", id, kind, json, ms} / {type: "error", id?, message}
import init, { Store } from "https://cdn.jsdelivr.net/npm/oxigraph@0.5.14/web.js";

const ready = init(); // compiles the WebAssembly module once
let store = null;

// IRIs, strings and comments, matched left to right so that a '#' inside an IRI
// (namespaces such as .../ontology#) is not taken for the start of a comment.
const SPARQL_TOKENS = /<[^<>"{}|^`\\\s]*>|"""[\s\S]*?"""|'''[\s\S]*?'''|"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*'|#[^\n]*/g;

function queryKind(sparql) {
    // Strip IRIs, strings, comments and the prologue to find the query form.
    const body = sparql
        .replace(SPARQL_TOKENS, (t) => (t[0] === "<" ? "<>" : " "))
        .replace(/\b(PREFIX|BASE)\s+[^\s]*\s*<>/gi, " ");
    const m = body.match(/\b(SELECT|ASK|CONSTRUCT|DESCRIBE)\b/i);
    return m ? m[1].toUpperCase() : "SELECT";
}

function termToJson(t) {
    if (t.termType === "NamedNode") return { type: "uri", value: t.value };
    if (t.termType === "BlankNode") return { type: "bnode", value: t.value };
    const out = { type: "literal", value: t.value };
    if (t.language) out["xml:lang"] = t.language;
    else if (t.datatype) out.datatype = t.datatype.value;
    return out;
}

self.onmessage = async (event) => {
    const msg = event.data;
    try {
        await ready;
        if (msg.type === "load") {
            if (!msg.add || !store) store = new Store();
            for (const file of msg.files) {
                const start = performance.now();
                const before = store.size;
                store.load(file.bytes, {
                    format: "text/turtle",
                    base_iri: file.url,
                    no_transaction: true,
                });
                self.postMessage({
                    type: "loaded",
                    name: file.name,
                    triples: store.size - before,
                    ms: performance.now() - start,
                });
            }
            self.postMessage({ type: "ready", triples: store.size });
        } else if (msg.type === "query") {
            if (!store) throw new Error("The data are not loaded yet.");
            const start = performance.now();
            const kind = queryKind(msg.sparql);
            let json;
            if (kind === "CONSTRUCT" || kind === "DESCRIBE") {
                // Graph results are shown as a three-column table.
                const quads = store.query(msg.sparql);
                json = {
                    head: { vars: ["subject", "predicate", "object"] },
                    results: {
                        bindings: quads.map((q) => ({
                            subject: termToJson(q.subject),
                            predicate: termToJson(q.predicate),
                            object: termToJson(q.object),
                        })),
                    },
                };
            } else {
                json = JSON.parse(store.query(msg.sparql, { results_format: "json" }));
            }
            self.postMessage({ type: "result", id: msg.id, kind, json, ms: performance.now() - start });
        }
    } catch (err) {
        self.postMessage({ type: "error", id: msg.id, message: String(err && err.message ? err.message : err) });
    }
};
