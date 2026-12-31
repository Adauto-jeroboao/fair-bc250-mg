"""
01_fetch_ibge_wfs.py
--------------------
Downloads IBGE WFS layers for the FAIRification project into data/raw/
(not in git; 10_original_data.py copies the original data into data/original/).

For the water bodies, the Minas Gerais state boundary and its municipalities it writes:
    <layer>.xsd    the schema  (DescribeFeatureType)
    <layer>.gml    the raw data, GML 3.2 (the original data)
    <layer>.csv    the same data, flat, geometry as WKT
The drainage lines (~185,000 in the bounding box) are fetched as GeoJSON only.

Standard library only. No pip install, no GDAL.

Usage:
    python 01_fetch_ibge_wfs.py               all layers
    python 01_fetch_ibge_wfs.py --drainage    only the drainage lines
    python 01_fetch_ibge_wfs.py --layer <name> only one layer of LAYERS
    python 01_fetch_ibge_wfs.py --list [text] list the layers of the WFS
"""

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

# ----------------------------------------------------------------- settings

BASE = "https://geoservicos.ibge.gov.br/geoserver/ows"
OUTDIR = str(Path(__file__).resolve().parent.parent / "data" / "raw")

# Add or remove layers here. Each one is handled independently.
# Names verified against the server's capabilities document (2026-09).
# BC250 layer names carry the edition year - there is no unversioned name.
# Value = extra request parameters for that layer.
LAYERS = {
    # water bodies, polygons, in a box around Minas Gerais (clipped later)
    "CCAR:BC250_2025_hid_massa_dagua_a":
        {"bbox": "-23.0,-51.1,-14.2,-39.8,urn:ogc:def:crs:EPSG::4674"},
    # state boundary of Minas Gerais, used for the clip
    "CCAR:BC250_2025_lml_unidade_federacao_a":
        {"CQL_FILTER": "sigla='MG'"},
    # the 853 municipalities of Minas Gerais (IBGE codes that start with 31)
    "CCAR:BC250_2025_lml_municipio_a":
        {"CQL_FILTER": "geocodigo LIKE '31%'"},
}

# Drainage lines (Trecho_Drenagem): ~185,000 in the MG box, so they are
# fetched as GeoJSON only (no GML/CSV copy) in larger pages, then reduced in
# 02_clip_clean.py to the lines that cross MG water bodies.
DRAINAGE_LAYER = "CCAR:BC250_2025_hid_trecho_drenagem_l"
DRAINAGE_PARAMS = {"bbox": "-23.0,-51.1,-14.2,-39.8,urn:ogc:def:crs:EPSG::4674"}
DRAINAGE_PAGE = 5000

# Older editions, same two themes, if you want a different year:
#   2023: CCAR:BC250_2023_Massa_Dagua_A     CCAR:BC250_2023_Trecho_Drenagem_L
#   2021: CCAR:BC250_2021_Massa_Dagua_A     CCAR:BC250_2021_Trecho_Drenagem_L
#   2019: CCAR:BC250_2019_Massa_Dagua_A     CCAR:BC250_2019_Trecho_Drenagem_L
#   2017: CCAR:BC250_2017_Massa_Dagua_A     CCAR:BC250_2017_Trecho_Drenagem_L
# Note the 2025 edition switched to lowercase names with a theme prefix
# ("hid_" = hidrografia); earlier editions use Capitalised_Words.

PAGE_SIZE = 1000      # features per request
MAX_FEATURES = 50000  # total cap per layer

# Spatial filters are set per layer in LAYERS.
# Order is lat,lat,lon,lon when the CRS is given in "urn:" form.

SRS = "urn:ogc:def:crs:EPSG::4674"   # SIRGAS 2000, what IBGE publishes in
TIMEOUT = 180

GML32 = "application/gml+xml; version=3.2"
WFS_NS = "http://www.opengis.net/wfs/2.0"

# ----------------------------------------------------------------- plumbing


def get(params):
    """One WFS request. Returns raw bytes.

    On an HTTP error, GeoServer explains itself in the response body,
    so print that instead of a bare status code.
    """
    url = BASE + "?" + urllib.parse.urlencode(params)
    print("    GET", url[:120] + ("..." if len(url) > 120 else ""))
    req = urllib.request.Request(url, headers={"User-Agent": "fair-bc250-mg/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        body = re.sub(r"<[^>]+>", " ", body)          # strip xml tags
        body = re.sub(r"\s+", " ", body).strip()
        print("    !! HTTP", e.code, "-", body[:400] or "(no message)")
        raise


# ----------------------------------------------------------------- layer list


def list_layers(filter_text=""):
    """Prints the feature types advertised in dados/capabilities.xml."""
    path = os.path.join(OUTDIR, "capabilities.xml")
    if not os.path.exists(path):
        print("No", path, "yet - run the script without --list first.")
        return

    print("reading", path, "...")
    root = ET.parse(path).getroot()

    found = 0
    for ft in root.iter():
        if not ft.tag.endswith("}FeatureType") and ft.tag != "FeatureType":
            continue
        name = title = ""
        for child in ft:
            if child.tag.endswith("}Name") or child.tag == "Name":
                name = (child.text or "").strip()
            elif child.tag.endswith("}Title") or child.tag == "Title":
                title = (child.text or "").strip()
        if not name:
            continue
        if filter_text and filter_text.lower() not in (name + " " + title).lower():
            continue
        found += 1
        print("  " + name)
        if title and title != name:
            print("      " + title[:90])

    print("\n%d feature type(s) listed." % found)
    if filter_text and not found:
        print("Nothing matched %r - try a shorter word, or no filter at all."
              % filter_text)


def base_params(layer):
    p = {
        "service": "WFS",
        "version": "2.0.0",
        "typeNames": layer,
        "srsName": SRS,
    }
    p.update(LAYERS.get(layer) or DRAINAGE_PARAMS)
    return p


def safe_name(layer):
    return layer.replace(":", "_")


def pages():
    """Yields (startIndex, count) pairs."""
    start = 0
    while start < MAX_FEATURES:
        yield start, min(PAGE_SIZE, MAX_FEATURES - start)
        start += PAGE_SIZE


# ----------------------------------------------------------------- steps


def fetch_schema(layer):
    p = base_params(layer)
    p["request"] = "DescribeFeatureType"
    p.pop("srsName", None)
    p.pop("bbox", None)
    p.pop("CQL_FILTER", None)
    data = get(p)
    path = os.path.join(OUTDIR, safe_name(layer) + ".xsd")
    with open(path, "wb") as f:
        f.write(data)
    print("    ->", path, len(data), "bytes")


def merge_gml(chunks):
    """Splices several wfs:FeatureCollection documents into one."""
    # Keep the server's own prefixes (CCAR:, gml:, wfs: ...) instead of
    # letting ElementTree rename them to ns0, ns1, ...
    if chunks:
        head = chunks[0][:4000].decode("utf-8", "replace")
        for prefix, uri in re.findall(r'xmlns:([A-Za-z0-9_.-]+)="([^"]+)"', head):
            ET.register_namespace(prefix, uri)
    ET.register_namespace("wfs", WFS_NS)

    root = None
    total = 0
    for chunk in chunks:
        tree = ET.fromstring(chunk)
        members = tree.findall("{%s}member" % WFS_NS)
        total += len(members)
        if root is None:
            root = tree
        else:
            for m in members:
                root.append(m)
    if root is None:
        return None, 0
    root.set("numberReturned", str(total))
    return ET.tostring(root, encoding="utf-8", xml_declaration=True), total


def fetch_gml(layer):
    chunks = []
    for start, count in pages():
        p = base_params(layer)
        p.update({
            "request": "GetFeature",
            "outputFormat": GML32,
            "count": str(count),
            "startIndex": str(start),
        })
        data = get(p)
        if b"ExceptionReport" in data[:2000]:
            print("    !! server returned an exception:")
            print(data[:600].decode("utf-8", "replace"))
            return
        n = data.count(b"<wfs:member")
        chunks.append(data)
        print("       page at", start, "->", n, "features")
        if n < count:
            break  # last page

    merged, total = merge_gml(chunks)
    if merged is None:
        print("    !! nothing returned")
        return
    path = os.path.join(OUTDIR, safe_name(layer) + ".gml")
    with open(path, "wb") as f:
        f.write(merged)
    print("    ->", path, total, "features")


def fetch_csv(layer):
    out = []
    header = None
    for start, count in pages():
        p = base_params(layer)
        p.update({
            "request": "GetFeature",
            "outputFormat": "csv",
            "count": str(count),
            "startIndex": str(start),
        })
        data = get(p)
        if b"ExceptionReport" in data[:2000]:
            print("    !! csv output not accepted by this server, skipping.")
            print("       (fallback: ogr2ogr -f CSV out.csv in.gml -lco GEOMETRY=AS_WKT)")
            return
        text = data.decode("utf-8", "replace")
        lines = text.splitlines(True)
        if not lines:
            break
        if header is None:
            header = lines[0]
            out.append(header)
        body = lines[1:]
        out.extend(body)
        print("       page at", start, "->", len(body), "rows")
        if len(body) < count:
            break

    if not out:
        print("    !! nothing returned")
        return
    path = os.path.join(OUTDIR, safe_name(layer) + ".csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.writelines(out)
    print("    ->", path, len(out) - 1, "rows")
    print("       columns:", (header or "").strip()[:200])


def fetch_geojson(layer):
    """Pages through a large layer and writes one GeoJSON FeatureCollection."""
    features = []
    start = 0
    while True:
        p = base_params(layer)
        p.update({
            "request": "GetFeature",
            "outputFormat": "application/json",
            "count": str(DRAINAGE_PAGE),
            "startIndex": str(start),
        })
        page = json.loads(get(p))
        n = len(page["features"])
        features.extend(page["features"])
        print("       page at", start, "->", n, "features")
        if n < DRAINAGE_PAGE:
            break
        start += DRAINAGE_PAGE

    path = os.path.join(OUTDIR, safe_name(layer) + ".geojson")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": features}, f)
    print("    ->", path, len(features), "features")


# ----------------------------------------------------------------- main


def main():
    os.makedirs(OUTDIR, exist_ok=True)

    # python 01_fetch_ibge_wfs.py --list          -> every layer
    # python 01_fetch_ibge_wfs.py --list agua     -> only layers matching "agua"
    if len(sys.argv) > 1 and sys.argv[1] == "--list":
        list_layers(sys.argv[2] if len(sys.argv) > 2 else "")
        return

    # python 01_fetch_ibge_wfs.py --drainage      -> only the drainage lines
    if len(sys.argv) > 1 and sys.argv[1] == "--drainage":
        print(DRAINAGE_LAYER)
        fetch_schema(DRAINAGE_LAYER)
        fetch_geojson(DRAINAGE_LAYER)
        return

    # python 01_fetch_ibge_wfs.py --layer CCAR:BC250_2025_lml_municipio_a
    if len(sys.argv) > 2 and sys.argv[1] == "--layer":
        layer = sys.argv[2]
        assert layer in LAYERS, "not in LAYERS: " + layer
        for fn in (fetch_schema, fetch_gml, fetch_csv):
            fn(layer)
        return

    print("capabilities")
    try:
        cap = get({"service": "WFS", "version": "2.0.0",
                   "request": "GetCapabilities"})
        with open(os.path.join(OUTDIR, "capabilities.xml"), "wb") as f:
            f.write(cap)
        print("    ->", os.path.join(OUTDIR, "capabilities.xml"), len(cap), "bytes")
    except Exception as e:
        print("    !! could not reach the server:", e)
        sys.exit(1)

    for layer in LAYERS:
        print("\n" + layer)
        for step, fn in (("schema", fetch_schema),
                         ("gml", fetch_gml),
                         ("csv", fetch_csv)):
            print("  " + step)
            try:
                fn(layer)
            except Exception as e:
                print("    !!", type(e).__name__, e)

    print("\n" + DRAINAGE_LAYER)
    fetch_schema(DRAINAGE_LAYER)
    fetch_geojson(DRAINAGE_LAYER)

    print("\ndone. files are in " + OUTDIR)


if __name__ == "__main__":
    main()
