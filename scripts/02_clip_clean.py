"""Clip the water bodies to the Minas Gerais boundary and clean the attributes.

In:  data/raw/CCAR_BC250_2025_hid_massa_dagua_a.gml
     data/raw/CCAR_BC250_2025_lml_unidade_federacao_a.gml
     data/raw/CCAR_BC250_2025_hid_trecho_drenagem_l.geojson
Out: data/interim/waterbodies_mg.csv  (geometry as WKT, lon/lat order)
     data/interim/drainage_mg.csv     (drainage lines that cross those water bodies)

A water body belongs to Minas Gerais when its representative point (a point
guaranteed to lie inside the polygon) falls inside the state. Polygons that
cross the border are kept whole, not cut.

A drainage line (Trecho_Drenagem) is kept when it intersects one of those
water bodies. For each line we record every polygon it crosses and the one
holding the longest part of it.
"""
import geopandas as gpd
import pandas as pd
from shapely import wkt

import config

WATER_GML = config.RAW / "CCAR_BC250_2025_hid_massa_dagua_a.gml"
STATE_GML = config.RAW / "CCAR_BC250_2025_lml_unidade_federacao_a.gml"
DRAINAGE_JSON = config.RAW / "CCAR_BC250_2025_hid_trecho_drenagem_l.geojson"
OUT = config.INTERIM / "waterbodies_mg.csv"
DRAINAGE_OUT = config.INTERIM / "drainage_mg.csv"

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


def select_drainage(water):
    """Drainage lines that intersect the MG water bodies, with the polygons they cross."""
    lines = gpd.read_file(DRAINAGE_JSON)
    lines = lines.rename(columns={"id": "gml_id"})
    if "gml_id" not in lines.columns:  # pyogrio exposes the GeoJSON id as an index
        lines["gml_id"] = lines.index.astype(str)
    lines = lines.set_crs(water.crs, allow_override=True)

    hits = gpd.sjoin(lines[["gml_id", "geometry"]], water[["fid", "geometry"]],
                     predicate="intersects", how="inner")
    hits["length_inside"] = [
        line.intersection(water.geometry.loc[idx]).length
        for line, idx in zip(hits.geometry, hits.index_right)]
    hits = hits.sort_values("length_inside", ascending=False)
    crossed = hits.groupby("gml_id").fid.apply(lambda s: ";".join(str(f) for f in sorted(s)))
    main_fid = hits.groupby("gml_id").fid.first()

    df = lines[lines.gml_id.isin(crossed.index)].copy()
    df["water_fids"] = df.gml_id.map(crossed)
    df["main_water_fid"] = df.gml_id.map(main_fid).astype(int)
    df["fid"] = df["gml_id"].str.rsplit(".", n=1).str[1].astype(int)
    clean(df, [c for c in DRAINAGE_ATTRS if c != "larguramedia"])
    df["wkt"] = df.geometry.apply(lambda g: wkt.dumps(g, rounding_precision=7))
    print(f"{len(lines)} drainage lines downloaded, {len(df)} cross MG water bodies")
    return df.sort_values("fid")[["fid", "gml_id", *DRAINAGE_ATTRS,
                                  "water_fids", "main_water_fid", "wkt"]]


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
    df["wkt"] = df.geometry.apply(lambda g: wkt.dumps(g, rounding_precision=7))

    config.INTERIM.mkdir(parents=True, exist_ok=True)
    drainage = select_drainage(df)
    drainage.to_csv(DRAINAGE_OUT, index=False, encoding="utf-8")
    print("->", DRAINAGE_OUT)

    df = df.sort_values("fid")[["fid", "gml_id", *ATTRS, "wkt"]]
    df.to_csv(OUT, index=False, encoding="utf-8")
    print("->", OUT)

    print(f"named: {df.nome.notna().sum()}")
    for col in ATTRS[1:]:
        print(f"  {col}: {df[col].value_counts(dropna=False).to_dict()}")


if __name__ == "__main__":
    main()
