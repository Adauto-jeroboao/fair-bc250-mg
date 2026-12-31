"""
10_original_data.py

Puts the original IBGE data in data/original/, the folder published with the
repository (data/raw/ is not, because the drainage layer is larger than
GitHub allows):

- the water body layer, exactly as the WFS returned it (GML 3.2, Minas Gerais
  bounding box) with its XSD;
- the municipalities of Minas Gerais, exactly as the WFS returned them, with their XSD;
- the drainage lines the FAIRified dataset uses (selected by 02_clip_clean.py),
  as GeoJSON features copied unchanged from the WFS
  answer, with the layer's XSD.

Usage:
    python 10_original_data.py
"""
import csv
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "original"


def main():
    OUT.mkdir(exist_ok=True)
    for name in ("CCAR_BC250_2025_hid_massa_dagua_a.gml", "CCAR_BC250_2025_hid_massa_dagua_a.xsd",
                 "CCAR_BC250_2025_hid_trecho_drenagem_l.xsd",
                 "CCAR_BC250_2025_lml_municipio_a.gml", "CCAR_BC250_2025_lml_municipio_a.xsd"):
        shutil.copyfile(RAW / name, OUT / name)
        print("->", (OUT / name).relative_to(ROOT))

    with (ROOT / "data" / "interim" / "drainage_mg.csv").open(encoding="utf-8") as f:
        keep = {row["gml_id"] for row in csv.DictReader(f)}
    layer = json.loads((RAW / "CCAR_BC250_2025_hid_trecho_drenagem_l.geojson").read_text(encoding="utf-8"))
    features = [ft for ft in layer["features"] if ft["id"] in keep]
    missing = keep - {ft["id"] for ft in features}
    if missing:
        raise SystemExit(f"{len(missing)} selected drainage lines are not in the raw layer")
    layer["features"] = features
    for key in ("totalFeatures", "numberMatched", "numberReturned"):
        if key in layer:
            layer[key] = len(features)
    out = OUT / "CCAR_BC250_2025_hid_trecho_drenagem_l_mg.geojson"
    out.write_text(json.dumps(layer, ensure_ascii=False), encoding="utf-8", newline="\n")
    print("->", out.relative_to(ROOT), f"({len(features)} features)")


if __name__ == "__main__":
    main()
