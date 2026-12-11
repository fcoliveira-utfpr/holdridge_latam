# -*- coding: utf-8 -*-
"""V2d (frost): area that changes life zone between the main map and a frost variant (V8 sensitivity).

Variants (suffix of holdridge_<dom>_1991_2020<suffix>.tif, made by p04 with HOLDRIDGE_VARIANT):
  _b-2.4      scalar Tmin bias −2.4 °C (published until 10/12/2026 morning)
  _tminfield  v02c field of the mean Tmin bias (10/12/2026 afternoon), instead of the v02f frost-calibrated field
  _frost0.1   frost threshold 0.1 day/yr instead of 0.5        _frost1  threshold 1 day/yr
  _critline   no frost map: critical temperature line of the library
Per country: area with frost in the main map and in the variant, area whose full zone changed, main transitions.
Output (Release): v02d_frost_change_<dom><suffix>.csv and v02d_frost_transitions_<dom><suffix>.csv.
Usage: HOLDRIDGE_DOMAIN=LATAM python v02d_frost_change.py [suffix]   (default _b-2.4)
"""
import sys

import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import Window

import classif as K
import config as C
import release as R

DOM = C.DOMAIN.lower()
NEW = ""
STRIPE = 1200
FROST = "frost_days_latam_1991_2020.tif"
# variant → (frost map, threshold) used for its frost area; None = no frost map
VARIANTS = {"_b-2.4": ("frost_days_latam_1991_2020_b-2.4.tif", C.FROST_THRESHOLD),
            "_tminfield": ("frost_days_latam_1991_2020_tminfield.tif", C.FROST_THRESHOLD), "_frost0.1": (FROST, 0.1),
            "_frost1": (FROST, 1.0), "_critline": (None, None),
            "_bthourly": (FROST, C.FROST_THRESHOLD)}   # V8: hourly biotemperature (p04 HOLDRIDGE_BT_HOURLY=1)


def main(OLD="_b-2.4"):
    VARIANTS.setdefault(OLD, (FROST, C.FROST_THRESHOLD))   # other V8 variants share the main frost map
    zones = {v: f"holdridge_{DOM}_1991_2020{v}.tif" for v in (OLD, NEW)}
    frost = {OLD: VARIANTS[OLD][0] or FROST, NEW: FROST}
    thr = {OLD: VARIANTS[OLD][1] if VARIANTS[OLD][0] else np.inf, NEW: C.FROST_THRESHOLD}
    units = pd.read_csv(C.ROOT / "dados" / f"unidades_{DOM}.csv")
    country = units.drop_duplicates("id_pais").set_index("id_pais").GID_0
    leg = pd.read_csv(C.ROOT / "dados" / f"legenda_zonas_{DOM}.csv")
    leg_old = pd.read_csv(C.ROOT / "dados" / f"legenda_zonas_{DOM}{OLD}.csv")       # p04 writes one per variant
    names = {**dict(zip(leg_old.codigo, leg_old.classe_en)), **dict(zip(leg.codigo, leg.classe_en))}
    rows, trans = [], []
    with rasterio.Env(**R.GDAL_ENV):
        with rasterio.open(R.vsi(zones[NEW])) as s:
            H, W, tr = s.height, s.width, s.transform
        area_row = K.area_km2(tr, (H, 1))[:, 0]
        src = {k: rasterio.open(R.vsi(v)) for k, v in
               {"z0": zones[OLD], "z1": zones[NEW], "f0": frost[OLD], "f1": frost[NEW], "lim": f"limites_{DOM}.tif"}.items()}
        sc = float(src["f1"].tags()[R.SCALE_TAG])
        # the frost map covers the LatAm grid; for the CRI, read the matching window
        fwin = src["f1"].window(*src["z1"].bounds)
        for r0 in range(0, H, STRIPE):
            h = min(STRIPE, H - r0)
            win = Window(0, r0, W, h)
            fw = Window(round(fwin.col_off), round(fwin.row_off) + r0, W, h)
            z0, z1 = src["z0"].read(1, window=win), src["z1"].read(1, window=win)
            f0 = src["f0"].read(1, window=fw).astype("float32")
            f1 = src["f1"].read(1, window=fw).astype("float32")
            pais = src["lim"].read(1, window=win)
            land = (z1 > 0) & (pais > 0)
            if not land.any():
                continue
            a = np.broadcast_to(area_row[r0:r0 + h, None], (h, W))[land]
            df = pd.DataFrame({"pais": pais[land], "area": a, "z0": z0[land], "z1": z1[land],
                               "frost0": (f0[land] != 65535) & (f0[land] * sc >= thr[OLD]),
                               "frost1": (f1[land] != 65535) & (f1[land] * sc >= thr[NEW])})
            rows.append(df.assign(ch=df.z0 != df.z1, a_f0=df.area * df.frost0, a_f1=df.area * df.frost1,
                                  a_ch=lambda d: d.area * d.ch)
                        .groupby("pais")[["area", "a_f0", "a_f1", "a_ch"]].sum())
            c = df[df.z0 != df.z1]
            trans.append(c.groupby(["pais", "z0", "z1"]).area.sum())
            print(f"  rows {r0}–{r0 + h}", flush=True)
        for s in src.values():
            s.close()
    t = pd.concat(rows).groupby(level=0).sum()
    t.loc[0] = t.sum()
    t.index = [("ALL" if i == 0 else country.get(i, str(i))) for i in t.index]
    t = t.rename(columns={"area": "area_km2", "a_f0": f"frost_km2{OLD}", "a_f1": "frost_km2_main",
                          "a_ch": "zone_changed_km2"})
    t["zone_changed_%"] = 100 * t.zone_changed_km2 / t.area_km2
    t = t.sort_values("zone_changed_km2", ascending=False).rename_axis("GID_0").reset_index()
    tr_df = pd.concat(trans).groupby(level=[0, 1, 2]).sum().sort_values(ascending=False).reset_index()
    tr_df["GID_0"] = tr_df.pais.map(country)
    tr_df["from"] = tr_df.z0.map(names)
    tr_df["to"] = tr_df.z1.map(names)
    pd.set_option("display.width", 220)
    print(t.round(1).to_string(index=False))
    print(tr_df.head(20).round(0).to_string(index=False))
    R.write_csv(t.round(2), f"v02d_frost_change_{DOM}{OLD}.csv")
    R.write_csv(tr_df.round(2), f"v02d_frost_transitions_{DOM}{OLD}.csv")


if __name__ == "__main__":
    main(*sys.argv[1:])
