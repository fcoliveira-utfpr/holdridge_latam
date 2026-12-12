# -*- coding: utf-8 -*-
"""Review round 1 (S1): the 'other' change category of Figure 4, a zone change with the same thermal class at the
site and the same humidity province, so only the labels of region and belt are exchanged (e.g. subtropical basal ↔
tropical premontane). Area of the category, its split by the kind of exchange, and the share of it near the limit
it crossed in 1991–2020: corrected sea-level biotemperature within NEAR_BT °C of a region limit (1.5, 3, 6, 12, 24)
or frost days within FROST_BAND of the 0.5 day threshold that separates warm temperate / subtropical and lower
montane / premontane.
Release: p05b_relabel_latam.csv.
Usage: HOLDRIDGE_DOMAIN=LATAM python p05b_relabel.py
"""
import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import Window

import classif as K
import config as C
import release as R
from p05_change import _axes

DOM = C.DOMAIN.lower()
Z0, Z1 = f"holdridge_{DOM}_1961_1990.tif", f"holdridge_{DOM}_1991_2020.tif"
VARS = R.vrt_or_tif(f"holdridge_vars_{DOM}_1991_2020.tif")
FROST = f"frost_days_{DOM}_1991_2020.tif"
LIMITS = np.array([1.5, 3.0, 6.0, 12.0, 24.0])
NEAR_BT = 0.5
FROST_BAND = (0.25, 1.0)
STRIPE = 1200


def main():
    tot = dict(land=0.0, changed=0.0, relabel=0.0, near_bt=0.0, near_frost=0.0, near_any=0.0)
    kinds = {}
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(Z0)) as s0, rasterio.open(R.vsi(Z1)) as s1, \
            rasterio.open(R.vsi(VARS)) as sv, rasterio.open(R.vsi(FROST)) as sf:
        H, W, tr = s1.height, s1.width, s1.transform
        fscale = float(sf.tags()[R.SCALE_TAG])
        bt0_band = 1 + list(sv.descriptions).index("biotemperatura_nivel_mar_corrigida")
        for r0 in range(0, H, STRIPE):
            h = min(STRIPE, H - r0)
            win = Window(0, r0, W, h)
            z0 = R.retry(s0.read, 1, window=win).astype(int)
            z1 = R.retry(s1.read, 1, window=win).astype(int)
            m = (z0 > 0) & (z1 > 0)
            if not m.any():
                continue
            a = np.broadcast_to(K.area_km2(tr, (H, 1))[r0:r0 + h], (h, W))
            t0, h0, g0, b0 = _axes(z0)
            t1, h1, g1, b1 = _axes(z1)
            ch = m & (z0 != z1)
            same_h = (h0 == h1) | (np.isnan(h0) & np.isnan(h1))
            rel = ch & (t0 == t1) & same_h
            tot["land"] += a[m].sum()
            tot["changed"] += a[ch].sum()
            tot["relabel"] += a[rel].sum()
            if rel.any():
                bt0 = R.retry(sv.read, bt0_band, window=win)
                fd = R.retry(sf.read, 1, window=win) * fscale
                nb = np.min(np.abs(bt0[..., None] - LIMITS), axis=-1) < NEAR_BT
                nf = (fd >= FROST_BAND[0]) & (fd <= FROST_BAND[1])
                tot["near_bt"] += a[rel & nb].sum()
                tot["near_frost"] += a[rel & nf].sum()
                tot["near_any"] += a[rel & (nb | nf)].sum()
                df = pd.DataFrame({"k": [f"r{x}b{y}→r{u}b{v}" for x, y, u, v in
                                         zip(g0[rel], b0[rel], g1[rel], b1[rel])], "a": a[rel]})
                for k, v in df.groupby("k").a.sum().items():
                    kinds[k] = kinds.get(k, 0.0) + v
            print(f"  rows {r0}–{r0 + h}", flush=True)
    rows = [dict(item="relabel area, % of land", value=100 * tot["relabel"] / tot["land"], km2=tot["relabel"]),
            dict(item="relabel area, % of changed area", value=100 * tot["relabel"] / tot["changed"], km2=tot["relabel"]),
            dict(item=f"relabel near a region limit (|BT0c − L| < {NEAR_BT} °C), % of relabel",
                 value=100 * tot["near_bt"] / tot["relabel"], km2=tot["near_bt"]),
            dict(item=f"relabel with frost days in {FROST_BAND}, % of relabel",
                 value=100 * tot["near_frost"] / tot["relabel"], km2=tot["near_frost"]),
            dict(item="relabel near either limit, % of relabel", value=100 * tot["near_any"] / tot["relabel"],
                 km2=tot["near_any"])]
    top = sorted(kinds.items(), key=lambda kv: -kv[1])[:10]
    rows += [dict(item=f"exchange {k} (region r, belt b; 0 basal)", value=100 * v / tot["relabel"], km2=v)
             for k, v in top]
    d = pd.DataFrame(rows)
    R.write_csv(d.round(3), f"p05b_relabel_{DOM}.csv")
    print(d.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
