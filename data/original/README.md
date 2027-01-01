# Original data (IBGE)

The source data of this project, as IBGE serves it. Written by `scripts/10_original_data.py`
from the downloads in `data/raw/` (not in the repository; `scripts/01_fetch_ibge_wfs.py` makes them).

| File | What it is |
|---|---|
| `CCAR_BC250_2025_hid_massa_dagua_a.gml` | WFS layer `CCAR:BC250_2025_hid_massa_dagua_a` (water bodies), GML 3.2, exactly as returned for the bounding box of Minas Gerais. The FAIRified data keeps the 1,607 polygons whose representative point lies in the state, whole (18 of them cross the border). |
| `CCAR_BC250_2025_hid_massa_dagua_a.xsd` | Its schema (WFS DescribeFeatureType). |
| `CCAR_BC250_2025_hid_trecho_drenagem_l_mg.geojson` | WFS layer `CCAR:BC250_2025_hid_trecho_drenagem_l` (drainage stretches): only the 25,004 lines the FAIRified data uses (those that cross a Minas Gerais water body, the rest of the same watercourses in the state, and every river named Rio), each feature copied unchanged from the WFS answer. The whole layer for the bounding box (251 MB) is larger than GitHub accepts. |
| `CCAR_BC250_2025_hid_trecho_drenagem_l_mg_streams.geojson` | The same layer: the 38,947 lines of the other named watercourses of the state (córregos, ribeirões, riachos, ...), which are in `streams_mg.ttl`. Features unchanged. |
| `CCAR_BC250_2025_hid_trecho_drenagem_l.xsd` | Its schema. |
| `CCAR_BC250_2025_lml_municipio_a.gml` | WFS layer `CCAR:BC250_2025_lml_municipio_a`: the 853 municipalities of Minas Gerais (codes that start with 31), GML 3.2, exactly as returned. |
| `CCAR_BC250_2025_lml_municipio_a.xsd` | Its schema. |
| `CCAR_BC250_2025_lml_unidade_federacao_a.gml` | WFS layer `CCAR:BC250_2025_lml_unidade_federacao_a`: the boundary of Minas Gerais, GML 3.2, exactly as returned. |
| `CCAR_BC250_2025_lml_unidade_federacao_a.xsd` | Its schema. |

Source: IBGE, Base Cartográfica Contínua do Brasil 1:250.000 (BC250), 2025 edition,
<https://geoservicos.ibge.gov.br/geoserver/wfs>. Open government data (Decree 8.777/2016), reused with attribution to IBGE.
