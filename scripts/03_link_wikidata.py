"""Link water features to Wikidata and read their type from Wikidata and GeoNames.

The IBGE data has no type for some polygons (tipoMassaDagua = Desconhecido),
among them the large Furnas and Tres Marias reservoirs. This script finds, for
every named water feature, the Wikidata item of the same name near it, and
records what Wikidata (P31) and GeoNames (feature code) say the item is.
04_to_rdf.py turns that into wbo:ExternalClassification nodes; the ontology
derives the feature class only when the two sources agree.

Steps (every download is cached under data/raw/external/, so a rerun is offline
and repeatable; --refresh downloads again):
  1. Wikidata search API, once per named feature: the specific name, items
     with a GeoNames id (haswbstatement:P1566), near the feature (nearcoord).
     The query service (WDQS) is not used: it is rate-limited to one request a
     minute while this was written. Searches are spaced SEARCH_PAUSE_S apart.
  2. Wikidata API: labels, aliases, coordinates, P31, P1566 and the current
     revision id of every candidate. The revision id goes into the provenance,
     so anyone can open exactly the version we read.
  3. Match: same specific name (generic words such as "Represa de", "Lagoa",
     "Rio" removed; flowing vs standing generic must agree), a coordinate
     within MAX_DISTANCE_M of the feature's geometry, and a GeoNames record
     of class H (hydrographic): towns often carry the name of their river.
     Nearest such item wins.
  4. GeoNames: the feature code of each candidate's GeoNames record
     (sws.geonames.org RDF, one record at a time).

In:  data/interim/waterbodies_mg.csv, data/interim/drainage_mg.csv
Out: data/interim/wikidata_links.csv (one row per linked water feature)
"""
import argparse
import hashlib
import importlib
import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import geopandas as gpd
import pandas as pd
import shapely
from rdflib import Graph, URIRef

import config

to_rdf = importlib.import_module("04_to_rdf")

EXTERNAL = config.RAW / "external"
OUT = config.INTERIM / "wikidata_links.csv"
USER_AGENT = "fair-bc250-mg/0.1"
API = "https://www.wikidata.org/w/api.php"

MAX_DISTANCE_M = 10_000
MAX_SEARCH_KM = 150
SEARCH_PAUSE_S = 6                       # the search API allows about 10 requests a minute
METRIC_CRS = "EPSG:5880"                 # SIRGAS 2000 / Brazil Polyconic
LANGS = ("pt", "pt-br", "en")

# Generic words, by kind. A name is reduced to its specific part; the kinds
# must not contradict (a "Rio Grande" is not a "Lagoa Grande").
FLOWING = {"rio", "ribeirao", "corrego", "riacho", "river", "stream", "creek", "brook"}
STANDING = {"lago", "lagoa", "represa", "repressa", "acude", "reservatorio", "barragem",
            "lake", "reservoir", "lagoon", "pond", "dam"}
OTHER_WORDS = {"de", "do", "da", "dos", "das", "of", "the", "e"}


# --------------------------------------------------------------- download helpers

def http_get(url, accept=None, tries=5):
    headers = {"User-Agent": USER_AGENT}
    if accept:
        headers["Accept"] = accept
    req = urllib.request.Request(url, headers=headers)
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as err:
            if err.code not in (429, 503) or attempt == tries - 1:
                raise
            wait = int(err.headers.get("Retry-After") or 65)
            print(f"  {err.code}, waiting {wait} s")
            time.sleep(wait)


def cached(path, fetch, refresh):
    if path.exists() and not refresh:
        return path.read_bytes()
    data = fetch()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    time.sleep(1)  # be polite to the public services
    return data


def retrieval_log(refresh):
    """Time of the first download; kept unless --refresh."""
    log = EXTERNAL / "retrieved.json"
    if log.exists() and not refresh:
        return json.loads(log.read_text())["retrieved"]
    stamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(json.dumps({"retrieved": stamp}))
    return stamp


# --------------------------------------------------------------- features and names

def words(name):
    text = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode().lower()
    return re.findall(r"[a-z0-9]+", text)


def split_name(name):
    """('standing' | 'flowing' | None, specific part).

    The generic word is the one that leads the name ("Córrego Lagoa Grande" is
    a stream named "Lagoa Grande") or, in English labels, the one that ends it
    ("Doce River"). Only leading and trailing generic words are removed."""
    ws = words(name)
    kinds = FLOWING | STANDING
    kind = None
    if ws and ws[0] in kinds:
        kind, ws = ws[0], ws[1:]
    elif ws and ws[-1] in kinds:
        kind, ws = ws[-1], ws[:-1]
    if kind:
        kind = "flowing" if kind in FLOWING else "standing"
    specific = " ".join(w for w in ws if w not in OTHER_WORDS)
    return kind, specific


def compatible(a, b):
    return a is None or b is None or a == b


def feature_table():
    state = to_rdf.load_state()
    water = to_rdf.load(to_rdf.IN_CSV, state)
    drainage = to_rdf.load(to_rdf.DRAINAGE_CSV, state)
    _, features = to_rdf.group_features(water, drainage)
    wb = {r.fid: r for r in water.itertuples(index=False)}
    ds = {r.fid: r for r in drainage.itertuples(index=False)}
    rows = []
    for iri, polys, lines in features:
        parts = [wb[f] for f in polys] + [ds[f] for f in lines]
        names = sorted({p.nome for p in parts if pd.notna(p.nome)})
        if names:
            types = pd.Series([wb[f].tipomassadagua if pd.notna(wb[f].tipomassadagua) else "unknown"
                               for f in polys], dtype=object).value_counts()
            ibge = ", ".join(f"{t} ×{n}" for t, n in types.items())
            ibge += (", " if ibge else "") + (f"{len(lines)} drainage lines" if lines else "")
            rows.append((iri.rsplit("/", 1)[-1], names, ibge.strip(", "),
                         shapely.union_all([p.geometry for p in parts])))
    gdf = gpd.GeoDataFrame(rows, columns=["feature", "names", "ibge_parts", "geometry"], crs=config.CRS)
    print(f"{len(features)} water features, {len(gdf)} with a name")
    return gdf


# --------------------------------------------------------------- 1. search

def search(features, refresh):
    """Feature -> candidate QIDs. Cached in one JSON file, saved as it goes."""
    path = EXTERNAL / "wikidata" / "search.json"
    cache = {} if refresh or not path.exists() else json.loads(path.read_text(encoding="utf-8"))

    def save(c):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(c, ensure_ascii=False, indent=0), encoding="utf-8")
    metric = features.to_crs(METRIC_CRS)
    found = {}
    for i, (f, names, geom, mgeom) in enumerate(zip(features.feature, features.names,
                                                     features.geometry, metric.geometry)):
        point = geom.representative_point()
        mpoint = gpd.GeoSeries([point], crs=config.CRS).to_crs(METRIC_CRS).iloc[0]
        reach = mpoint.hausdorff_distance(mgeom) + MAX_DISTANCE_M
        radius = min(MAX_SEARCH_KM, max(10, round(reach / 1000) + 1))
        qids = set()
        for name in names:
            specific = split_name(name)[1]
            if not specific:
                continue
            q = f"{specific} haswbstatement:P1566 nearcoord:{radius}km,{point.y:.4f},{point.x:.4f}"
            if q not in cache:
                url = API + "?" + urllib.parse.urlencode({
                    "action": "query", "list": "search", "srsearch": q, "srlimit": 20,
                    "srprop": "", "format": "json"})
                for attempt in range(6):
                    data = json.loads(http_get(url))
                    if "query" in data:
                        break
                    # throttled or busy: the API answers 200 with an error body
                    save(cache)
                    print(f"  API error {data.get('error', {}).get('code')}, waiting 60 s")
                    time.sleep(60)
                else:
                    raise RuntimeError(f"search failed: {data}")
                cache[q] = [r["title"] for r in data["query"]["search"]]
                time.sleep(SEARCH_PAUSE_S)
                if len(cache) % 10 == 0:
                    save(cache)
                if len(cache) % 100 == 0:
                    print(f"  searched {i + 1}/{len(features)} features")
            qids |= set(cache[q])
        found[f] = qids
    save(cache)
    print(f"search: {sum(map(len, found.values()))} candidates for {len(found)} features")
    return found


# --------------------------------------------------------------- 2. Wikidata items

def fetch_entities(qids, refresh):
    info = {}
    qids = sorted(set(qids), key=lambda q: int(q[1:]))
    for i in range(0, len(qids), 50):
        batch = qids[i:i + 50]
        key = hashlib.sha1("|".join(batch).encode()).hexdigest()[:12]  # the exact batch
        path = EXTERNAL / "wikidata" / f"entities_{key}.json"
        url = API + "?" + urllib.parse.urlencode({
            "action": "wbgetentities", "ids": "|".join(batch),
            "props": "info|claims|labels|aliases", "languages": "|".join(LANGS), "format": "json"})
        data = json.loads(cached(path, lambda: http_get(url), refresh))
        retrieved = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).replace(microsecond=0).isoformat()
        for qid, e in data["entities"].items():
            claims = e.get("claims", {})

            def values(p):
                return [c["mainsnak"]["datavalue"]["value"] for c in claims.get(p, [])
                        if c["mainsnak"].get("datavalue")]
            labels = {v["value"] for v in e.get("labels", {}).values()}
            labels |= {a["value"] for vs in e.get("aliases", {}).values() for a in vs}
            info[qid] = {"revision": e.get("lastrevid"), "retrieved": retrieved,
                         "label": (e.get("labels", {}).get("pt") or e.get("labels", {}).get("en") or {}).get("value"),
                         "names": labels,
                         "coords": [(v["longitude"], v["latitude"]) for v in values("P625")],
                         "p31": ";".join(v["id"] for v in values("P31")),
                         "geonames_id": ";".join(values("P1566"))}
    return info


# --------------------------------------------------------------- 3. match

def match(features, found, info, code_of):
    """Nearest item with the same specific name whose GeoNames record is a
    hydrographic feature (class H). Towns and municipalities often share the
    name of their river or lake and are close to it, so the name and the
    distance alone are not enough."""
    metric = features.to_crs(METRIC_CRS).set_index("feature")
    out = []
    for f, names in zip(features.feature, features.names):
        fgeom = metric.loc[f, "geometry"]
        hits = []
        for qid in found.get(f, ()):
            item = info.get(qid)
            if not item or not item["coords"]:
                continue
            pts = gpd.GeoSeries(gpd.points_from_xy(*zip(*item["coords"])), crs=config.CRS).to_crs(METRIC_CRS)
            d = min(fgeom.distance(p) for p in pts)
            if d > MAX_DISTANCE_M:
                continue
            for label in item["names"]:
                wd_kind, wd_specific = split_name(label)
                for name in names:
                    kind, specific = split_name(name)
                    if specific and specific == wd_specific and compatible(kind, wd_kind):
                        hits.append((d, qid, name))
        best = next((h for h in sorted(hits) if (code_of(h[1]) or "").startswith("H.")), None)
        if best:
            same = sum(1 for q in found.get(f, ()) if q in info and any(
                split_name(lb)[1] == split_name(best[2])[1] for lb in info[q]["names"]))
            out.append({"feature": f, "qid": best[1], "wikidata_label": info[best[1]]["label"],
                        "ibge_name": best[2], "distance_m": round(best[0]), "candidates": same})
    df = pd.DataFrame(out)
    # One item describes one feature: when several features match the same
    # item (an alias of one lake is the name of another), the nearest keeps it.
    many = df.qid.duplicated(keep=False)
    if many.any():
        print("  item matched by several features, nearest kept:")
        print(df[many].sort_values(["qid", "distance_m"]).to_string(index=False))
    df = df.sort_values("distance_m").drop_duplicates("qid").sort_values("feature")
    print(f"matched {len(df)} features to {df.qid.nunique()} Wikidata items")
    return df


# --------------------------------------------------------------- 4. GeoNames

GN = "https://www.geonames.org/ontology#"


def geonames_code(gid, refresh):
    path = EXTERNAL / "geonames" / f"{gid}.rdf"
    url = f"https://sws.geonames.org/{gid}/about.rdf"
    try:
        data = cached(path, lambda: http_get(url, "application/rdf+xml"), refresh)
    except Exception as err:  # deleted or unreachable record
        print("  GeoNames", gid, "not read:", err)
        return None
    g = Graph().parse(data=data, format="xml")
    # GeoNames records use http for the predicate and https for the code values
    # Keep only the code (H.LK), whichever namespace the value uses.
    codes = {str(o).rsplit("#", 1)[-1] for ns in ("http://www.geonames.org/ontology#", GN)
             for o in g.objects(None, URIRef(ns + "featureCode"))}
    return codes.pop() if len(codes) == 1 else None


# --------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--refresh", action="store_true", help="download again instead of using the cache")
    refresh = ap.parse_args().refresh

    retrieved = retrieval_log(refresh)
    features = feature_table()
    found = search(features, refresh)
    info = fetch_entities({q for qs in found.values() for q in qs}, refresh)
    def code_of(qid):
        gid = info[qid]["geonames_id"].split(";")[0]
        return geonames_code(gid, refresh) if gid else None

    links = match(features, found, info, code_of)
    links["revision"] = links.qid.map(lambda q: info[q]["revision"])
    links["p31"] = links.qid.map(lambda q: info[q]["p31"])
    links["geonames_id"] = links.qid.map(lambda q: info[q]["geonames_id"].split(";")[0] or None)
    links["geonames_code"] = links.qid.map(code_of)
    links["retrieved"] = links.qid.map(lambda q: info[q]["retrieved"])
    links.sort_values("feature").to_csv(OUT, index=False)
    print(f"{len(links)} links, {links.geonames_code.notna().sum()} with a GeoNames code -> {OUT}")
    write_review(links, features)


# --------------------------------------------------------------- 5. review page

REVIEW = config.ROOT / "docs" / "wikidata-links.md"
TYPE_NAMES = {"Q131681": "reservoir", "Q23397": "lake", "Q4022": "river"}


def agreement(row):
    p31 = row.p31.split(";")
    for evidence, (feature_class, qid, codes) in to_rdf.GAZETTEER_TYPES.items():
        if qid in p31 and row.geonames_code in codes:
            return TYPE_NAMES[qid]
    return "disagree"


def write_review(links, features):
    """docs/wikidata-links.md: every link with clickable sources, for a person to check."""
    df = links.merge(features[["feature", "ibge_parts"]], on="feature", how="left")
    df["result"] = df.apply(agreement, axis=1)
    order = {"disagree": 0, "reservoir": 1, "lake": 2, "river": 3}
    df = df.sort_values(["result", "ibge_name"], key=lambda c: c.map(order) if c.name == "result" else c)

    def wd(q):
        return f"[{q}](https://www.wikidata.org/wiki/{q})"

    def p31(v):
        return " ".join(f"[{q}](https://www.wikidata.org/wiki/{q})" for q in v.split(";"))

    md = ["# Wikidata and GeoNames links: list to check", "",
          f"Generated by `scripts/03_link_wikidata.py` from `data/interim/wikidata_links.csv`. "
          f"Sources read on {links.retrieved.iloc[0][:10]}.", "",
          "How to check a row:",
          "1. **Feature**: our IRI (does not resolve yet; the URI scheme is pending). The IBGE parts say what IBGE recorded.",
          "2. **Wikidata**: the item now. **Revision**: exactly the version we read (the one in the provenance).",
          "3. **P31**: what Wikidata says the item is (Q131681 reservoir, Q23397 lake, Q4022 river).",
          "4. **GeoNames**: the record the Wikidata item cites; the feature code is on its page "
          "([code list](https://www.geonames.org/export/codes.html)).",
          "5. **Result**: the type we take only when both agree; `disagree` means no type is taken from them.",
          "",
          f"Total: {len(df)} links. " + ", ".join(f"{k}: {v}" for k, v in df.result.value_counts().items()) + ".",
          "",
          "| Result | IBGE name | Feature | IBGE parts | Wikidata | Revision | P31 | GeoNames | Code | Distance (m) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in df.itertuples(index=False):
        md.append(" | ".join([
            "", f"**{r.result}**" if r.result == "disagree" else r.result, r.ibge_name,
            f"[{r.feature}](https://w3id.org/fair-bc250-mg/feature/{r.feature})", r.ibge_parts,
            f"{wd(r.qid)} {r.wikidata_label}",
            f"[{r.revision}](https://www.wikidata.org/w/index.php?title={r.qid}&oldid={r.revision})",
            p31(r.p31),
            f"[{r.geonames_id}](https://www.geonames.org/{r.geonames_id})", r.geonames_code,
            str(r.distance_m), ""]).strip())
    REVIEW.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"review page -> {REVIEW}")


if __name__ == "__main__":
    main()
