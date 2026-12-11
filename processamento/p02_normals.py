# -*- coding: utf-8 -*-
"""CHELSA V2.1 climate normals (tas, pr, pet, tasmin) straight from the remote source, without downloading the monthlies.

For each variable and month: reads through /vsicurl/ only the domain window (aligned to the native grid, no
resampling) of the 30 years, accumulating sum and count per pixel (tolerant to missing years; at most
N_THREADS reads in memory), and publishes the mean to the GitHub Release (release.py).

Format in the Release:
  CRI  : one 12-band float32 COG per variable (chelsa_cri_<var>_normal_<a0>_<a1>.tif)
  LATAM: one COG per variable and month, scaled integer (…_m01.tif … _m12.tif), to fit the 2 GiB limit:
         tas/tasmin int16 × 0.01 °C; pr and pet uint16 × 0.1 mm (scale/nodata in the tags). Use read_monthly_normal().
Resumable: in LATAM each published month is the checkpoint (skips what is already in the Release); in CRI there is
a .npy checkpoint per month in dados_brutos/_tmp/.

Usage: HOLDRIDGE_DOMAIN=LATAM python p02_normals.py [period]
PET (Penman-Monteith) is missing in the source from May 2019 to Dec 2020: its normal uses 28–29 years.
"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import rasterio
import requests
from rasterio.windows import from_bounds

import config as C
import release as R

PER_MONTH = C.DOMAIN != "CRI"
N_THREADS = int(os.environ.get("HOLDRIDGE_THREADS", 3 if PER_MONTH else 8))
MAX_TRIES = 6
SCALE = {"tas": ("int16", 0.01, -32768), "pr": ("uint16", 0.1, 65535), "pet": ("uint16", 0.1, 65535),
         "tasmin": ("int16", 0.01, -32768)}


def monthly_normal_name(var, month, period="current"):
    return C.normal_name(var, period).replace(".tif", f"_m{month:02d}.tif")


def read_monthly_normal(var, month, period="current", window=None):
    """Normal of one month in physical units (float32, NaN = no data), from either of the two formats.
    Remote read errors are retried (release.retry)."""
    return R.retry(_read_monthly_normal, var, month, period, window)


_DELTA = {}


def _delta(var):
    """12 monthly anomalies (0.1°) of the reference period (gee_delta_reference.py), cached per process."""
    if var not in _DELTA:
        from gee_delta_reference import delta_name
        with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(delta_name(var))) as s:
            _DELTA[var] = (s.read(), s.transform, s.tags()["kind"])
    return _DELTA[var]


def _read_reference(var, month, window):
    """Delta method (plan §3.4 A): CHELSA 1991–2020 normal + TerraClimate anomaly (tas, tasmin) or × ratio (pr),
    the anomaly interpolated bilinearly to the 1 km window."""
    from rasterio.enums import Resampling
    from rasterio.warp import reproject
    from rasterio.windows import transform as win_transform
    base = _read_monthly_normal(var, month, "current", window)
    d, tr_d, kind = _delta(var)
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(monthly_normal_name(var, month, "current"))) as s:
        tr = s.transform if window is None else win_transform(window, s.transform)
    a = np.empty(base.shape, "float32")
    reproject(d[month - 1], a, src_transform=tr_d, src_crs="EPSG:4326", dst_transform=tr, dst_crs="EPSG:4326",
              resampling=Resampling.bilinear)
    return base * a if kind == "ratio" else base + a


def _read_monthly_normal(var, month, period, window):
    if period == "reference" and PER_MONTH:
        if var == "pet":
            raise ValueError("no reference-period PET (Holdridge PET comes from the biotemperature)")
        return _read_reference(var, month, window)
    with rasterio.Env(**R.GDAL_ENV):
        if PER_MONTH:
            with rasterio.open(R.vsi(monthly_normal_name(var, month, period))) as s:
                raw = s.read(1, window=window)
                scale, nd = float(s.tags()[R.SCALE_TAG]), s.nodata
            d = raw.astype("float32") * scale
            d[raw == nd] = np.nan
            return d
        with rasterio.open(R.vsi(C.normal_name(var, period))) as s:
            return s.read(month, window=window)


def window_and_profile():
    """Window of the bbox on the native CHELSA grid (the same for every file) and the output profile."""
    url = C.BASE_URL.format(var="tas", year=2000, month=1)
    with rasterio.Env(**R.GDAL_ENV), rasterio.open("/vsicurl/" + url) as src:
        win = from_bounds(C.WEST, C.SOUTH, C.EAST, C.NORTH, transform=src.transform)
        win = win.round_offsets().round_lengths()
        transform = src.window_transform(win)
    profile = dict(width=int(win.width), height=int(win.height), count=12, dtype="float32",
                   crs="EPSG:4326", transform=transform, nodata=np.nan, **R.COG_PROFILE)
    profile["predictor"] = 3
    return win, profile


def read_month(var, year, month, win):
    """Window in physical units (tas °C; pr, pet mm/month); None if the month does not exist in the source."""
    url = C.BASE_URL.format(var=var, year=year, month=month)
    for t in range(MAX_TRIES):
        try:
            with rasterio.Env(**R.GDAL_ENV), rasterio.open("/vsicurl/" + url) as src:
                raw = src.read(1, window=win)
                scale, offset, nd = src.scales[0], src.offsets[0], src.nodata
            d = raw.astype("float32")
            d *= scale
            d += offset - (273.15 if var.startswith("tas") else 0.0)
            if nd is not None:
                d[raw == nd] = np.nan
            return d
        except Exception:  # noqa: BLE001
            try:
                if requests.head(url, timeout=30, allow_redirects=True).status_code == 404:
                    return None
            except requests.RequestException:
                pass
            time.sleep(5 * (t + 1))
    raise RuntimeError(f"failed to read {url}")


def monthly_normal(var, month, years, win):
    """Per-pixel mean accumulated a little at a time (at most N_THREADS windows in memory)."""
    total = count = None
    used = []
    with ThreadPoolExecutor(N_THREADS) as ex:
        for i in range(0, len(years), N_THREADS):
            batch = years[i:i + N_THREADS]
            for year, d in zip(batch, ex.map(lambda y: read_month(var, y, month, win), batch)):
                if d is None:
                    continue
                if total is None:
                    total = np.zeros(d.shape, "float32")
                    count = np.zeros(d.shape, "uint8")
                ok = np.isfinite(d)
                total[ok] += d[ok]
                count += ok
                used.append(year)
                del d, ok
    with np.errstate(invalid="ignore", divide="ignore"):
        total /= count
    total[count == 0] = np.nan
    return total, used


def publish_month(var, month, mean, used, profile, period, a0, a1):
    dtype, scale, nd = SCALE[var]
    q = np.round(mean / scale)
    q[~np.isfinite(mean)] = nd
    name = monthly_normal_name(var, month, period)
    dest = R.temp_path(name)
    p = {k: profile[k] for k in ("width", "height", "crs", "transform")}
    with rasterio.open(dest, "w", **p, count=1, dtype=dtype, nodata=nd,
                       **{**R.COG_PROFILE, "predictor": 2}) as dst:
        dst.write(q.astype(dtype), 1)
        dst.set_band_description(1, f"{var}_{month:02d}")
        # tag keys are part of the data contract (Portuguese, as in the published assets)
        dst.update_tags(variavel=var, mes=month, periodo=f"{a0}-{a1}", fonte="CHELSA V2.1 mensal",
                        unidade="degC" if var.startswith("tas") else "mm/mes", anos=json.dumps(used),
                        **{R.SCALE_TAG: scale})
    del q
    R.publish(dest)


def main(period="current"):
    a0, a1 = C.PERIODS[period]
    years = list(range(a0, a1 + 1))
    win, profile = window_and_profile()
    print(f"Domain {C.DOMAIN}: window {profile['width']}×{profile['height']} px; {a0}–{a1}; "
          f"{N_THREADS} concurrent reads", flush=True)

    for var in C.VARIABLES:
        if PER_MONTH:
            for month in range(1, 13):
                if R.exists(monthly_normal_name(var, month, period)):
                    continue
                t = time.time()
                mean, used = monthly_normal(var, month, years, win)
                publish_month(var, month, mean, used, profile, period, a0, a1)
                del mean
                print(f"  {var} {month:02d}: {len(used)} years, {(time.time() - t) / 60:.1f} min", flush=True)
            continue

        name = C.normal_name(var, period)
        if R.exists(name):
            print(f"{name}: already in the Release, skipping", flush=True)
            continue
        ckpt_dir = R.temp_path(f"ckpt_{name[:-4]}")
        ckpt_dir.mkdir(exist_ok=True)
        meta = {}
        for month in range(1, 13):
            f, fm = ckpt_dir / f"{month:02d}.npy", ckpt_dir / f"{month:02d}.json"
            if f.exists() and fm.exists():
                meta[month] = json.loads(fm.read_text())
                continue
            t = time.time()
            mean, used = monthly_normal(var, month, years, win)
            np.save(f, mean)
            fm.write_text(json.dumps(used))
            meta[month] = used
            print(f"  {var} {month:02d}: {len(used)} years, {time.time() - t:.0f} s", flush=True)
        dest = R.temp_path(name)
        with rasterio.open(dest, "w", **profile) as dst:
            for month in range(1, 13):
                dst.write(np.load(ckpt_dir / f"{month:02d}.npy"), month)
                dst.set_band_description(month, f"{var}_{month:02d}")
            dst.update_tags(variavel=var, periodo=f"{a0}-{a1}", fonte="CHELSA V2.1 mensal",
                            unidade="degC" if var.startswith("tas") else "mm/mes",
                            anos_por_mes=json.dumps({m: len(u) for m, u in meta.items()}))
        R.publish(dest)
        for p in ckpt_dir.iterdir():
            p.unlink()
        ckpt_dir.rmdir()


if __name__ == "__main__":
    main(*sys.argv[1:])
