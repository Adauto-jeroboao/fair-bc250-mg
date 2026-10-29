"""Clip the water bodies to the Minas Gerais boundary and clean the attributes.

In:  data/raw/CCAR_BC250_2025_hid_massa_dagua_a.gml
     data/raw/CCAR_BC250_2025_lml_unidade_federacao_a.gml
Out: data/interim/waterbodies_mg.csv  (geometry as WKT, lon/lat order)

A water body belongs to Minas Gerais when its representative point (a point
guaranteed to lie inside the polygon) falls inside the state. Polygons that
cross the border are kept whole, not cut.
"""
import geopandas as gpd
import pandas as pd
from shapely import wkt

import config

WATER_GML = config.RAW / "CCAR_BC250_2025_hid_massa_dagua_a.gml"
STATE_GML = config.RAW / "CCAR_BC250_2025_lml_unidade_federacao_a.gml"
OUT = config.INTERIM / "waterbodies_mg.csv"

ATTRS = ["nome", "tipomassadagua", "regime", "salgada", "artificial",
         "dominialidade", "possuitrechodrenagem", "geometriaaproximada"]

# IBGE writes "unknown" as a value; we treat it as missing.
UNKNOWN = {"Desconhecido", "Desconhecida", ""}


def main():
    water = gpd.read_file(WATER_GML)
    state = gpd.read_file(STATE_GML)
    assert len(state) == 1 and state.sigla.iloc[0] == "MG", "expected the MG boundary only"
    mg = state.geometry.iloc[0]

    inside = water.representative_point().within(mg)
    df = water[inside].copy()
    print(f"{len(water)} downloaded, {len(df)} inside Minas Gerais")

    df["fid"] = df["gml_id"].str.rsplit(".", n=1).str[1].astype(int)
    for col in ATTRS:
        df[col] = df[col].fillna("").str.strip()
        df.loc[df[col].isin(UNKNOWN), col] = pd.NA
    df["wkt"] = df.geometry.apply(lambda g: wkt.dumps(g, rounding_precision=7))

    df = df.sort_values("fid")[["fid", "gml_id", *ATTRS, "wkt"]]
    config.INTERIM.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False, encoding="utf-8")
    print("->", OUT)

    print(f"named: {df.nome.notna().sum()}")
    for col in ATTRS[1:]:
        print(f"  {col}: {df[col].value_counts(dropna=False).to_dict()}")


if __name__ == "__main__":
    main()
