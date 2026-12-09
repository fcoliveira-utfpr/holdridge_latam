# -*- coding: utf-8 -*-
"""V2 (frost): GHCN-Daily stations × the gridded frost model (p04b), 1991–2020.

For every GHCN-D station inside the land mask with daily TMIN in ≥ 15 complete years of 1991–2020:
  observed frost days/yr (TMIN < 0 °C, mean over complete years) and observed monthly mean TMIN;
  CHELSA monthly tasmin normal, ERA5-Land daily sd and the p04b frost map at the station pixel.
Then fits a correction of the model frost = Σ N_m Φ(−(Tmin_m + b) / (k·sd_m)) — an offset b (station minus
CHELSA Tmin, °C) and a scale k on the sd — and reports how well frost / no frost at 0.5 d/yr is reproduced
before and after.

Station files are read one by one from the NOAA open-data bucket (no local copy kept).
Output (git): dados/v02_frost_stations.csv (one row per station) and the fitted b, k in the printout.

Usage: HOLDRIDGE_DOMAIN=LATAM python v02_frost_stations.py
"""
import io
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import rasterio
import requests

import config as C
import release as R

BUCKET = "https://noaa-ghcn-pds.s3.amazonaws.com"
OUT = C.ROOT / "dados" / "v02_frost_stations.csv"
DAYS = np.array([31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
MIN_YEARS = 15


def stations():
    st = pd.read_fwf(io.StringIO(requests.get(f"{BUCKET}/ghcnd-stations.txt", timeout=120).text), header=None,
                     colspecs=[(0, 11), (12, 20), (21, 30), (31, 37), (41, 71)],
                     names=["id", "lat", "lon", "elev", "name"])
    inv = pd.read_csv(io.StringIO(requests.get(f"{BUCKET}/ghcnd-inventory.txt", timeout=120).text),
                      sep=r"\s+", header=None, names=["id", "lat", "lon", "el", "y0", "y1"])
    inv = inv[(inv.el == "TMIN") & (inv.y0 <= 2006) & (inv.y1 >= 2005)]
    st = st[st.id.isin(inv.id)]
    st = st[(st.lon > C.WEST) & (st.lon < C.EAST) & (st.lat > C.SOUTH) & (st.lat < C.NORTH)]
    # inside the land mask
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(f"limites_{C.DOMAIN.lower()}.tif")) as s:
        st["id_adm1"] = [v[1] for v in s.sample(zip(st.lon, st.lat))]
    return st[st.id_adm1 > 0].reset_index(drop=True)


def station_climate(sid):
    try:
        r = requests.get(f"{BUCKET}/csv/by_station/{sid}.csv", timeout=120)
        r.raise_for_status()
    except requests.RequestException:
        return None
    d = pd.read_csv(io.StringIO(r.text), usecols=["DATE", "ELEMENT", "DATA_VALUE", "Q_FLAG"], dtype={"Q_FLAG": str})
    d = d[(d.ELEMENT == "TMIN") & d.Q_FLAG.isna()]
    d = d[(d.DATE >= 19910101) & (d.DATE <= 20201231)]
    if d.empty:
        return None
    d["t"] = d.DATA_VALUE / 10.0
    d["year"], d["month"] = d.DATE // 10000, d.DATE // 100 % 100
    n = d.groupby("year").size()
    full = n[n >= 330].index                      # complete years (≥ 330 valid days)
    if len(full) < MIN_YEARS:
        return None
    y = d[d.year.isin(full)]
    out = {"years": len(full), "frost_obs": float((y.t < 0).groupby(y.year).sum().mean())}
    mm = y.groupby("month").t.mean()
    for m in range(1, 13):
        out[f"tmin_obs_m{m:02d}"] = float(mm.get(m, np.nan))
    return out


def gridded(st):
    pts = list(zip(st.lon, st.lat))
    g = {}
    with rasterio.Env(**R.GDAL_ENV):
        with rasterio.open(R.vsi("frost_days_latam_1991_2020.tif")) as s:
            g["frost_grid"] = [v[0] * float(s.tags()[R.SCALE_TAG]) if v[0] != s.nodata else np.nan for v in s.sample(pts)]
        with rasterio.open(R.vsi("era5land_tmin_stats_latam_1991_2020.tif")) as s:
            e = np.array([v for v in s.sample(pts)])
        for m in range(1, 13):
            g[f"sd_m{m:02d}"] = e[:, 12 + m - 1]
            with rasterio.open(R.vsi(C.normal_name("tasmin").replace(".tif", f"_m{m:02d}.tif"))) as s:
                g[f"tmin_grid_m{m:02d}"] = [v[0] * 0.01 if v[0] != s.nodata else np.nan for v in s.sample(pts)]
        with rasterio.open(R.vsi(f"dem_{C.DOMAIN.lower()}.tif")) as s:
            g["elev_grid"] = [v[0] for v in s.sample(pts)]
    return pd.DataFrame(g)


def model(df, b=0.0, k=1.0):
    from scipy.stats import norm
    tm = df[[f"tmin_grid_m{m:02d}" for m in range(1, 13)]].to_numpy()
    sd = df[[f"sd_m{m:02d}" for m in range(1, 13)]].to_numpy()
    return (norm.cdf(-(tm + b) / (k * sd)) * DAYS).sum(1)   # b = station − CHELSA bias


def main():
    st = stations()
    print(f"{len(st)} GHCN-D stations with TMIN overlapping 1991–2020 inside the mask", flush=True)
    with ThreadPoolExecutor(8) as ex:
        clim = list(ex.map(station_climate, st.id))
    ok = [c is not None for c in clim]
    st = st[ok].reset_index(drop=True)
    st = pd.concat([st, pd.DataFrame([c for c in clim if c is not None])], axis=1)
    st = pd.concat([st, gridded(st)], axis=1)
    st = st.dropna(subset=["frost_grid", "sd_m07"]).reset_index(drop=True)
    print(f"{len(st)} stations with ≥ {MIN_YEARS} complete years", flush=True)

    # elevation-adjusted bias of the monthly Tmin (station elevation ≠ pixel mean elevation)
    dz = (st.elev - st.elev_grid).to_numpy()
    for m in range(1, 13):
        st[f"bias_m{m:02d}"] = st[f"tmin_obs_m{m:02d}"] - (st[f"tmin_grid_m{m:02d}"] - C.LAPSE_RATE * dz / 1000)
    bias = st[[f"bias_m{m:02d}" for m in range(1, 13)]].to_numpy()
    print(f"monthly Tmin, station − CHELSA (elevation-adjusted): mean {np.nanmean(bias):+.2f} °C, "
          f"median {np.nanmedian(bias):+.2f} °C", flush=True)

    obs = st.frost_obs.to_numpy()
    thr = C.FROST_THRESHOLD

    def report(nome, pred):
        a = np.mean((obs >= thr) == (pred >= thr))
        fn = np.mean((obs >= thr) & (pred < thr)) / max(np.mean(obs >= thr), 1e-9)
        fp = np.mean((obs < thr) & (pred >= thr)) / max(np.mean(obs < thr), 1e-9)
        print(f"  {nome:34s} agreement {100 * a:5.1f}% | missed frost {100 * fn:5.1f}% | false frost "
              f"{100 * fp:5.1f}% | MAE {np.mean(np.abs(pred - obs)):5.1f} d", flush=True)

    report("p04b map (as published)", st.frost_grid.to_numpy())
    # fit b, k maximising agreement at the threshold (grid search; robust to outliers)
    best = None
    for b in np.arange(-3, 3.01, 0.1):
        for k in np.arange(0.8, 2.01, 0.05):
            p = model(st, b, k)
            a = np.mean((obs >= thr) == (p >= thr))
            if best is None or a > best[0] + 1e-12:
                best = (a, b, k)
    _, b, k = best
    st["frost_fit"] = model(st, b, k)
    report(f"corrected (b = {b:+.1f} °C, k = {k:.2f})", st.frost_fit.to_numpy())
    for nome, lim in (("0.1", 0.1), ("1", 1.0)):
        a = np.mean((obs >= lim) == (st.frost_fit >= lim))
        print(f"  agreement at {nome} d/yr with the correction: {100 * a:.1f}%")
    st.round(3).to_csv(OUT, index=False)
    print(f"→ {OUT.relative_to(C.ROOT)}  (b = {b:+.2f}, k = {k:.2f})")


if __name__ == "__main__":
    main()
