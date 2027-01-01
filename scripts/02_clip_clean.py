"""Clip the water bodies to the Minas Gerais boundary and clean the attributes.

In:  data/raw/CCAR_BC250_2025_hid_massa_dagua_a.gml
     data/raw/CCAR_BC250_2025_lml_unidade_federacao_a.gml
     data/raw/CCAR_BC250_2025_hid_trecho_drenagem_l.geojson
Out: data/interim/waterbodies_mg.csv  (geometry as WKT, lon/lat order)
     data/interim/drainage_mg.csv     (drainage lines, see below)
     docs/name-gaps.csv               (short stretches whose name interrupts a river)
     data/interim/streams_mg.csv      (every other named watercourse of the state)
     docs/name-gaps-streams.csv       (the same for them)

A water body belongs to Minas Gerais when its representative point (a point
guaranteed to lie inside the polygon) falls inside the state. Polygons that
cross the border are kept whole, not cut.

A drainage line (Trecho_Drenagem) is kept when one of these holds:
 1. it intersects one of those water bodies;
 2. it lies in, touches or runs along the border of Minas Gerais and belongs to the same watercourse as a
    line of 1 (same name, connected), so that a course is not cut off where the
    polygon ends;
 3. it lies in, touches or runs along the border and its name starts with "Rio", so every
    named river of the state is in the data, also those without any polygon.
Rivers are complete within Minas Gerais, not beyond the border. Streams that
cross no water body (córregos, ribeirões, ...) go to a table of their own, which
15_streams.py converts; unnamed lines that cross no water body stay out.

For each line we record every polygon it crosses, the one holding the longest
part of it, and its course (the lowest FID of the connected lines of that name).
"""
import importlib

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from shapely import wkt

import config

to_rdf = importlib.import_module("04_to_rdf")

WATER_GML = config.RAW / "CCAR_BC250_2025_hid_massa_dagua_a.gml"
STATE_GML = config.STATE_GML
DRAINAGE_JSON = config.RAW / "CCAR_BC250_2025_hid_trecho_drenagem_l.geojson"
OUT = config.INTERIM / "waterbodies_mg.csv"
DRAINAGE_OUT = config.INTERIM / "drainage_mg.csv"
NAME_GAPS_OUT = config.ROOT / "docs" / "name-gaps.csv"
STREAMS_OUT = config.INTERIM / "streams_mg.csv"
STREAM_GAPS_OUT = config.ROOT / "docs" / "name-gaps-streams.csv"

METRIC_CRS = "EPSG:5880"  # SIRGAS 2000 / Brazil Polyconic
MAX_GAP_M = 500           # 2 mm on a 1:250,000 map
BORDER_TOLERANCE = 1e-6   # degrees, about 0.1 m; 1e-5 selects the same lines
TOUCH_TOLERANCE = 1e-5    # degrees, about 1 m: lines of one name this close are connected

ATTRS = ["nome", "tipomassadagua", "regime", "salgada", "artificial",
         "dominialidade", "possuitrechodrenagem", "geometriaaproximada"]
DRAINAGE_ATTRS = ["nome", "tipotrechodrenagem", "navegavel", "larguramedia",
                  "regime", "encoberto", "geometriaaproximada"]

# IBGE writes "unknown" as a value; we treat it as missing.
UNKNOWN = {"Desconhecido", "Desconhecida", ""}


def clean(df, cols):
    for col in cols:
        df[col] = df[col].astype("string").fillna("").str.strip()
        df.loc[df[col].isin(UNKNOWN), col] = pd.NA


def in_state(geoms, mg):
    """Lines that lie in, touch or run along the border of Minas Gerais.

    The Rio Grande, the Paranaíba and others are the border, and some of their lines
    miss the boundary polygon by about 1e-9 degrees. An exact test drops those and
    cuts the rivers into pieces, hence BORDER_TOLERANCE. The boundary is searched
    segment by segment because a distance to the whole polygon takes minutes."""
    shapely.prepare(mg)
    keep = shapely.intersects(geoms, mg)
    segments = []
    for ring in shapely.get_parts(mg.boundary):
        c = shapely.get_coordinates(ring)
        segments.append(shapely.linestrings(np.stack([c[:-1], c[1:]], axis=1)))
    outside = np.flatnonzero(~keep)
    near = shapely.STRtree(np.concatenate(segments)).query(
        geoms[outside], predicate="dwithin", distance=BORDER_TOLERANCE)[0]
    keep[outside[np.unique(near)]] = True
    return keep


def same_name_courses(lines):
    """Group named lines into watercourses: {index: group}, and the name gaps bridged.

    Lines of one name that touch form one course; TOUCH_TOLERANCE closes drawing
    errors (two lines of the Rio Grande miss each other by 24 cm, which would cut
    the river in two). IBGE sometimes gives a short
    stretch in the middle of a river another name (or a misspelt one), which would
    cut the river in two; two courses of the same name that both touch one single
    line of at most MAX_GAP_M are therefore joined. The course that line belongs to
    must be shorter than the two together: otherwise it is a larger river with two
    streams of one name on opposite banks. The line keeps its own name and is not
    added to the course: it is reported in NAME_GAPS_OUT."""
    named = lines[lines.nome.notna()]
    tree = shapely.STRtree(named.geometry.values)
    ids, names = named.index.to_numpy(), named.nome.to_numpy()

    uf = to_rdf.UnionFind(ids.tolist())
    left, right = tree.query(named.geometry.values, predicate="dwithin", distance=TOUCH_TOLERANCE)
    touch = (left < right) & (names[left] == names[right])
    for i, j in zip(ids[left[touch]].tolist(), ids[right[touch]].tolist()):
        uf.union(i, j)

    length = lines.to_crs(METRIC_CRS).length
    course_length = {}
    for i in ids.tolist():
        root = uf.find(i)
        course_length[root] = course_length.get(root, 0) + length[i]
    touching = {i: uf.find(i) for i in ids.tolist()}

    short = lines[length <= MAX_GAP_M]
    gap, part = tree.query(short.geometry.values, predicate="intersects")
    ends = {}
    for g, n, i in zip(short.index.to_numpy()[gap].tolist(), names[part], ids[part].tolist()):
        if lines.nome.loc[g] is pd.NA or lines.nome.loc[g] != n:
            ends.setdefault((g, n), set()).add(i)
    gaps = []
    for (g, n), touched in sorted(ends.items()):
        courses = {touching[i] for i in touched}
        own = course_length[touching[g]] if g in touching else length[g]
        if len(courses) > 1 and own < sum(course_length[c] for c in courses):
            first, *others = sorted(touched)
            for i in others:
                uf.union(first, i)
            gaps.append({"course": first, "river": n, "gap_fid": g, "gap_name": lines.nome.loc[g],
                         "gap_length_m": round(length[g])})
    course = {i: uf.find(i) for i in ids.tolist()}
    for gap_row in gaps:
        gap_row["course"] = course[gap_row["course"]]
    return course, gaps


def save_gaps(gaps, table, path):
    kept = set(table.course.dropna())
    rows = [r for r in gaps if r["course"] in kept]
    pd.DataFrame(rows).sort_values(["river", "gap_fid"]).drop(columns="course").to_csv(
        path, index=False, encoding="utf-8", lineterminator="\n")
    print(f"{len(rows)} name gaps bridged ->", path)


def select_drainage(water, mg):
    """The drainage lines of the dataset, with the polygons they cross and their course,
    and the lines of every other named watercourse of the state (same columns)."""
    lines = gpd.read_file(DRAINAGE_JSON)
    lines = lines.rename(columns={"id": "gml_id"})
    if "gml_id" not in lines.columns:  # pyogrio exposes the GeoJSON id as an index
        lines["gml_id"] = lines.index.astype(str)
    lines = lines.set_crs(water.crs, allow_override=True)
    lines["fid"] = lines["gml_id"].str.rsplit(".", n=1).str[1].astype(int)
    lines = lines.set_index("fid", drop=False).rename_axis(None)
    clean(lines, [c for c in DRAINAGE_ATTRS if c != "larguramedia"])
    downloaded = len(lines)

    hits = gpd.sjoin(lines[["geometry"]], water[["fid", "geometry"]], predicate="intersects", how="inner")
    hits["length_inside"] = [
        line.intersection(water.geometry.loc[idx]).length
        for line, idx in zip(hits.geometry, hits.index_right)]
    hits = hits.sort_values("length_inside", ascending=False)
    by_line = hits.groupby(level=0).fid
    lines["water_fids"] = by_line.apply(lambda s: ";".join(str(f) for f in sorted(s)))
    lines["main_water_fid"] = by_line.first().astype("Int64")

    crosses = lines.water_fids.notna()
    lines = lines[crosses | in_state(lines.geometry.values, mg)].copy()
    crosses = lines.water_fids.notna()

    course, gaps = same_name_courses(lines)
    lines["course"] = pd.Series(course).astype("Int64")
    continues = lines.course.isin(lines.course[crosses].dropna().unique())
    river = lines.nome.str.match(r"Rio\b").fillna(False).astype(bool)
    lines["wkt"] = lines.geometry.apply(lambda g: wkt.dumps(g, trim=True, rounding_precision=config.COORD_DECIMALS))
    in_data = crosses | continues | river
    df = lines[in_data]
    streams = lines[~in_data & lines.nome.notna()]
    print(f"{downloaded} drainage lines downloaded, {len(lines)} in Minas Gerais or crossing its water bodies")
    print(f"{len(df)} kept: {crosses.sum()} cross a water body, {(continues & ~crosses).sum()} continue a "
          f"watercourse that does, {(river & ~continues & ~crosses).sum()} belong to other rivers")

    print(f"{len(streams)} lines of {streams.course.nunique()} other named watercourses")
    save_gaps(gaps, df, NAME_GAPS_OUT)
    save_gaps(gaps, streams, STREAM_GAPS_OUT)
    columns = ["fid", "gml_id", *DRAINAGE_ATTRS, "water_fids", "main_water_fid", "course", "wkt"]
    return df.sort_values("fid")[columns], streams.sort_values("fid")[columns]


def main():
    water = gpd.read_file(WATER_GML)
    state = gpd.read_file(STATE_GML)
    assert len(state) == 1 and state.sigla.iloc[0] == "MG", "expected the MG boundary only"
    mg = state.geometry.iloc[0]

    inside = water.representative_point().within(mg)
    df = water[inside].copy()
    print(f"{len(water)} downloaded, {len(df)} inside Minas Gerais")

    df["fid"] = df["gml_id"].str.rsplit(".", n=1).str[1].astype(int)
    clean(df, ATTRS)
    df["wkt"] = df.geometry.apply(lambda g: wkt.dumps(g, trim=True, rounding_precision=config.COORD_DECIMALS))

    config.INTERIM.mkdir(parents=True, exist_ok=True)
    drainage, streams = select_drainage(df, mg)
    for table, path in ((drainage, DRAINAGE_OUT), (streams, STREAMS_OUT)):
        table.to_csv(path, index=False, encoding="utf-8")
        print("->", path)

    df = df.sort_values("fid")[["fid", "gml_id", *ATTRS, "wkt"]]
    df.to_csv(OUT, index=False, encoding="utf-8")
    print("->", OUT)

    print(f"named: {df.nome.notna().sum()}")
    for col in ATTRS[1:]:
        print(f"  {col}: {df[col].value_counts(dropna=False).to_dict()}")


if __name__ == "__main__":
    main()
