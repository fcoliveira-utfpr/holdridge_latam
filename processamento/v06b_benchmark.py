# -*- coding: utf-8 -*-
"""V6b (functional benchmark, review round 1 R16): do the life zones separate vegetation structure better than other
climate or biogeographic partitions of the same points?

1. extract  At the V6 points (v06_points.csv), stream the 1 km rasters in row stripes and sample:
              12 monthly CHELSA tas and pr normals 1991-2020 (Köppen-Geiger from the same data as the life zones),
              biotemperature and annual P (holdridge_vars band 1 and 4), RESOLVE ecoregion (resolve_ecoregions_latam).
            Cache (resumable, one column per raster): dados_brutos/v06b_cache/<raster>.npy.
2. analyse  On natural points (ghm < 0.1, as in V6), per response variable (NPP, GEDI AGBD, CCI AGB, canopy height,
            tree cover) and per partition:
              zone        Holdridge life zone (raw `zona`)
              hexagon     Holdridge hexagon only (id38)
              koppen      Köppen-Geiger (Alvares et al. 2013 rules, agrometeorologiapy), same CHELSA normals
              bt_p_bins   quantile bins of log BT × log P with about as many classes as there are zones (no Holdridge
                          geometry, same two climate variables)
              ecoregion   RESOLVE 2017 ecoregion; biome   RESOLVE biome
            Score: spatially blocked cross-validated R² of the ranks predicted by the training class mean (2° blocks,
            5 folds, 10 repeats; a class unseen in training is predicted by the training mean), and ε² of
            Kruskal-Wallis. Cross-validation penalises partitions with many small classes, so the number of classes
            does not decide the ranking.
            Release: v06b_benchmark.csv, v06b_points_partitions.csv.
Usage: HOLDRIDGE_DOMAIN=LATAM python v06b_benchmark.py [extract|analyse]   (default: both)
"""
import os
import sys

import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import Window
from scipy import stats

import config as C
import release as R
from agrometeorologiapy.en.climate_classification import koppen_classification_grid

DOM = C.DOMAIN.lower()
CACHE = str(C.RAW_DIR / "v06b_cache")
STRIPE = 512
VARS = ["npp", "agbd_gedi", "agb_cci", "height", "treecover"]
GHM_NATURAL = 0.1
BLOCK_DEG = 2.0
FOLDS, REPEATS = 5, 10
MIN_N = 5
SEED = 20261212


def _rasters():
    out = {}
    for m in range(1, 13):
        out[f"tas_m{m:02d}"] = (f"chelsa_{DOM}_tas_normal_1991_2020_m{m:02d}.tif", 1)
        out[f"pr_m{m:02d}"] = (f"chelsa_{DOM}_pr_normal_1991_2020_m{m:02d}.tif", 1)
    out["bt"] = (f"holdridge_vars_{DOM}_1991_2020.vrt", 1)
    out["p_ann"] = (f"holdridge_vars_{DOM}_1991_2020.vrt", 4)
    out["eco_id"] = (f"resolve_ecoregions_{DOM}.tif", 1)
    return out


def _sample(name, band, rows, cols):
    """Values at (rows, cols) read in row stripes (only stripes holding points); scale from the tag, nodata → NaN."""
    out = np.full(len(rows), np.nan)
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(name)) as s:
        scale = float(s.tags().get(R.SCALE_TAG, 1) or 1) if not name.endswith(".vrt") else 1.0
        nd = s.nodata
        for r0 in np.unique(rows // STRIPE) * STRIPE:
            h = min(STRIPE, s.height - r0)
            sel = np.flatnonzero((rows >= r0) & (rows < r0 + h))
            c0, c1 = cols[sel].min(), cols[sel].max() + 1
            a = R.retry(s.read, band, window=Window(int(c0), int(r0), int(c1 - c0), int(h)))
            v = a[rows[sel] - r0, cols[sel] - c0].astype("float64")
            if nd is not None:
                v[a[rows[sel] - r0, cols[sel] - c0] == nd] = np.nan
            out[sel] = v * scale
    return out


def extract():
    os.makedirs(CACHE, exist_ok=True)
    p = R.read_csv("v06_points.csv")
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(f"holdridge_{DOM}_1991_2020.tif")) as z, \
            rasterio.open(R.vsi(f"chelsa_{DOM}_tas_normal_1991_2020_m01.tif")) as t:
        assert z.transform.almost_equals(t.transform) and z.shape == t.shape, "grids differ"
    rows, cols = p.row.to_numpy(), p.col.to_numpy()
    for key, (name, band) in _rasters().items():
        f = os.path.join(CACHE, f"{key}.npy")
        if os.path.exists(f):
            continue
        print(f"  {key}  ({name} b{band})", flush=True)
        np.save(f, _sample(name, band, rows, cols))
    d = p[["pid"]].copy()
    for key in _rasters():
        d[key] = np.load(os.path.join(CACHE, f"{key}.npy"))
    T = d[[f"tas_m{m:02d}" for m in range(1, 13)]].to_numpy().T
    P = d[[f"pr_m{m:02d}" for m in range(1, 13)]].to_numpy().T
    ok = np.isfinite(T).all(0) & np.isfinite(P).all(0)
    kc = np.full(len(d), "", dtype=object)
    res = koppen_classification_grid(T[:, ok], P[:, ok], p.lat.to_numpy()[ok])
    kc[ok] = res["class"]
    d["koppen"] = kc
    eco = R.read_csv(f"resolve_ecoregions_{DOM}.csv")
    d["eco_id"] = d.eco_id.where(d.eco_id > 0)
    d = d.merge(eco[["ECO_ID", "BIOME_NUM"]].rename(columns={"ECO_ID": "eco_id", "BIOME_NUM": "biome"}),
                on="eco_id", how="left")
    R.write_csv(d[["pid", "bt", "p_ann", "koppen", "eco_id", "biome"]], "v06b_points_partitions.csv")
    print(f"extract: {ok.sum():,}/{len(d):,} points with Köppen; {d.eco_id.notna().sum():,} with an ecoregion",
          flush=True)


# --- 2. analyse -----------------------------------------------------------------------------------
def _bins(bt, p, k_target):
    """Quantile bins of log BT × log P giving about k_target non-empty classes."""
    nb = max(2, int(round(np.sqrt(k_target))))
    for nb_try in range(nb, nb + 6):
        qb = pd.qcut(np.log(np.maximum(bt, 0.1)), nb_try, labels=False, duplicates="drop")
        qp = pd.qcut(np.log(np.maximum(p, 1.0)), nb_try, labels=False, duplicates="drop")
        lab = qb * 100 + qp
        if pd.Series(lab).nunique() >= k_target:
            return lab
    return lab


def _cv_r2(y, g, blocks, rng):
    """Blocked CV R² of y (ranks) predicted by the training mean of each class."""
    ub = np.unique(blocks)
    r2 = []
    for _ in range(REPEATS):
        fold_of = dict(zip(ub, rng.permutation(len(ub)) % FOLDS))
        f = np.array([fold_of[b] for b in blocks])
        pred = np.empty_like(y)
        for k in range(FOLDS):
            te, tr = f == k, f != k
            m = pd.Series(y[tr]).groupby(g[tr]).mean()
            pred[te] = pd.Series(g[te]).map(m).fillna(y[tr].mean()).to_numpy()
        r2.append(1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum())
    return float(np.mean(r2)), float(np.std(r2))


def _eps2(y, g):
    s = pd.Series(y).groupby(g)
    grp = [x.to_numpy() for _, x in s if len(x) >= MIN_N]
    n, k = sum(map(len, grp)), len(grp)
    H, _ = stats.kruskal(*grp)
    return (H - k + 1) / (n - k), k


def analyse():
    v = R.read_csv("v06_functional_points_values.csv")
    d = v.merge(R.read_csv("v06b_points_partitions.csv"), on="pid")
    d = d[(d.ghm < GHM_NATURAL) & (d.koppen.fillna("") != "") & d.eco_id.notna() & d.bt.notna() & d.p_ann.notna()]
    d = d.reset_index(drop=True)
    d["zone_"] = d.codigo.astype(str)
    d["hexagon"] = d.id38.astype(str)
    k_zone = d.zone_.nunique()
    d["bt_p_bins"] = _bins(d.bt.to_numpy(), d.p_ann.to_numpy(), k_zone).astype(str)
    d["ecoregion"] = d.eco_id.astype(int).astype(str)
    d["biome_"] = d.biome.astype("Int64").astype(str)
    d["koppen_"] = d.koppen.astype(str)
    parts = {"zone": "zone_", "hexagon": "hexagon", "koppen": "koppen_", "bt_p_bins": "bt_p_bins",
             "ecoregion": "ecoregion", "biome": "biome_"}
    blocks = (np.floor(d.lon / BLOCK_DEG).astype(int) * 1000 + np.floor(d.lat / BLOCK_DEG).astype(int)).to_numpy()
    rows = []
    for var in VARS:
        ok = d[var].notna().to_numpy()
        y = stats.rankdata(d.loc[ok, var].to_numpy())
        for name, col in parts.items():
            rng = np.random.default_rng(SEED)
            g = d.loc[ok, col].to_numpy()
            r2, sd = _cv_r2(y, g, blocks[ok], rng)
            e2, k = _eps2(y, g)
            rows.append(dict(var=var, partition=name, n=int(ok.sum()), k=k, k_all=int(pd.Series(g).nunique()),
                             r2_cv=r2, r2_cv_sd=sd, eps2=e2))
            print(f"  {var:10s} {name:10s} n={ok.sum():6d} k={k:4d}  R²cv={r2:.3f}±{sd:.3f}  ε²={e2:.3f}", flush=True)
    out = pd.DataFrame(rows)
    R.write_csv(out, "v06b_benchmark.csv")
    print(out.pivot(index="partition", columns="var", values="r2_cv").round(3).to_string())


if __name__ == "__main__":
    steps = sys.argv[1:] or ["extract", "analyse"]
    if "extract" in steps:
        extract()
    if "analyse" in steps:
        analyse()
