# -*- coding: utf-8 -*-
"""Plan §3.4 D (H3): upslope shift of the altitudinal belts between 1961–1990 and 1991–2020, and climate velocity.

Ascent (1 km maps, p04 band 'faixa' of both periods + DEM): for the montane belts (premontane … nival, belt > 0),
the median elevation of each belt per 1° latitude band in three mountain systems (Andes: lon < −60 and lat < 12;
Mexico & Central America: lat >= 7 and lon < −77; other highlands: the rest), in both periods; change in m and
in m per decade (30 years between the period midpoints). 95% CI by a block bootstrap over 0.5° longitude blocks
within each latitude band (500 replicates; elevation histograms at 10 m). Expected shift for comparison: the
change of the thermal biotemperature between the periods divided by the lapse rate (6 °C/km).

Velocity (Loarie et al. 2009) at 1/4 resolution (~4 km): trend of the thermal biotemperature 1981–2024 (p09,
0.1°, nearest) / spatial gradient of the 1991–2020 thermal biotemperature (p04 vars, °C/km; floor 0.001 °C/km,
velocity capped at 100 km/decade); medians per country and per belt.

Limits (review round 1, R5): the elevation of each belt limit estimated directly, per 0.5° longitude block and
1° latitude band, as the elevation that best separates the pixels of two adjacent belts (basal|premontane, ...,
alpine|nival; the split minimising the pixels on the wrong side, blocks with >= MIN_PX pixels of each belt in both
periods). Shift = limit 1991–2020 − limit 1961–1990 per block; summary per system × limit: median and IQR over
blocks, blocks per band, 95% bootstrap CI over blocks. Expected shift for comparison: the annual ΔT of each product
of p09d (TerraClimate, ERA5-Land, CRU TS) over the montane V3 points of the system / LAPSE, so the spread between
products enters the comparison. The 1961–1990 map is the 1991–2020 one shifted by the TerraClimate anomaly, so the
belt shift follows from the anomaly field and the lapse rate by construction; the test is of the realised shift
where the 1 km relief is not a uniform slope.

Outputs (Release): p09c_ascent_latam.csv (per system × lat band × belt), p09c_ascent_summary_latam.csv,
p09c_velocity_latam.tif, p09c_velocity_summary_latam.csv, p09c_limits_blocks_latam.csv,
p09c_limits_summary_latam.csv, p09c_expected_shift_latam.csv.
Usage: python p09c_ascent.py [ascent|velocity|limits]
"""
import pickle
import sys
import time

import numpy as np
import pandas as pd
import rasterio
from rasterio.warp import reproject, Resampling
from rasterio.windows import Window

import classif as K
import config as C
import release as R

STRIPE = 1200
BIN = 10.0
N_BOOT = 500
SEED = 20261211
YEARS_APART = 30.0
LAPSE = 6.0
Z = {0: "holdridge_latam_1961_1990.tif", 1: "holdridge_latam_1991_2020.tif"}
MIN_PX = 20
HIST_CACHE = C.RAW_DIR / "_tmp" / "p09c_hists.pkl"
ORDER = [0, 6, 5, 4, 3, 2, 1]                    # basal → nival
BELTS = {0: "basal", 6: "premontane", 5: "lower montane", 4: "montane", 3: "subalpine", 2: "alpine", 1: "nival"}
VARS = R.vrt_or_tif("holdridge_vars_latam_1991_2020.tif")


def _system(lon, lat):
    s = np.full(lon.shape, "other", object)
    s[(lon < -77) & (lat >= 7)] = "Mexico & Central America"
    s[(lon < -60) & (lat < 12) & (s == "other")] = "Andes"
    return s


def _median_from_hist(h):
    c = np.cumsum(h)
    if c[-1] == 0:
        return np.nan
    return (np.searchsorted(c, c[-1] / 2) + 0.5) * BIN


def _hists():
    """Elevation histograms (BIN m) per (system, lat band, 0.5° lon block, belt incl. basal 0, period); cached."""
    if HIST_CACHE.exists():
        with open(HIST_CACHE, "rb") as f:
            return pickle.load(f)
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi("dem_latam.tif")) as s:
        H, W, tr = s.height, s.width, s.transform
    nb = int(7000 / BIN)
    acc = {}                                       # (system, latband, lonblock, belt, period) -> histogram
    t0 = time.time()
    for r0 in range(0, H, STRIPE):
        h = min(STRIPE, H - r0)
        win = Window(0, r0, W, h)

        def rd(name, band=1):
            def f():
                with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(name)) as s:
                    return s.read(band, window=win)
            return R.retry(f)
        elev = rd("dem_latam.tif")
        b = {k: rd(n, 5) for k, n in Z.items()}
        z = {k: rd(n, 1) for k, n in Z.items()}
        rows = np.arange(r0, r0 + h)
        lat = (tr.f + tr.e * (rows + 0.5))[:, None] * np.ones((1, W))
        lon = (tr.c + tr.a * (np.arange(W) + 0.5))[None, :] * np.ones((h, 1))
        for k in Z:
            m = (z[k] > 0) & np.isfinite(elev)
            if not m.any():
                continue
            df = pd.DataFrame({"sys": _system(lon[m], lat[m]), "lat": np.floor(lat[m]).astype(int),
                               "blk": np.floor(lon[m] / 0.5).astype(int), "belt": b[k][m],
                               "e": np.clip((elev[m] / BIN).astype(int), 0, nb - 1)})
            for key, g in df.groupby(["sys", "lat", "blk", "belt"]):
                hist = np.bincount(g.e, minlength=nb)
                kk = (*key, k)
                acc[kk] = acc.get(kk, 0) + hist
        print(f"  rows {r0}–{r0 + h}: {len(acc):,} cells, {time.time() - t0:.0f} s", flush=True)
    HIST_CACHE.parent.mkdir(parents=True, exist_ok=True)
    with open(HIST_CACHE, "wb") as f:
        pickle.dump(acc, f)
    return acc


def ascent():
    nb = int(7000 / BIN)
    acc = {k: v for k, v in _hists().items() if k[3] > 0}
    # bootstrap per (system, lat band, belt)
    keys = pd.DataFrame(list(acc.keys()), columns=["sys", "lat", "blk", "belt", "period"])
    rng = np.random.default_rng(SEED)
    out = []
    for (sy, la, be), g in keys.groupby(["sys", "lat", "belt"]):
        blks = sorted(g.blk.unique())
        H0 = np.array([acc.get((sy, la, bk, be, 0), np.zeros(nb)) for bk in blks])
        H1 = np.array([acc.get((sy, la, bk, be, 1), np.zeros(nb)) for bk in blks])
        n0, n1 = H0.sum(), H1.sum()
        if min(n0, n1) < 50:
            continue
        m0, m1 = _median_from_hist(H0.sum(0)), _median_from_hist(H1.sum(0))
        boot = []
        if len(blks) >= 3:
            for _ in range(N_BOOT):
                i = rng.integers(0, len(blks), len(blks))
                boot.append(_median_from_hist(H1[i].sum(0)) - _median_from_hist(H0[i].sum(0)))
        boot = np.array(boot, float)
        out.append(dict(system=sy, lat_band=la, belt=int(be), belt_name=BELTS[int(be)], px_1961=int(n0), px_1991=int(n1),
                        median_elev_1961=m0, median_elev_1991=m1, shift_m=m1 - m0,
                        shift_m_per_decade=(m1 - m0) / YEARS_APART * 10,
                        ci_low=np.nanpercentile(boot, 2.5) if len(boot) else np.nan,
                        ci_high=np.nanpercentile(boot, 97.5) if len(boot) else np.nan, blocks=len(blks)))
    d = pd.DataFrame(out)
    R.write_csv(d, "p09c_ascent_latam.csv")
    # summary per system × belt: median of the band shifts weighted by pixels, and share of bands with CI > 0
    s = (d.groupby(["system", "belt", "belt_name"])
         .apply(lambda g: pd.Series({"lat_bands": len(g), "px": g.px_1991.sum(),
                                     "weighted_shift_m": np.average(g.shift_m, weights=g.px_1991),
                                     "median_shift_m": g.shift_m.median(),
                                     "bands_ci_above_0_%": 100 * (g.ci_low > 0).mean(),
                                     "bands_ci_below_0_%": 100 * (g.ci_high < 0).mean()}))
         .reset_index().sort_values(["system", "belt"], ascending=[True, False]))
    s["weighted_shift_m_per_decade"] = s.weighted_shift_m / YEARS_APART * 10
    # expected shift: ΔBTt between the periods / lapse rate, over the montane pixels (from p05-like reading skipped:
    # use the domain-mean ΔT of the delta, reported in the log)
    R.write_csv(s, "p09c_ascent_summary_latam.csv")
    print(s.round(1).to_string(index=False))


def _split(h_low, h_high):
    """Elevation (m) of the split that minimises the pixels of the lower belt above it plus the upper belt below it."""
    cost = np.concatenate([[0], np.cumsum(h_high)]) + (h_low.sum() - np.concatenate([[0], np.cumsum(h_low)]))
    best = np.flatnonzero(cost == cost.min())
    return (best.mean()) * BIN


def limits():
    acc = _hists()
    nb = int(7000 / BIN)
    keys = pd.DataFrame(list(acc.keys()), columns=["sys", "lat", "blk", "belt", "period"])
    zero = np.zeros(nb)
    rows = []
    for (sy, la, bk), _ in keys.groupby(["sys", "lat", "blk"]):
        for lo, hi in zip(ORDER[:-1], ORDER[1:]):
            h = {(b, p): acc.get((sy, la, bk, b, p), zero) for b in (lo, hi) for p in (0, 1)}
            if min(v.sum() for v in h.values()) < MIN_PX:
                continue
            e0, e1 = _split(h[lo, 0], h[hi, 0]), _split(h[lo, 1], h[hi, 1])
            rows.append(dict(system=sy, lat_band=la, block=bk, limit=f"{BELTS[lo]}|{BELTS[hi]}", lower_belt=lo,
                             limit_1961=e0, limit_1991=e1, shift_m=e1 - e0,
                             px=int(h[lo, 1].sum() + h[hi, 1].sum())))
    d = pd.DataFrame(rows)
    R.write_csv(d, "p09c_limits_blocks_latam.csv")
    rng = np.random.default_rng(SEED)
    out = []
    for (sy, lim), g in d.groupby(["system", "limit"], sort=False):
        x = g.shift_m.to_numpy()
        boot = [np.median(x[rng.integers(0, len(x), len(x))]) for _ in range(N_BOOT)] if len(x) >= 3 else [np.nan]
        per_band = g.groupby("lat_band").size()
        out.append(dict(system=sy, limit=lim, lower_belt=int(g.lower_belt.iloc[0]), blocks=len(g),
                        lat_bands=int(per_band.size), blocks_per_band_median=float(per_band.median()),
                        blocks_per_band_min=int(per_band.min()), median_shift_m=float(np.median(x)),
                        p25=float(np.percentile(x, 25)), p75=float(np.percentile(x, 75)),
                        ci_low=float(np.nanpercentile(boot, 2.5)), ci_high=float(np.nanpercentile(boot, 97.5)),
                        share_blocks_up_pct=100 * float((x > 0).mean()),
                        share_blocks_down_pct=100 * float((x < 0).mean()),
                        median_limit_1991=float(g.limit_1991.median())))
    s = pd.DataFrame(out)
    s["order"] = s.lower_belt.map({b: i for i, b in enumerate(ORDER)})
    s = s.sort_values(["system", "order"]).drop(columns="order")
    R.write_csv(s, "p09c_limits_summary_latam.csv")
    print(s.round(1).to_string(index=False))
    # expected shift from the annual ΔT of each product over the montane V3 points of each system
    pts = R.read_csv("v03_points_inputs.csv")
    pts = pts[pts.zona_map > 0]
    pts = pts[(pts.zona_map % 10) > 0]
    dl = R.read_csv("p09d_deltas_points.csv")
    dl["dT"] = dl[[f"dT{m:02d}" for m in range(1, 13)]].mean(1)
    e = dl.merge(pts[["pid", "lon", "lat"]], on="pid")
    e["system"] = _system(e.lon.to_numpy(), e.lat.to_numpy())
    ex = (e.groupby(["system", "product"]).agg(points=("pid", "size"), dT_mean=("dT", "mean"))
          .reset_index())
    ex["expected_shift_m"] = -ex.dT_mean / LAPSE * 1000          # ΔT = 1961–90 − 1991–20 (negative = warming)
    R.write_csv(ex, "p09c_expected_shift_latam.csv")
    print(ex.round(2).to_string(index=False))


def velocity():
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(VARS)) as s:
        f = 4
        btt = R.retry(s.read, 2, out_shape=(s.height // f, s.width // f)).astype("float64")
        tr = s.transform * s.transform.scale(s.width / btt.shape[1], s.height / btt.shape[0])
        crs = s.crs
    H, W = btt.shape
    trend = np.full((H, W), np.nan, "float32")
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi("p09_trends_latam_1981_2024.tif")) as s:
        reproject(R.retry(s.read, 1), trend, src_transform=s.transform, src_crs=s.crs, dst_transform=tr, dst_crs=crs,
                  resampling=Resampling.nearest, src_nodata=np.nan, dst_nodata=np.nan)
    lat = tr.f + tr.e * (np.arange(H) + 0.5)
    dy_km = abs(tr.e) * 111.32
    dx_km = abs(tr.a) * 111.32 * np.cos(np.radians(lat))[:, None]
    gy, gx = np.gradient(btt)
    grad = np.hypot(gx / dx_km, gy / dy_km)                 # °C per km
    vel = trend / np.maximum(grad, 0.001)                     # km per decade
    vel = np.clip(vel, -100, 100).astype("float32")
    vel[~np.isfinite(btt) | ~np.isfinite(trend)] = np.nan
    dest = R.temp_path("p09c_velocity_latam.tif")
    prof = dict(driver="COG", width=W, height=H, count=2, dtype="float32", crs=crs, transform=tr, nodata=np.nan,
                **{k: v for k, v in R.COG_PROFILE.items() if k != "driver"})
    prof["predictor"] = 3
    with rasterio.open(dest, "w", **prof) as d:
        d.write(vel, 1)
        d.write(grad.astype("float32"), 2)
        d.set_band_description(1, "velocity_km_per_decade")
        d.set_band_description(2, "btt_gradient_C_per_km")
    R.publish(dest)
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi("limites_latam.tif")) as s:
        ctry = s.read(1, out_shape=(H, W))
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(Z[1])) as s:
        belt = s.read(5, out_shape=(H, W))
    units = pd.read_csv(C.ROOT / "dados" / "unidades_latam.csv").drop_duplicates("id_pais").set_index("id_pais").GID_0
    ok = np.isfinite(vel) & (ctry > 0)
    area = K.area_km2(tr, (H, W))
    df = pd.DataFrame({"GID_0": units.reindex(ctry[ok]).to_numpy(), "belt": belt[ok], "v": vel[ok], "a": area[ok]})
    rows = []
    for key, g in [("ALL", df)] + list(df.groupby("GID_0")) + [(f"belt {b}", g) for b, g in df.groupby("belt")]:
        rows.append(dict(unit=key, cells=len(g), median_km_dec=g.v.median(), p25=g.v.quantile(0.25),
                         p75=g.v.quantile(0.75), share_gt_10km_dec=100 * g.a[g.v > 10].sum() / g.a.sum()))
    s = pd.DataFrame(rows)
    R.write_csv(s, "p09c_velocity_summary_latam.csv")
    print(s.round(2).to_string(index=False))


def main(step=None):
    if step in (None, "ascent"):
        ascent()
    if step in (None, "velocity"):
        velocity()
    if step == "limits":
        limits()


if __name__ == "__main__":
    main(*sys.argv[1:])
