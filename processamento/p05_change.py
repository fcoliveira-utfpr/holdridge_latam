# -*- coding: utf-8 -*-
"""Life-zone change between the reference normal 1961–1990 (delta method, gee_delta_reference.py) and 1991–2020
(plan §3.4 A; H1), per country and for the whole domain.

Per pixel (raw `zona` band of both p04 maps): zone changed; and, per axis,
  thermal class T at the site (region in the basal belt, else the belt; 7 ≥ 24 °C … 1 nival): warmer (+) or colder;
  humidity province (log2 of the PET-ratio lower limit of the hexagon): drier (+) or wetter;
  region and belt changed.
Outputs (Release): p05_change_<dom>.csv (per country), p05_transitions_<dom>.csv (zone → zone, km²).
Usage: HOLDRIDGE_DOMAIN=LATAM python p05_change.py
"""
import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import Window

import classif as K
import config as C
import release as R
from agrometeorologiapy.en.climate_classification import _HOLDRIDGE_HEXAGONS

DOM = C.DOMAIN.lower()
STRIPE = 1200
REF, CUR = C.PERIODS["reference"], C.PERIODS["current"]
Z0 = f"holdridge_{DOM}_{REF[0]}_{REF[1]}.tif"
Z1 = f"holdridge_{DOM}_{CUR[0]}_{CUR[1]}.tif"
LOG2_RATIO = np.full(40, np.nan)
for _k, _v in _HOLDRIDGE_HEXAGONS.items():
    LOG2_RATIO[_k] = np.log2(_v[3])


def _axes(z):
    id38, reg, belt = z // 100, z // 10 % 10, z % 10
    return np.where(belt == 0, reg, belt), LOG2_RATIO[id38], reg, belt


def main():
    units = pd.read_csv(C.ROOT / "dados" / f"unidades_{DOM}.csv")
    country = units.drop_duplicates("id_pais").set_index("id_pais").GID_0
    names = {}
    for f in (f"legenda_zonas_{DOM}.csv", f"legenda_zonas_{DOM}_{REF[0]}_{REF[1]}.csv"):
        p = C.ROOT / "dados" / f
        if p.exists():
            leg = pd.read_csv(p)
            names.update(dict(zip(leg.codigo, leg.classe_en)))
    rows, trans = [], []
    with rasterio.Env(**R.GDAL_ENV):
        src = {k: rasterio.open(R.vsi(v)) for k, v in {"z0": Z0, "z1": Z1, "lim": f"limites_{DOM}.tif"}.items()}
        H, W, tr = src["z1"].height, src["z1"].width, src["z1"].transform
        area_row = K.area_km2(tr, (H, 1))[:, 0]
        for r0 in range(0, H, STRIPE):
            h = min(STRIPE, H - r0)
            win = Window(0, r0, W, h)
            z0, z1 = (R.retry(src[k].read, 1, window=win) for k in ("z0", "z1"))
            pais = R.retry(src["lim"].read, 1, window=win)
            land = (z0 > 0) & (z1 > 0) & (pais > 0)
            if not land.any():
                continue
            a = np.broadcast_to(area_row[r0:r0 + h, None], (h, W))[land]
            z0, z1 = z0[land].astype(int), z1[land].astype(int)
            t0, h0, g0, b0 = _axes(z0)
            t1, h1, g1, b1 = _axes(z1)
            dh = h1 - h0
            df = pd.DataFrame({"pais": pais[land], "area": a})
            for k, m in {"changed": z0 != z1, "warmer": t1 > t0, "colder": t1 < t0,
                         "drier": np.nan_to_num(dh) > 0, "wetter": np.nan_to_num(dh) < 0,
                         "region_changed": g0 != g1, "belt_changed": b0 != b1}.items():
                df[k] = a * m
            rows.append(df.groupby("pais").sum())
            c = pd.DataFrame({"pais": pais[land], "z0": z0, "z1": z1, "area": a})[z0 != z1]
            trans.append(c.groupby(["pais", "z0", "z1"]).area.sum())
            print(f"  rows {r0}–{r0 + h}", flush=True)
        for s in src.values():
            s.close()
    t = pd.concat(rows).groupby(level=0).sum()
    t.loc[0] = t.sum()
    t.index = [("ALL" if i == 0 else country.get(i, str(i))) for i in t.index]
    pct = t.drop(columns="area").div(t.area, axis=0) * 100
    out = pd.concat([t.area.rename("area_km2"), t.changed.rename("changed_km2"), pct.add_suffix("_%")], axis=1)
    out = out.sort_values("area_km2", ascending=False).rename_axis("GID_0").reset_index()
    tr_df = pd.concat(trans).groupby(level=[0, 1, 2]).sum().sort_values(ascending=False).reset_index()
    tr_df["GID_0"] = tr_df.pais.map(country)
    tr_df["from"], tr_df["to"] = tr_df.z0.map(names), tr_df.z1.map(names)
    with pd.option_context("display.width", 220, "display.float_format", "{:.1f}".format):
        print(out.to_string(index=False))
        g = tr_df.groupby(["from", "to"]).area.sum().sort_values(ascending=False).head(20)
        print(g.round(0).to_string())
    R.write_csv(out.round(3), f"p05_change_{DOM}.csv")
    R.write_csv(tr_df.round(2), f"p05_transitions_{DOM}.csv")


if __name__ == "__main__":
    main()
