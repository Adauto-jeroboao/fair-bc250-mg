"""Compare every published vertex with the IBGE download, digit by digit.

In:  data/raw/CCAR_BC250_2025_hid_massa_dagua_a.gml
     data/raw/CCAR_BC250_2025_hid_trecho_drenagem_l.geojson
     data/raw/CCAR_BC250_2025_lml_municipio_a.gml, CCAR_BC250_2025_lml_unidade_federacao_a.gml
     data/processed/waterbodies_mg.ttl, municipalities_mg.ttl, streams_mg.ttl, stream_features_mg.ttl

Coordinates are compared as decimal numbers taken from the text of the files, so no
floating point is involved. The water features are compared with their own parts.
Shares no geometry code with the pipeline. Stops with an error at any difference.
"""
import re
import sys
from collections import defaultdict

import config

NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


def norm(text):
    """Decimal text without trailing zeros, so that -16.50 equals -16.5."""
    return text.rstrip("0").rstrip(".") if "." in text else text


def numbers(text):
    return [norm(n) for n in NUMBER.findall(text)]


def ibge_polygons(layer="hid_massa_dagua_a", key=None):
    """gml:id number (or the value of the element key) -> coordinates in the order of the GML
    (lat lon, ring by ring)."""
    name = "BC250_2025_" + layer
    text = (config.RAW / f"CCAR_{name}.gml").read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(rf'<CCAR:{name} gml:id="[^"]*\.(\d+)">(.*?)</CCAR:{name}>', text, re.S):
        local = re.search(rf"<CCAR:{key}>([^<]*)<", m[2])[1] if key else m[1]
        out[local] = [n for ring in re.findall(r"<gml:posList[^>]*>([^<]*)<", m[2]) for n in numbers(ring)]
    return out


def ibge_lines(wanted):
    """Feature number -> coordinates swapped to lat lon."""
    text = (config.RAW / "CCAR_BC250_2025_hid_trecho_drenagem_l.geojson").read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r'"id"\s*:\s*"[^"]*\.(\d+)"\s*,\s*"geometry"\s*:\s*\{(.*?)\}', text, re.S):
        if m[1] in wanted:
            n = numbers(m[2][m[2].index("["):])
            out[m[1]] = [c for lon, lat in zip(n[::2], n[1::2]) for c in (lat, lon)]
    return out


def published(name):
    """Geometry IRI (local part) -> WKT coordinates, and feature -> its parts."""
    text = (config.PROCESSED / name).read_text(encoding="utf-8")
    prefixes = dict(re.findall(r"@prefix (\w*): <([^>]+)>", text))
    wkt, parts = {}, defaultdict(list)
    for block in re.split(r"\n\n+", text):
        subject = block.split(None, 1)[0] if block.strip() else ""
        prefix, _, local = subject.partition(":")
        iri = subject.strip("<>") if subject.startswith("<") else prefixes.get(prefix, "") + local
        iri = iri.removeprefix("https://w3id.org/fair-bc250-mg/")
        m = re.search(r'geo:asWKT "<[^>]*> ([^"]*)"', block)
        if m:
            wkt[iri] = m[1]
        m = re.search(r"wbo:hasPart ([^;]*?)(?: ;| \.\s*$)", block, re.S)
        if m:
            parts[iri] = [p.strip() for p in m[1].split(",")]
    return wkt, parts


def compare(name, ours, source):
    vertices = differ = 0
    for key, coords in ours.items():
        vertices += len(coords) // 2
        if source.get(key) != coords:
            differ += 1
            if differ <= 3:
                print(f"  differs: {name} {key}", coords[:4], (source.get(key) or [])[:4])
    print(f"{name}: {len(ours)} geometries, {vertices} vertices, {differ} geometries differ")
    return differ


def compare_features(name, features, parts, folder, members_of):
    """Each feature must be exactly the collection of the geometries of its parts."""
    wrong = vertices = 0
    for key, text in features.items():
        members = []
        for p in parts[members_of + key]:
            prefix, _, local = p.partition(":")
            members.append(folder[prefix][local])
        n = sum(len(numbers(m)) for m in members)
        vertices += n // 2
        if not members or len(numbers(text)) != n or not all(m in text for m in members):
            wrong += 1
            if wrong <= 3:
                print("  differs: feature", key)
    print(f"{name}: {len(features)} geometries, {vertices} vertices, {wrong} differ from their parts")
    return wrong


def main():
    wkt, parts = {}, {}
    for name in ("waterbodies_mg.ttl", "streams_mg.ttl", "stream_features_mg.ttl"):
        w, p = published(name)
        wkt.update(w)
        parts.update(p)
    layers = defaultdict(dict)
    for iri, text in wkt.items():
        folder, _, local = iri.rpartition("/")
        layers[folder][local] = text
    water, lines, features = (layers[n] for n in ("geometry", "drainage-geometry", "feature-geometry"))
    stream_lines, streams = layers["stream-geometry"], layers["stream-feature-geometry"]
    if not (water and lines and features and stream_lines and streams):
        sys.exit("a layer is missing from the published file")

    bad = compare("water bodies", {k: numbers(v) for k, v in water.items()}, ibge_polygons())
    source = ibge_lines(lines.keys() | stream_lines.keys())
    bad += compare("drainage lines", {k: numbers(v) for k, v in lines.items()}, source)
    bad += compare("streams, lines", {k: numbers(v) for k, v in stream_lines.items()}, source)
    if lines.keys() & stream_lines.keys():
        sys.exit("a drainage line is in both files")

    text = (config.PROCESSED / "municipalities_mg.ttl").read_text(encoding="utf-8")
    municipalities = {code: numbers(w) for code, w in re.findall(
        r'^mungeom:(\d+) [^"]*?geo:asWKT "<[^>]*> ([^"]*)"', text, re.S | re.M)}
    if len(municipalities) != 853:
        sys.exit(f"{len(municipalities)} municipalities in the published file, expected 853")
    bad += compare("municipalities", municipalities, ibge_polygons("lml_municipio_a", "geocodigo"))
    state = dict(re.findall(r'^stategeom:(\d+) [^"]*?geo:asWKT "<[^>]*> ([^"]*)"', text, re.S | re.M))
    if list(state) != ["31"]:
        sys.exit("the state boundary is missing from the published file")
    bad += compare("state", {k: numbers(v) for k, v in state.items()},
                   ibge_polygons("lml_unidade_federacao_a", "geocodigo"))

    folder = {"wb": water, "ds": lines, "st": stream_lines}
    wrong = compare_features("water features", features, parts, folder, "feature/")
    wrong += compare_features("streams, whole", streams, parts, folder, "stream-feature/")

    if bad or wrong:
        sys.exit("some published geometry differs from the source")
    print("OK: every published vertex is the one IBGE publishes")


if __name__ == "__main__":
    main()
