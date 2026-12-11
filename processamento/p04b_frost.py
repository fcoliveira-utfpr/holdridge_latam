# -*- coding: utf-8 -*-
"""Frost line (Lugo et al. 1999): mean number of frost days per year (daily Tmin < 0 °C), 1991–2020, at 1 km.

The library uses frost only to split the 12–24 °C rows (warm temperate with frost × subtropical without) and the
lower montane × premontane belts. Lugo et al. (1999) call a site frosty with ≥ 0.5 frost days per year
(C.FROST_THRESHOLD; sensitivity 0.1 and 1).

Method (no daily 1 km data needed):
  1. ERA5-Land daily Tmin (Earth Engine, 0.1°): for each calendar month, mean and standard deviation of the
     daily Tmin over 1991–2020 and the observed fraction of frost days. Requested per (year, month) and combined
     here from the moments (exact), because the 30-year request exceeds the Earth Engine memory limit.
  2. Check the model frost fraction = Φ(−mean/sd) against the observed ERA5-Land fraction (fits a scale k on
     the sd if needed).
  3. At 1 km: frost days/yr = Σ_m N_m · Φ(−Tmin_m / (k·sd_m)), with Tmin_m the CHELSA monthly normal of tasmin
     (p02) and sd_m the ERA5-Land sd interpolated to the 1 km grid.

Outputs (Release):
  era5land_tmin_stats_latam_1991_2020.tif  36 bands float32 at 0.1°: tmin_mean_mMM, tmin_sd_mMM, frost_frac_mMM
  frost_days_latam_1991_2020.tif            uint16 × 0.1 day/yr at the CHELSA grid
Resumable: per-month checkpoints in dados_brutos/_tmp/era5_frost/; each published asset is skipped.

Usage: HOLDRIDGE_DOMAIN=LATAM python p04b_frost.py [era5|calibrate|frost|all]
"""
import io
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import rasterio
from rasterio.transform import from_origin

import config as C
import release as R

DOM = C.DOMAIN.lower()
GEE_PROJECT = "mapbiomas-brazil"
ERA5_RES = 0.1
YEARS = range(1991, 2021)
CKPT = R.temp_path("era5_frost")
ERA5_NAME = f"era5land_tmin_stats_{DOM}_1991_2020.tif"
FROST_NAME = f"frost_days_{DOM}_1991_2020.tif"
BIAS_NAME = f"frost_bias_{DOM}_1991_2020.tif"       # regional Tmin bias field (v02c); scalar C.FROST_BIAS without it
DAYS = np.array([31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])


def era5_grid():
    w = int(round((C.EAST - C.WEST) / ERA5_RES))
    h = int(round((C.NORTH - C.SOUTH) / ERA5_RES))
    return w, h, from_origin(C.WEST, C.NORTH, ERA5_RES, ERA5_RES)


def _year_month(year, month):
    """Sum, sum of squares, frost-day count and day count of daily Tmin (°C) for one year-month."""
    import ee
    w, h, _ = era5_grid()
    ini = ee.Date.fromYMD(year, month, 1)
    col = (ee.ImageCollection("ECMWF/ERA5_LAND/DAILY_AGGR").select("temperature_2m_min")
           .filterDate(ini, ini.advance(1, "month")).map(lambda i: i.subtract(273.15)))
    img = ee.Image.cat([col.sum().rename("s"), col.map(lambda i: i.pow(2)).sum().rename("ss"),
                        col.map(lambda i: i.lt(0)).sum().rename("f"), col.count().rename("n")]).toFloat()
    req = {"expression": img, "fileFormat": "NPY",
           "grid": {"dimensions": {"width": w, "height": h},
                    "affineTransform": {"scaleX": ERA5_RES, "shearX": 0, "translateX": C.WEST,
                                        "shearY": 0, "scaleY": -ERA5_RES, "translateY": C.NORTH},
                    "crsCode": "EPSG:4326"}}
    for t in range(6):
        try:
            a = np.load(io.BytesIO(ee.data.computePixels(req)))
            return {k: a[k].astype("float64") for k in ("s", "ss", "f", "n")}
        except Exception as e:  # noqa: BLE001
            if t == 5:
                raise
            print(f"    retry {year}-{month:02d}: {str(e)[:80]}", flush=True)
            time.sleep(10 * (t + 1))


def era5():
    if R.exists(ERA5_NAME):
        print(f"{ERA5_NAME}: already in the Release")
        return
    import ee
    ee.Initialize(project=GEE_PROJECT)
    CKPT.mkdir(parents=True, exist_ok=True)
    w, h, tr = era5_grid()
    for m in range(1, 13):
        f = CKPT / f"m{m:02d}.npz"
        if f.exists():
            continue
        t = time.time()
        acc = None
        with ThreadPoolExecutor(6) as ex:
            for r in ex.map(lambda y: _year_month(y, m), YEARS):
                acc = r if acc is None else {k: acc[k] + r[k] for k in acc}
        n = acc["n"]
        with np.errstate(invalid="ignore", divide="ignore"):
            mean = acc["s"] / n
            sd = np.sqrt(np.maximum(acc["ss"] / n - mean ** 2, 0) * n / np.maximum(n - 1, 1))
            frac = acc["f"] / n
        bad = n < 0.9 * DAYS[m - 1] * len(YEARS)          # ocean / missing (ERA5-Land is land only)
        for a in (mean, sd, frac):
            a[bad] = np.nan
        np.savez_compressed(f, mean=mean.astype("float32"), sd=sd.astype("float32"), frac=frac.astype("float32"))
        print(f"  ERA5-Land month {m:02d}: {(time.time() - t) / 60:.1f} min", flush=True)

    dest = R.temp_path(ERA5_NAME)
    profile = dict(width=w, height=h, count=36, dtype="float32", crs="EPSG:4326", transform=tr, nodata=np.nan,
                  **{**R.COG_PROFILE, "predictor": 3})
    with rasterio.open(dest, "w", **profile) as dst:
        for m in range(1, 13):
            z = np.load(CKPT / f"m{m:02d}.npz")
            for j, k in enumerate(("mean", "sd", "frac")):
                b = 1 + j * 12 + (m - 1)
                dst.write(z[k], b)
                dst.set_band_description(b, f"{dict(mean='tmin_mean', sd='tmin_sd', frac='frost_frac')[k]}_m{m:02d}")
        dst.update_tags(source="ERA5-Land DAILY_AGGR temperature_2m_min (Earth Engine)", period="1991-2020",
                        units="degC; frost_frac = fraction of days with Tmin < 0")
    R.publish(dest)


def _era5_stats():
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(ERA5_NAME)) as s:
        a = s.read()
    return a[:12], a[12:24], a[24:36]


def calibrate():
    """Fit k in frac = Φ(−mean / (k·sd)) on ERA5-Land itself; report how well the normal model works."""
    from scipy.optimize import minimize_scalar
    from scipy.stats import norm
    mean, sd, frac = _era5_stats()
    ok = np.isfinite(mean) & np.isfinite(sd) & (sd > 0)
    # informative cells only: where frost is possible at all
    inf = ok & (mean < 12)
    mu, s, f = mean[inf], sd[inf], frac[inf]

    def err(k):
        return np.mean((norm.cdf(-mu / (k * s)) - f) ** 2)

    k = minimize_scalar(err, bounds=(0.5, 2.0), method="bounded").x
    days_obs = np.nansum(np.where(ok, frac, np.nan) * DAYS[:, None, None], 0)
    days_mod = np.nansum(np.where(ok, norm.cdf(-mean / (k * sd)), np.nan) * DAYS[:, None, None], 0)
    land = ok.any(0)
    o, p = days_obs[land], days_mod[land]
    thr = C.FROST_THRESHOLD
    agree = np.mean((o >= thr) == (p >= thr))
    print(f"k = {k:.3f}; frost days/yr model vs ERA5-Land: r = {np.corrcoef(o, p)[0, 1]:.3f}, "
          f"MAE = {np.mean(np.abs(p - o)):.2f} d; frost/no-frost agreement at {thr} d/yr = {100 * agree:.1f}%")
    return k


def frost_name(period="current"):
    a0, a1 = C.PERIODS[period]
    return f"frost_days_{DOM}_{a0}_{a1}.tif"


def frost(k=None, period="current"):
    """Frost days per year at 1 km from the CHELSA tasmin normals and the ERA5-Land daily sd.
    period="reference": tasmin by the delta method (p02); the bias field and the daily sd (1991–2020) are kept."""
    FROST_NAME = frost_name(period)
    a0, a1 = C.PERIODS[period]
    if R.exists(FROST_NAME):
        print(f"{FROST_NAME}: already in the Release")
        return
    from rasterio.enums import Resampling
    from rasterio.warp import reproject
    from rasterio.windows import Window
    from scipy.ndimage import distance_transform_edt
    from scipy.stats import norm
    from p02_normals import read_monthly_normal
    use_field = R.exists(BIAS_NAME) and C.FROST_BIAS_FIELD
    if use_field:
        with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(BIAS_NAME)) as s:
            bias_field, tr_b, ftags = s.read(1), s.transform, s.tags()
        k = k or float(ftags["k"])
        b = float(ftags["b_median"])                      # for the tags only
        print(f"frost model: Tmin + bias field {BIAS_NAME} ({ftags['season']}, h {ftags['h_km']} km, "
              f"{bias_field.min():+.2f} … {bias_field.max():+.2f} °C), sd × {k:.3f}", flush=True)
    else:
        b = C.FROST_BIAS or 0.0
        k = k or C.FROST_K or calibrate()
        print(f"frost model: Tmin + {b:+.2f} °C, sd × {k:.3f}", flush=True)
    _, sd, _ = _era5_stats()
    # fill ocean/coast gaps with the nearest land value so coastal 1 km pixels get an sd
    for m in range(12):
        bad = ~np.isfinite(sd[m])
        idx = distance_transform_edt(bad, return_distances=False, return_indices=True)
        sd[m] = sd[m][tuple(idx)]
    w, h, tr_e = era5_grid()
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(f"dem_{DOM}.tif")) as s:
        profile = s.profile
    H, W, tr = profile["height"], profile["width"], profile["transform"]
    dest = R.temp_path(FROST_NAME.replace(".tif", "_tmp.tif"))
    base = dict(driver="GTiff", width=W, height=H, crs=profile["crs"], transform=tr, tiled=True, blockxsize=512,
                blockysize=512, compress="deflate", predictor=2, count=1, dtype="uint16", nodata=65535)
    STRIP = 1200
    with rasterio.open(dest, "w", **base) as dst:
        for r0 in range(0, H, STRIP):
            t = time.time()
            hh = min(STRIP, H - r0)
            win = Window(0, r0, W, hh)
            tr_s = rasterio.windows.transform(win, tr)
            days = np.zeros((hh, W), "float32")
            valid = np.ones((hh, W), bool)
            b_s = b                                       # scalar, or this stripe of the bias field
            if use_field:
                b_s = np.empty((hh, W), "float32")
                reproject(bias_field, b_s, src_transform=tr_b, src_crs="EPSG:4326", dst_transform=tr_s,
                          dst_crs="EPSG:4326", resampling=Resampling.bilinear)
            for m in range(1, 13):
                tmin = read_monthly_normal("tasmin", m, period, win)
                s_m = np.empty((hh, W), "float32")
                reproject(sd[m - 1], s_m, src_transform=tr_e, src_crs="EPSG:4326", dst_transform=tr_s,
                          dst_crs="EPSG:4326", resampling=Resampling.bilinear)
                valid &= np.isfinite(tmin)
                days += DAYS[m - 1] * norm.cdf(-(tmin + b_s) / (k * s_m)).astype("float32")
                del tmin, s_m
            out = np.where(valid, np.round(days * 10), 65535).astype("uint16")
            dst.write(out, 1, window=win)
            print(f"  rows {r0}–{r0 + hh}: {time.time() - t:.0f} s", flush=True)
        dst.set_band_description(1, "frost_days_per_year")
        dst.update_tags(**{R.SCALE_TAG: 0.1}, units="days/yr", k=f"{k:.4f}", period=f"{a0}-{a1}",
                        bias=(f"field {BIAS_NAME} (median {b:.3f})" if use_field else f"{b:.3f}"),
                        method="sum_m N_m*Phi(-(Tmin_m+bias)/(k*sd_m)); Tmin CHELSA V2.1 normal, sd ERA5-Land "
                               "daily; " + ("regional bias field and k from v02c_frost_bias_field.py" if use_field
                                            else "bias and k from GHCN-D stations (v02_frost_stations.py)"))
    cog = R.temp_path(FROST_NAME)
    from rasterio.shutil import copy as rio_copy
    rio_copy(dest, cog, driver="COG", compress="DEFLATE", predictor=2, blocksize=512, overviews="AUTO",
             resampling="AVERAGE", BIGTIFF="IF_SAFER")
    dest.unlink()
    R.publish(cog)


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    if step in ("era5", "all"):
        era5()
    if step == "calibrate":
        calibrate()
    if step in ("frost", "all"):
        frost(period=sys.argv[2] if len(sys.argv) > 2 else "current")
