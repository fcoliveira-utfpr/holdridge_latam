# -*- coding: utf-8 -*-
"""Plan §3.4 B: pixel trends 1981–2024 of the three Holdridge axes, from TerraClimate (annual, 0.1°).

Per year (GEE, TerraClimate monthly tmmx/tmmn/pr, averaged to 0.1°):
- BTt: thermal biotemperature, mean of the monthly T limited to 0–30 °C (decides the row/belt in p04);
- BT: Holdridge corrected biotemperature (latitude correction above 24 °C; months outside 0–30 count as 0),
  as in the library; it enters PET = 58.93·BT;
- log2 P (annual mm) and log2 PET ratio = log2(58.93·BT / P).
Per pixel (Python, vectorised): Mann–Kendall with the Hamed & Rao (1998) variance correction for
autocorrelation (lags with significant rank autocorrelation of the Sen-detrended series), Sen slope (per decade),
Benjamini–Hochberg FDR over land pixels with q = 0.10 (Wilks 2016). Pettitt (1979) change point on the
area-weighted domain and country means.

Outputs (Release): p09_annual_latam_{a0}_{a1}.tif (cache: 4 vars × years), p09_trends_latam_{a0}_{a1}.tif
(per var: Sen slope per decade, MK p, FDR flag), p09_trends_summary_latam.csv, p09_pettitt_latam.csv.
Source: TerraClimate (default) or ERA5-Land monthly aggregates (env P09_SOURCE=era5land; review round 1, S14),
written with the suffix _era5land. Pettitt is also run on the Sen-detrended domain series (a change point in a
series with a trend only restates the trend).
Usage: python p09_trends.py [annual|trends] [first_year last_year]   (default 1981 2024)
"""
import os
import sys
import time

import numpy as np
import pandas as pd
import rasterio
from rasterio.transform import from_origin
from scipy import stats

import classif as K
import config as C
import release as R

RES = 0.1
Q_FDR = 0.10
VARS = ["btt", "bt", "log2p", "log2ratio"]
LABELS = {"btt": "thermal biotemperature (°C)", "bt": "biotemperature (°C)", "log2p": "log2 annual P",
          "log2ratio": "log2 PET ratio"}
CHUNK = 20000
SOURCE = os.environ.get("P09_SOURCE", "terraclimate").lower()
SUF = "" if SOURCE == "terraclimate" else f"_{SOURCE}"


def grid():
    w = int(round((C.EAST - C.WEST) / RES))
    h = int(round((C.NORTH - C.SOUTH) / RES))
    return w, h, from_origin(C.WEST, C.NORTH, RES, RES)


def names(a0, a1):
    return f"p09_annual_latam_{a0}_{a1}{SUF}.tif", f"p09_trends_latam_{a0}_{a1}{SUF}.tif"


# --- 1. annual series (GEE) ------------------------------------------------------------------------
def annual(a0, a1):
    name = names(a0, a1)[0]
    if R.exists(name):
        print(f"{name}: already in the Release")
        return
    import ee
    ee.Initialize(project="mapbiomas-brazil")
    w, h, tr = grid()
    lat = ee.Image.pixelLonLat().select("latitude").abs()
    if SOURCE == "era5land":
        tc = ee.ImageCollection("ECMWF/ERA5_LAND/MONTHLY_AGGR")
    else:
        tc = ee.ImageCollection("IDAHO_EPSCOR/TERRACLIMATE")
    years = list(range(a0, a1 + 1))
    out = np.full((len(years) * len(VARS), h, w), np.nan, "float32")
    t0 = time.time()
    for k, y in enumerate(years):
        col = tc.filterDate(f"{y}-01-01", f"{y + 1}-01-01")
        if SOURCE == "era5land":
            T = col.map(lambda i: i.select("temperature_2m").subtract(273.15).rename("t"))
        else:
            T = col.map(lambda i: i.select("tmmx").add(i.select("tmmn")).multiply(0.05).rename("t"))
        btt = T.map(lambda t: t.clamp(0, 30)).mean()

        def corr(t):
            c = lat.multiply(0.03).multiply(t.subtract(24).pow(2)).where(t.lte(24), 0)
            tb = t.subtract(c)
            return tb.where(tb.lt(0).Or(tb.gt(30)), 0)
        bt = T.map(corr).mean()
        p = (col.select("total_precipitation_sum").sum().multiply(1000) if SOURCE == "era5land"
             else col.select("pr").sum())
        lp = p.max(1).log().divide(np.log(2))
        lr = bt.multiply(58.93).divide(p.max(1)).max(1e-6).log().divide(np.log(2))
        img = (ee.Image.cat([btt, bt, lp, lr]).rename(VARS).toFloat()
               .setDefaultProjection(tc.first().projection())
               .reduceResolution(ee.Reducer.mean(), maxPixels=64)
               .reproject(ee.Projection("EPSG:4326").atScale(RES * 111320)).unmask(-9999))
        arr = R.retry(ee.data.computePixels, {
            "expression": img, "fileFormat": "NUMPY_NDARRAY",
            "grid": {"dimensions": {"width": w, "height": h},
                     "affineTransform": {"scaleX": RES, "shearX": 0, "translateX": C.WEST,
                                         "shearY": 0, "scaleY": -RES, "translateY": C.NORTH},
                     "crsCode": "EPSG:4326"}})
        for j, v in enumerate(VARS):
            a = arr[v].astype("float32")
            a[a <= -9998] = np.nan
            out[k * len(VARS) + j] = a
        print(f"  {y}: {time.time() - t0:.0f} s", flush=True)
    dest = R.temp_path(name)
    prof = dict(driver="COG", width=w, height=h, count=out.shape[0], dtype="float32", crs="EPSG:4326",
                transform=tr, nodata=np.nan, **{k: v for k, v in R.COG_PROFILE.items() if k != "driver"})
    prof["predictor"] = 3
    with rasterio.open(dest, "w", **prof) as d:
        d.write(out)
        for k, y in enumerate(years):
            for j, v in enumerate(VARS):
                d.set_band_description(k * len(VARS) + j + 1, f"{v}_{y}")
        d.update_tags(source=("ERA5-Land monthly aggregates (ECMWF/ERA5_LAND/MONTHLY_AGGR)" if SOURCE == "era5land"
                              else "TerraClimate (IDAHO_EPSCOR/TERRACLIMATE)") + " via Earth Engine, mean to 0.1 deg",
                      vars=",".join(VARS), years=f"{a0}-{a1}")
    R.publish(dest)


# --- 2. Mann–Kendall / Sen / Hamed–Rao (vectorised over pixels) -------------------------------------
def _pairs(n):
    return np.triu_indices(n, 1)


def mk_hamed_rao(X):
    """X (N pixels, n years) without NaN. Returns Sen slope (per year), intercept, Z, p (two-sided, Hamed–Rao)."""
    N, n = X.shape
    i, j = _pairs(n)
    d = X[:, j] - X[:, i]
    S = np.sign(d).sum(1)
    slope = np.median(d / (j - i), axis=1)
    t = np.arange(n)
    intercept = np.median(X - slope[:, None] * t, axis=1)
    var_s = n * (n - 1) * (2 * n + 5) / 18.0
    # Hamed & Rao: autocorrelation of the ranks of the detrended series, significant lags only
    det = X - slope[:, None] * t
    r = stats.rankdata(det, axis=1)
    r = r - r.mean(1, keepdims=True)
    den = (r ** 2).sum(1)
    factor = np.ones(N)
    lim = stats.norm.ppf(0.975) / np.sqrt(n)
    for k in range(1, n - 1):
        rk = (r[:, :-k] * r[:, k:]).sum(1) / den
        rk = np.where(np.abs(rk) > lim, rk, 0.0)
        factor += 2.0 / (n * (n - 1) * (n - 2)) * (n - k) * (n - k - 1) * (n - k - 2) * rk
    factor = np.maximum(factor, 1e-6)        # the correction can go below 1 (negative autocorrelation)
    v = var_s * factor
    Z = np.where(S > 0, (S - 1) / np.sqrt(v), np.where(S < 0, (S + 1) / np.sqrt(v), 0.0))
    p = 2 * stats.norm.sf(np.abs(Z))
    return slope, intercept, Z, p


def bh(p, q=Q_FDR):
    """Benjamini–Hochberg: True where significant at FDR q."""
    p = np.asarray(p)
    o = np.argsort(p)
    m = len(p)
    thr = q * np.arange(1, m + 1) / m
    passed = p[o] <= thr
    k = np.max(np.nonzero(passed)[0]) + 1 if passed.any() else 0
    out = np.zeros(m, bool)
    out[o[:k]] = True
    return out


def pettitt(x):
    """Pettitt (1979) change point: index of the last value before the change, K, approximate p."""
    x = np.asarray(x)
    n = len(x)
    U = np.array([np.sign(x[:t + 1, None] - x[None, t + 1:]).sum() for t in range(n - 1)])
    t = int(np.argmax(np.abs(U)))
    Kst = np.abs(U[t])
    p = min(1.0, 2 * np.exp(-6 * Kst ** 2 / (n ** 3 + n ** 2)))
    return t, Kst, p


def trends(a0, a1):
    ann, out = names(a0, a1)
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(ann)) as s:
        A = R.retry(s.read)
        tr, H, W = s.transform, s.height, s.width
    years = np.arange(a0, a1 + 1)
    n = len(years)
    A = A.reshape(n, len(VARS), H, W)
    # country of each 0.1° cell: mode of the 1 km country raster is heavy; use the centre pixel of the 1 km grid
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi("limites_latam.tif")) as s:
        f = int(round(RES / abs(s.transform.a)))
        ctry = s.read(1, out_shape=(s.height // f, s.width // f))
    ctry = ctry[:H, :W] if ctry.shape[0] >= H and ctry.shape[1] >= W else np.pad(
        ctry, ((0, max(0, H - ctry.shape[0])), (0, max(0, W - ctry.shape[1]))))[:H, :W]
    units = pd.read_csv(C.ROOT / "dados" / "unidades_latam.csv")
    code2iso = units.drop_duplicates("id_pais").set_index("id_pais").GID_0
    land = ctry > 0
    ok = land & np.all(np.isfinite(A), axis=(0, 1))
    idx = np.flatnonzero(ok)
    area = K.area_km2(tr, (H, W)).ravel()
    res = np.full((len(VARS) * 3, H * W), np.nan, "float32")
    summary, pett = [], []
    t0 = time.time()
    for j, v in enumerate(VARS):
        X = A[:, j].reshape(n, -1)[:, idx].T.astype("float64")
        sl = np.empty(len(idx))
        p = np.empty(len(idx))
        for c0 in range(0, len(idx), CHUNK):
            s_, _, _, p_ = mk_hamed_rao(X[c0:c0 + CHUNK])
            sl[c0:c0 + CHUNK], p[c0:c0 + CHUNK] = s_, p_
        sig = bh(p)
        res[3 * j, idx] = sl * 10
        res[3 * j + 1, idx] = p
        res[3 * j + 2, idx] = sig
        print(f"  {v}: {len(idx):,} cells, {100 * sig.mean():.1f}% FDR-significant, {time.time() - t0:.0f} s", flush=True)
        w = area[idx]
        cc = ctry.ravel()[idx]
        groups = [("ALL", np.ones(len(idx), bool))] + [
            (code2iso.get(c, str(c)), cc == c) for c in np.unique(cc)]
        for g, m in groups:
            if m.sum() < 5:
                continue
            ww = w[m]
            summary.append(dict(var=v, unit=g, cells=int(m.sum()), area_km2=float(ww.sum()),
                                mean_slope_decade=float(np.average(sl[m] * 10, weights=ww)),
                                sig_up_pct=float(100 * ww[sig[m] & (sl[m] > 0)].sum() / ww.sum()),
                                sig_down_pct=float(100 * ww[sig[m] & (sl[m] < 0)].sum() / ww.sum())))
            series = (X[m] * ww[:, None]).sum(0) / ww.sum()
            tcp, kst, pp = pettitt(series)
            s1, _, _, p1 = mk_hamed_rao(series[None, :])
            resid = series - s1[0] * np.arange(n)
            tcd, kd, pd_ = pettitt(resid - np.median(resid))
            pett.append(dict(var=v, unit=g, change_after=int(years[tcp]), K=float(kst), p=pp,
                             detrended_change_after=int(years[tcd]), detrended_K=float(kd), detrended_p=pd_,
                             mean_before=float(series[:tcp + 1].mean()), mean_after=float(series[tcp + 1:].mean()),
                             sen_decade=float(s1[0] * 10), mk_p=float(p1[0])))
    dest = R.temp_path(out)
    prof = dict(driver="COG", width=W, height=H, count=res.shape[0], dtype="float32", crs="EPSG:4326",
                transform=tr, nodata=np.nan, **{k: v for k, v in R.COG_PROFILE.items() if k != "driver"})
    prof["predictor"] = 3
    with rasterio.open(dest, "w", **prof) as d:
        d.write(res.reshape(-1, H, W))
        for j, v in enumerate(VARS):
            for k, s in enumerate(["sen_per_decade", "mk_p_hamed_rao", f"fdr_q{Q_FDR}"]):
                d.set_band_description(3 * j + k + 1, f"{v}_{s}")
        d.update_tags(years=f"{a0}-{a1}", method="Mann-Kendall (Hamed-Rao), Sen, BH FDR q=0.10",
                      source=f"{SOURCE} 0.1 deg (p09_annual)")
    R.publish(dest)
    sm = pd.DataFrame(summary)
    R.write_csv(sm, f"p09_trends_summary_latam{SUF}.csv")
    pt = pd.DataFrame(pett)
    R.write_csv(pt, f"p09_pettitt_latam{SUF}.csv")
    print(sm[sm.unit == "ALL"].round(3).to_string(index=False))
    print(pt[pt.unit == "ALL"].round(4).to_string(index=False))


def main(step=None, a0=1981, a1=2024):
    a0, a1 = int(a0), int(a1)
    if step in (None, "annual"):
        annual(a0, a1)
    if step in (None, "trends"):
        trends(a0, a1)


if __name__ == "__main__":
    main(*sys.argv[1:])
