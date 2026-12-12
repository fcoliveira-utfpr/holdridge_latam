# -*- coding: utf-8 -*-
"""V7b (review round 1, R15): how much of the map and of the 1961–1990 → 1991–2020 change lies in savanna and
grassland biomes, where the Holdridge zone names (dry forest, moist forest) do not describe the vegetation.

1. Area (1 km, km² per pixel) of each (RESOLVE biome, zone 1961–1990, zone 1991–2020) from the two zone maps and
   resolve_ecoregions_latam.tif, streamed in row stripes. Savanna/grassland biomes: RESOLVE 7 (tropical &
   subtropical grasslands, savannas & shrublands), 8 (temperate grasslands), 9 (flooded grasslands) and 10 (montane
   grasslands & shrublands).
2. Land cover today in the tropical dry → moist forest transition (zone 3570 → 3670): ESA WorldCover v200 (2021)
   class at the centre of N_LC random 1 km pixels of the transition (Earth Engine), split by savanna biome or not;
   the share of each class estimates its share of the transition area.
Release: v07b_savanna_summary.csv, v07b_savanna_transitions.csv, v07b_dry_moist_landcover.csv.
Usage: HOLDRIDGE_DOMAIN=LATAM python v07b_savanna.py
"""
import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import Window

import classif as K
import config as C
import release as R

DOM = C.DOMAIN.lower()
Z0, Z1 = f"holdridge_{DOM}_1961_1990.tif", f"holdridge_{DOM}_1991_2020.tif"
ECO = f"resolve_ecoregions_{DOM}.tif"
SAV = {7, 8, 9, 10}
DRY, MOIST = 3570, 3670
STRIPE = 1200
N_LC = 4000
SEED = 20261212
WC = {10: "tree cover", 20: "shrubland", 30: "grassland", 40: "cropland", 50: "built-up", 60: "bare",
      70: "snow/ice", 80: "water", 90: "herbaceous wetland", 95: "mangroves", 100: "moss/lichen"}


def tabulate():
    eco = R.read_csv(f"resolve_ecoregions_{DOM}.csv").set_index("ECO_ID").BIOME_NUM
    lut = np.zeros(int(eco.index.max()) + 1, "int16")
    lut[eco.index.to_numpy().astype(int)] = eco.fillna(0).to_numpy().astype(int)
    rng = np.random.default_rng(SEED)
    tabs, dm = [], []
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(Z0)) as s0, rasterio.open(R.vsi(Z1)) as s1, \
            rasterio.open(R.vsi(ECO)) as se:
        H, W, tr = s1.height, s1.width, s1.transform
        for r0 in range(0, H, STRIPE):
            h = min(STRIPE, H - r0)
            win = Window(0, r0, W, h)
            a0 = R.retry(s0.read, 1, window=win)
            a1 = R.retry(s1.read, 1, window=win)
            e = R.retry(se.read, 1, window=win)
            area = np.repeat(K.area_km2(tr * tr.translation(0, r0), (h, 1)), W, axis=1)
            m = (a0 > 0) & (a1 > 0)
            b = lut[np.clip(e, 0, len(lut) - 1)]
            df = pd.DataFrame({"biome": b[m], "z0": a0[m], "z1": a1[m], "a": area[m]})
            tabs.append(df.groupby(["biome", "z0", "z1"]).a.sum())
            rr, cc = np.nonzero(m & (a0 == DRY) & (a1 == MOIST))
            k = rng.random(len(rr)) < 0.02                  # thin before the final draw
            dm.append(pd.DataFrame({"row": rr[k] + r0, "col": cc[k], "biome": b[rr[k], cc[k]]}))
            print(f"  rows {r0}–{r0 + h}", flush=True)
    t = pd.concat(tabs).groupby(level=[0, 1, 2]).sum().rename("area_km2").reset_index()
    dm = pd.concat(dm, ignore_index=True)
    dm = dm.iloc[rng.permutation(len(dm))[:N_LC]].reset_index(drop=True)
    dm["lon"] = tr.c + tr.a * (dm.col + 0.5)
    dm["lat"] = tr.f + tr.e * (dm.row + 0.5)
    return t, dm


def landcover(dm):
    import ee
    ee.Initialize(project="mapbiomas-brazil")
    wc = ee.ImageCollection("ESA/WorldCover/v200").first().rename("wc")
    rows = []
    for c0 in range(0, len(dm), 2000):
        sub = dm.iloc[c0:c0 + 2000]
        fc = ee.FeatureCollection([ee.Feature(ee.Geometry.Point([float(r.lon), float(r.lat)]), {"k": int(i)})
                                   for i, r in sub.iterrows()])
        got = R.retry(wc.sampleRegions(fc, scale=10, geometries=False).getInfo)
        rows += [f["properties"] for f in got["features"]]
    lc = pd.DataFrame(rows).set_index("k").wc
    dm["wc"] = lc.reindex(dm.index).to_numpy()
    return dm


def main():
    t, dm = tabulate()
    t["savanna"] = t.biome.isin(SAV)
    t["changed"] = t.z0 != t.z1
    leg = pd.read_csv(C.ROOT / "dados" / "legenda_zonas_latam.csv").set_index("codigo").classe_en
    t["name1"] = t.z1.map(leg)
    tot = t.area_km2.sum()
    forest = t.name1.str.contains("forest", na=False)
    rows = [dict(item="map area in savanna/grassland biomes", pct=100 * t.area_km2[t.savanna].sum() / tot,
                 km2=t.area_km2[t.savanna].sum()),
            dict(item="'forest' zones (1991–2020) in savanna/grassland biomes, % of map",
                 pct=100 * t.area_km2[t.savanna & forest].sum() / tot, km2=t.area_km2[t.savanna & forest].sum()),
            dict(item="changed area in savanna/grassland biomes, % of changed area",
                 pct=100 * t.area_km2[t.savanna & t.changed].sum() / t.area_km2[t.changed].sum(),
                 km2=t.area_km2[t.savanna & t.changed].sum())]
    trn = t[(t.z0 == DRY) & (t.z1 == MOIST)]
    rows.append(dict(item="tropical dry → moist forest transition in savanna/grassland biomes, % of transition",
                     pct=100 * trn.area_km2[trn.savanna].sum() / trn.area_km2.sum(), km2=trn.area_km2[trn.savanna].sum()))
    for bnum, g in t[t.savanna].groupby("biome"):
        rows.append(dict(item=f"biome {bnum}: share of the map", pct=100 * g.area_km2.sum() / tot, km2=g.area_km2.sum()))
    s = pd.DataFrame(rows)
    R.write_csv(s.round(3), "v07b_savanna_summary.csv")
    print(s.round(1).to_string(index=False))
    R.write_csv(t[t.changed].sort_values("area_km2", ascending=False).round(1), "v07b_savanna_transitions.csv")
    dm = landcover(dm)
    dm["savanna"] = dm.biome.isin(SAV)
    dm["class"] = dm.wc.map(WC)
    lc = (dm.groupby(["savanna", "class"]).size().rename("n").reset_index())
    lc["pct_of_group"] = 100 * lc.n / lc.groupby("savanna").n.transform("sum")
    allc = dm.groupby("class").size().rename("n").reset_index().assign(savanna="all")
    allc["pct_of_group"] = 100 * allc.n / allc.n.sum()
    lc = pd.concat([lc.astype({"savanna": str}), allc], ignore_index=True)
    R.write_csv(lc.round(2), "v07b_dry_moist_landcover.csv")
    print(lc.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
