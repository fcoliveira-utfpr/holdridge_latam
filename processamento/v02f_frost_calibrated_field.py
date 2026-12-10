# -*- coding: utf-8 -*-
"""V2f (frost): bias field calibrated on observed frost days (replaces the Tmin-mean field of v02c as the main one).

Why: the v02c field corrects the bias of the mean monthly Tmin, but the frost line depends on the cold tail. GSOD
(v02e) showed both the scalar and the v02c maps put 1–2.5 frost days/yr in central and southern Paraguay where
stations record 0.1–0.6 (threshold 0.5): the model, not the mean bias, is off where frost is rare.

Method: for each station with observed frost days (v02b: INMET daily, WMO Argentina, GHCN-D; v02e: GSOD south of
10° S, true-minimum estimate, GSOD dropped within DEDUP_KM of a v02b station) solve the b_i for which the p04b model
Σ_m N_m Φ(−(Tmin_m + b) / (k·sd_m)) reproduces the observed frost days at the station's pixel. A station with no
frost (obs < EPS) only bounds b from below: b_i = max(b solving model = EPS, b_T) with b_T the v02c Tmin field.
b_i clipped to [B_MIN, B_MAX]. The field shrinks towards the Tmin field where frost stations are sparse:
    b(x) = (Σ_j w_j b_j + w0 b_T(x)) / (Σ_j w_j + w0),   w_j = exp(−½ (d_xj / h)²)
h, w0 and k by leave-one-out cross-validation (own b_i and stations < DEDUP_KM left out): maximise the mean over
the sets of the frost / no-frost agreement at C.FROST_THRESHOLD; ties broken by the pooled MAE in days.

Outputs (Release): frost_bias_<dom>_1991_2020.tif (the main field read by p04b; tags k, h_km, season),
                   v02f_frost_calib_stations.csv, v02f_frost_calib_cv.csv, v02f_frost_calib_sets.csv.
Usage: HOLDRIDGE_DOMAIN=LATAM python v02f_frost_calibrated_field.py
"""
import itertools

import numpy as np
import pandas as pd
import rasterio
from scipy.stats import norm

import config as C
import release as R
from p04b_frost import DAYS, ERA5_NAME, era5_grid
from v02c_frost_bias_field import _dist_km, scores

DOM = C.DOMAIN.lower()
OUT = f"frost_bias_{DOM}_1991_2020.tif"
TMIN_FIELD = f"frost_bias_{DOM}_1991_2020_tmin.tif"        # v02c field (renamed on 10/12/2026)
EPS = 0.05                     # days/yr: "no frost" target for stations that never recorded frost
B_MIN, B_MAX = -8.0, 4.0
DEDUP_KM = 5.0
H_KM = (50, 100, 200, 400)
W0 = (0.5, 2.0, 5.0)
K_GRID = (1.0, 1.15, 1.3)
MONTHS = [f"m{m:02d}" for m in range(1, 13)]


def frost_stations():
    a = R.read_csv("v02b_frost_official.csv", dtype={"id": str})[["id", "set", "lat", "lon", "frost_obs"]]
    g = R.read_csv("v02e_frost_gsod_stations.csv", dtype={"id": str})
    g = g.assign(frost_obs=g.frost_obs_true.fillna(g.frost_obs_all), set="GSOD (south of 10° S)")
    g = g[_dist_km(g.lat.to_numpy(), g.lon.to_numpy(), a.lat.to_numpy(), a.lon.to_numpy()).min(1) >= DEDUP_KM]
    df = pd.concat([a, g[["id", "set", "lat", "lon", "frost_obs", "GID_0"]]], ignore_index=True)
    return df.dropna(subset=["frost_obs"]).reset_index(drop=True)


def sample(df):
    """CHELSA tasmin normals, ERA5-Land daily sd and the Tmin bias field at the stations."""
    pts = list(zip(df.lon, df.lat))
    with rasterio.Env(**R.GDAL_ENV):
        tmin = []
        for m in range(1, 13):
            with rasterio.open(R.vsi(C.normal_name("tasmin").replace(".tif", f"_m{m:02d}.tif"))) as s:
                tmin.append([v[0] * 0.01 if v[0] != s.nodata else np.nan for v in s.sample(pts)])
        with rasterio.open(R.vsi(ERA5_NAME)) as s:
            sd = np.array(list(s.sample(pts)))[:, 12:24]
        with rasterio.open(R.vsi(TMIN_FIELD)) as s:
            bt = np.array([v[0] for v in s.sample(pts)])
    return np.array(tmin).T, sd, bt


def model(tmin, sd, b, k):
    return (norm.cdf(-(tmin + b[:, None]) / (k * sd)) * DAYS).sum(1)


def solve_b(tmin, sd, target, k):
    """b with model(b) = target (model decreases with b), by bisection."""
    lo, hi = np.full(len(target), -15.0), np.full(len(target), 15.0)
    for _ in range(60):
        mid = (lo + hi) / 2
        warm = model(tmin, sd, mid, k) < target          # too little frost → b must be lower
        hi = np.where(warm, mid, hi)
        lo = np.where(warm, lo, mid)
    return (lo + hi) / 2


def station_b(tmin, sd, obs, bt, k):
    b = solve_b(tmin, sd, np.maximum(obs, EPS), k)
    b = np.where(obs < EPS, np.maximum(b, bt), b)
    return np.clip(b, B_MIN, B_MAX)


def main():
    st = frost_stations()
    tmin, sd, bt = sample(st)
    ok = np.isfinite(tmin).all(1) & np.isfinite(sd).all(1) & (sd > 0).all(1) & np.isfinite(bt)
    st, tmin, sd, bt = st[ok].reset_index(drop=True), tmin[ok], sd[ok], bt[ok]
    obs, thr, sets = st.frost_obs.to_numpy(), C.FROST_THRESHOLD, st.set.to_numpy()
    print(f"{len(st)} frost stations:", st.set.value_counts().to_dict(), flush=True)

    d = _dist_km(st.lat.to_numpy(), st.lon.to_numpy(), st.lat.to_numpy(), st.lon.to_numpy())
    far = d >= DEDUP_KM
    rows, cache = [], {}
    for k in K_GRID:
        cache[k] = station_b(tmin, sd, obs, bt, k)
        for h, w0 in itertools.product(H_KM, W0):
            w = np.exp(-0.5 * (d / h) ** 2) * far
            b = (w @ cache[k] + w0 * bt) / (w.sum(1) + w0)
            p = model(tmin, sd, b, k)
            per = {g: np.mean((obs[sets == g] >= thr) == (p[sets == g] >= thr)) for g in np.unique(sets)}
            rows.append({"h_km": h, "w0": w0, "k": k, "agreement_mean_sets_%": 100 * np.mean(list(per.values())),
                         **{f"agreement_{g}_%": 100 * v for g, v in per.items()}, **scores(obs, p, thr)})
    cv = pd.DataFrame(rows).sort_values(["agreement_mean_sets_%", "MAE_days"], ascending=[False, True])
    pd.set_option("display.width", 250)
    print(cv.head(8).round(2).to_string(index=False), flush=True)
    best = cv.iloc[0]
    h, w0, k = float(best.h_km), float(best.w0), float(best.k)
    bi = cache[k]
    w = np.exp(-0.5 * (d / h) ** 2) * far
    b_loo = (w @ bi + w0 * bt) / (w.sum(1) + w0)
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(TMIN_FIELD)) as s:
        k_tmin = float(s.tags()["k"])
    preds = {"scalar b -2.4, k 1.05": model(tmin, sd, np.full(len(st), C.FROST_BIAS), C.FROST_K),
             f"Tmin field (v02c), k {k_tmin:.2f}": model(tmin, sd, bt, k_tmin),
             f"frost-calibrated field (h {h:.0f} km, w0 {w0}, k {k:.2f}; leave-one-out)": model(tmin, sd, b_loo, k)}
    groups = [("all", np.ones(len(st), bool))] + [(g, sets == g) for g in sorted(np.unique(sets))]
    gs = st.GID_0.fillna("")
    groups += [(f"GSOD {c}", (sets == "GSOD (south of 10° S)") & (gs == c).to_numpy())
               for c in sorted(gs[sets == "GSOD (south of 10° S)"].unique())]
    rep = []
    for g, m in groups:
        for name, p in preds.items():
            rep.append({"set": g, "stations": int(m.sum()), "with_frost": int((obs[m] >= thr).sum()), "model": name,
                        **scores(obs[m], p[m], thr)})
    rep = pd.DataFrame(rep)
    print(rep.round(2).to_string(index=False), flush=True)

    # field on the ERA5-Land grid: prior = Tmin field (same grid)
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(TMIN_FIELD)) as s:
        prior, tr = s.read(1), s.transform
    W, H, tr_e = era5_grid()
    assert prior.shape == (H, W) and tr == tr_e
    lon = tr.c + tr.a * (np.arange(W) + 0.5)
    field = np.empty((H, W), "float32")
    for r in range(H):
        lat = np.full(W, tr.f + tr.e * (r + 0.5))
        wr = np.exp(-0.5 * (_dist_km(lat, lon, st.lat.to_numpy(), st.lon.to_numpy()) / h) ** 2)
        field[r] = (wr @ bi + w0 * prior[r]) / (wr.sum(1) + w0)
    dest = R.temp_path(OUT)
    prof = dict(width=W, height=H, count=1, dtype="float32", crs="EPSG:4326", transform=tr, nodata=None,
                **{**R.COG_PROFILE, "predictor": 3})
    with rasterio.open(dest, "w", **prof) as dst:
        dst.write(field, 1)
        dst.set_band_description(1, "frost_equivalent_tmin_bias")
        dst.update_tags(units="degC", season="frost-calibrated", h_km=f"{h:.0f}", w0=f"{w0}", k=f"{k:.2f}",
                        b_median=f"{np.median(field):.3f}", stations=str(len(st)), prior=TMIN_FIELD,
                        method="b_i solves the p04b model = observed frost days at each station (no-frost stations: "
                               "lower bound); b(x) = (sum w_j b_j + w0 b_T(x))/(sum w_j + w0), b_T = v02c Tmin field; "
                               "leave-one-out CV (v02f_frost_calibrated_field.py)")
    print(f"field: {field.min():+.2f} … {field.max():+.2f} °C (median {np.median(field):+.2f})", flush=True)
    R.publish(dest)
    R.write_csv(st.assign(b_station=bi, b_tmin_field=bt, b_loo=b_loo).round(3), "v02f_frost_calib_stations.csv")
    R.write_csv(cv.round(3), "v02f_frost_calib_cv.csv")
    R.write_csv(rep.round(3), "v02f_frost_calib_sets.csv")
    print(f"→ Release: {OUT}, v02f_frost_calib_{{stations,cv,sets}}.csv")


if __name__ == "__main__":
    main()
