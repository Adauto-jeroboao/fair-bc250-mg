"""List the rivers whose name is interrupted in the IBGE data.

Lines of one name that touch form one river (02_clip_clean.py). Where IBGE leaves the name out,
or uses another one, for more than 500 m, the river is in more than one water feature. This
script does not join them: a name alone does not prove that two rivers are the same. It lists
each pair of "Rio ..." features of one name that lie within MAX_DISTANCE_M of each other, with
the shortest way from one to the other along the other drainage lines, for a person to decide.

In:  data/raw/CCAR_BC250_2025_hid_trecho_drenagem_l.geojson
     data/interim/drainage_mg.csv, data/processed/waterbodies_mg.ttl
Out: docs/interrupted-rivers.csv
"""
import heapq
import re

import geopandas as gpd
import pandas as pd
import shapely
from shapely import wkt

import config

LINES = config.RAW / "CCAR_BC250_2025_hid_trecho_drenagem_l.geojson"
OUT = config.ROOT / "docs" / "interrupted-rivers.csv"
METRIC_CRS = "EPSG:5880"   # SIRGAS 2000 / Brazil Polyconic
MAX_DISTANCE_M = 5000      # straight line between the two features
MAX_WAY_M = 15000          # along the other lines
TOUCH_M = 1                # as in 02_clip_clean.py


def feature_of_lines():
    """{FID of a line: IRI of its water feature}, read from the published Turtle."""
    text = (config.PROCESSED / "waterbodies_mg.ttl").read_text(encoding="utf-8")
    found = {}
    for block in re.split(r"\n\s*\n", text):
        line, feature = re.match(r"\s*ds:(\d+) ", block), re.search(r"wbo:isPartOf wf:(\w+)", block)
        if line and feature:
            found[int(line[1])] = str(config.WF[feature[1]])
    return found


def shortest_way(start, goal, tree, geoms, length, allowed):
    """Lines passed between the two sets of lines (Dijkstra), or None."""
    best = {i: 0 for i in start}
    came, queue = {}, [(0, i) for i in sorted(start)]
    heapq.heapify(queue)
    while queue:
        cost, i = heapq.heappop(queue)
        if cost > best[i]:
            continue
        if i in goal:
            way = []
            while i in came:
                i = came[i]
                way.append(i)
            return [j for j in reversed(way) if j not in start]
        for j in tree.query(geoms[i], predicate="dwithin", distance=TOUCH_M).tolist():
            step = 0 if j in goal else length[j]
            if (j in goal or allowed[j]) and cost + step <= MAX_WAY_M and cost + step < best.get(j, float("inf")):
                best[j], came[j] = cost + step, i
                heapq.heappush(queue, (cost + step, j))
    return None


def main():
    rivers = pd.read_csv(config.INTERIM / "drainage_mg.csv", usecols=["fid", "nome", "course", "wkt"])
    rivers = rivers[rivers.nome.fillna("").str.match(r"Rio\b")]
    rivers = gpd.GeoDataFrame(rivers, geometry=rivers.wkt.apply(wkt.loads), crs=config.CRS).to_crs(METRIC_CRS)
    feature = feature_of_lines()
    rivers["feature"] = rivers.fid.map(feature)
    assert rivers.feature.notna().all(), "a line has no feature"
    whole = rivers.dissolve(["nome", "feature"]).geometry

    pairs = []
    for name, group in whole.groupby(level="nome"):
        items = list(group.items())
        for a in range(len(items)):
            for b in range(a + 1, len(items)):
                distance = items[a][1].distance(items[b][1])
                if distance <= MAX_DISTANCE_M:
                    pairs.append((name, items[a], items[b], distance))
    print(len(pairs), "pairs of", len({p[0] for p in pairs}), "names")

    lines = gpd.read_file(LINES)
    if "id" not in lines.columns:   # pyogrio exposes the GeoJSON id as an index
        lines["id"] = lines.index.astype(str)
    lines["fid"] = lines.id.str.rsplit(".", n=1).str[1].astype(int)
    lines = lines[["fid", "nome", "geometry"]].set_crs(config.CRS, allow_override=True).to_crs(METRIC_CRS).reset_index(drop=True)
    lines["nome"] = lines.nome.fillna("").str.strip().replace("Desconhecido", "")
    geoms, length = lines.geometry.to_numpy(), lines.length.to_numpy()
    tree = shapely.STRtree(geoms)
    position = dict(zip(lines.fid, lines.index))
    rows = []
    for name, ((_, one), geom_one), ((_, two), geom_two), distance in pairs:
        ends = [{position[f] for f in rivers.fid[(rivers.nome == name) & (rivers.feature == x)]} for x in (one, two)]
        way = shortest_way(*ends, tree, geoms, length, (lines.nome != name).to_numpy())
        names = [] if way is None else list(dict.fromkeys(lines.nome[i] or "(no name)" for i in way))
        rows.append({"river": name, "feature_1": one, "km_1": round(geom_one.length / 1000, 1),
                     "feature_2": two, "km_2": round(geom_two.length / 1000, 1),
                     "distance_m": round(distance),
                     "way_m": "" if way is None else round(sum(length[i] for i in way)),
                     "names_on_the_way": " | ".join(names)})
    pd.DataFrame(rows).sort_values(["river", "distance_m"]).to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print("->", OUT)


if __name__ == "__main__":
    main()
