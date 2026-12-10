# -*- coding: utf-8 -*-
"""V2c (frost): regional Tmin bias correction for the frost model, as a smooth field.

The frost model of p04b is frost days/yr = Σ_m N_m · Φ(−(Tmin_m + b) / (k·sd_m)), Tmin_m the CHELSA tasmin normal.
Until 10/12/2026 b was one number (−2.4 °C, median station − CHELSA bias of GHCN-D stations, 98% in Mexico). The
official networks (v02b, v01) show the bias is regional: median −2.5 °C in Mexico, −1.5 Argentina, −0.6 Brazil.

Here b(x) is a kernel estimate of the station − CHELSA monthly Tmin bias (elevation-adjusted, LAPSE_RATE), shrunk
towards the domain median where stations are sparse:
    b(x) = (Σ_j w_j β_j + w0 β_med) / (Σ_j w_j + w0),   w_j = exp(−½ (d_xj / h)²)
β_j: mean bias over the whole year ("annual") or over the station's three coldest months ("cold3": frost season).
Bias stations: v02b (INMET daily, WMO Argentina, GHCN-D) + v01 official Tmin normals (INMET, WMO), de-duplicated
(< 2 km). Season, h, w0 and a single k are chosen by leave-one-out cross-validation on the observed frost days of
the v02b stations (each station's own bias, and any station < 2 km from it, left out): maximise the mean over the
regional sets of the frost / no-frost agreement at C.FROST_THRESHOLD; ties broken by the pooled MAE in days.

Outputs (Release): frost_bias_<dom>_1991_2020.tif (float32 °C, ERA5-Land 0.1° grid of p04b; tags with the choice),
                   v02c_frost_bias_stations.csv, v02c_frost_bias_cv.csv (all candidates), v02c_frost_bias_sets.csv
                   (per-set scores: scalar b −2.4, chosen field).
Usage: HOLDRIDGE_DOMAIN=LATAM python v02c_frost_bias_field.py
"""
import itertools

import numpy as np
import pandas as pd
import rasterio
from scipy.stats import norm

import config as C
import release as R
from p04b_frost import DAYS, ERA5_NAME, era5_grid

DOM = C.DOMAIN.lower()
BIAS_NAME = f"frost_bias_{DOM}_1991_2020.tif"
MONTHS = [f"m{m:02d}" for m in range(1, 13)]
DEDUP_KM = 2.0
SEASONS = ("annual", "cold3")
H_KM = (100, 200, 400, 800)
W0 = (0.5, 2.0, 5.0)
K_GRID = np.round(np.arange(0.8, 1.61, 0.05), 2)


def _season_bias(obs, grid_adj):
    """Station bias β: annual mean and mean of the three coldest observed months."""
    d = obs - grid_adj
    cold = np.argsort(np.where(np.isfinite(obs), obs, np.inf), 1)[:, :3]
    return {"annual": np.nanmean(d, 1), "cold3": np.nanmean(np.take_along_axis(d, cold, 1), 1)}


def bias_stations():
    fr = R.read_csv("v02b_frost_official.csv", dtype={"id": str})
    dz = (fr.elev - fr.elev_grid).fillna(0).to_numpy()
    obs = fr[[f"tmin_obs_{m}" for m in MONTHS]].to_numpy()
    adj = fr[[f"tmin_grid_{m}" for m in MONTHS]].to_numpy() - C.LAPSE_RATE * dz[:, None] / 1000
    a = pd.DataFrame({"id": fr.id, "source": fr.set, "lat": fr.lat, "lon": fr.lon, **_season_bias(obs, adj)})
    v1 = R.read_csv(f"v01_inputs_tmin_{DOM}.csv", dtype={"id": str, "wmo_id": str})
    v1 = v1[~v1.duplicate]
    b = pd.DataFrame({"id": v1.id, "source": "v01 normals (" + v1.network + ")", "lat": v1.lat, "lon": v1.lon,
                      **_season_bias(v1[[f"obs_{m}" for m in MONTHS]].to_numpy(),
                                     v1[[f"grid_adj_{m}" for m in MONTHS]].to_numpy())})
    st = pd.concat([a, b], ignore_index=True).dropna(subset=["annual", "cold3"])
    # de-duplicate: the frost stations (daily data) win over the normals
    d = _dist_km(st.lat.to_numpy(), st.lon.to_numpy(), st.lat.to_numpy(), st.lon.to_numpy())
    keep = np.ones(len(st), bool)
    for i in range(len(st)):
        if keep[i]:
            dup = np.flatnonzero((d[i] < DEDUP_KM) & (np.arange(len(st)) > i))
            keep[dup] = False
    return st[keep].reset_index(drop=True), fr


def _dist_km(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1)[:, None], np.radians(lat2)[None, :]
    dl = np.radians(lon2)[None, :] - np.radians(lon1)[:, None]
    c = np.sin(p1) * np.sin(p2) + np.cos(p1) * np.cos(p2) * np.cos(dl)
    return 6371.0 * np.arccos(np.clip(c, -1, 1))


def _field(d, beta, h, w0, b_med):
    w = np.exp(-0.5 * (d / h) ** 2)
    return (w @ beta + w0 * b_med) / (w.sum(1) + w0)


def frost_model(tmin, sd, b, k):
    return (norm.cdf(-(tmin + b[:, None]) / (k * sd)) * DAYS).sum(1)


def scores(obs, pred, thr):
    fr = obs >= thr
    return {"agreement_%": 100 * np.mean(fr == (pred >= thr)),
            "missed_frost_%": 100 * np.mean(fr & (pred < thr)) / max(np.mean(fr), 1e-9),
            "false_frost_%": 100 * np.mean(~fr & (pred >= thr)) / max(np.mean(~fr), 1e-9),
            "MAE_days": np.mean(np.abs(pred - obs)), "ME_days": np.mean(pred - obs)}


def main():
    st, fr = bias_stations()
    print(f"{len(st)} bias stations after de-duplication:", st.source.value_counts().to_dict(), flush=True)
    for s in SEASONS:
        print(f"  {s}: median β {st[s].median():+.2f} °C;",
              st.groupby("source")[s].median().round(2).to_dict(), flush=True)

    # frost stations: CHELSA Tmin at the pixel and ERA5-Land daily sd
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(ERA5_NAME)) as s:
        e = np.array(list(s.sample(list(zip(fr.lon, fr.lat)))))
    sd = e[:, 12:24]
    tmin = fr[[f"tmin_grid_{m}" for m in MONTHS]].to_numpy()
    ok = np.isfinite(sd).all(1) & np.isfinite(tmin).all(1) & fr.frost_obs.notna().to_numpy()
    fr, sd, tmin = fr[ok].reset_index(drop=True), sd[ok], tmin[ok]
    obs, thr = fr.frost_obs.to_numpy(), C.FROST_THRESHOLD
    sets = fr.set.to_numpy()
    print(f"{len(fr)} frost stations for the cross-validation", flush=True)

    d = _dist_km(fr.lat.to_numpy(), fr.lon.to_numpy(), st.lat.to_numpy(), st.lon.to_numpy())
    far = d >= DEDUP_KM                                   # leave-one-out: drop the station itself and its twins
    rows = []
    for season, h, w0 in itertools.product(SEASONS, H_KM, W0):
        beta = st[season].to_numpy()
        w = np.exp(-0.5 * (d / h) ** 2) * far
        b = (w @ beta + w0 * np.median(beta)) / (w.sum(1) + w0)
        for k in K_GRID:
            p = frost_model(tmin, sd, b, k)
            per = {g: np.mean((obs[sets == g] >= thr) == (p[sets == g] >= thr)) for g in np.unique(sets)}
            rows.append({"season": season, "h_km": h, "w0": w0, "k": k,
                         "agreement_mean_sets_%": 100 * np.mean(list(per.values())),
                         **{f"agreement_{g}_%": 100 * v for g, v in per.items()}, **scores(obs, p, thr)})
    cv = pd.DataFrame(rows).sort_values(["agreement_mean_sets_%", "MAE_days"], ascending=[False, True])
    best = cv.iloc[0]
    print("best candidates (leave-one-out):")
    print(cv.head(8).round(2).to_string(index=False), flush=True)
    season, h, w0, k = best.season, float(best.h_km), float(best.w0), float(best.k)

    # per-set report: scalar b (published until 10/12) × chosen field (cross-validated)
    beta = st[season].to_numpy()
    b_loo = (np.exp(-0.5 * (d / h) ** 2) * far) @ beta
    b_loo = (b_loo + w0 * np.median(beta)) / ((np.exp(-0.5 * (d / h) ** 2) * far).sum(1) + w0)
    preds = {f"scalar b {C.FROST_BIAS:+.1f}, k {C.FROST_K:.2f}": frost_model(tmin, sd, np.full(len(fr), C.FROST_BIAS),
                                                                         C.FROST_K),
             f"bias field ({season}, h {h:.0f} km, w0 {w0}, k {k:.2f}; leave-one-out)": frost_model(tmin, sd, b_loo, k)}
    rep = []
    for g in ["all"] + sorted(np.unique(sets)):
        m = np.ones(len(fr), bool) if g == "all" else sets == g
        for name, p in preds.items():
            rep.append({"set": g, "stations": int(m.sum()), "with_frost": int((obs[m] >= thr).sum()), "model": name,
                        "b_median": float(np.median(b_loo[m])) if "field" in name else C.FROST_BIAS,
                        **scores(obs[m], p[m], thr)})
    rep = pd.DataFrame(rep)
    pd.set_option("display.width", 220)
    print(rep.round(2).to_string(index=False), flush=True)

    # the field on the ERA5-Land grid of p04b, from all bias stations
    W, H, tr = era5_grid()
    lon = tr.c + tr.a * (np.arange(W) + 0.5)
    field = np.empty((H, W), "float32")
    b_med = float(np.median(beta))
    for r in range(H):
        lat = np.full(W, tr.f + tr.e * (r + 0.5))
        field[r] = _field(_dist_km(lat, lon, st.lat.to_numpy(), st.lon.to_numpy()), beta, h, w0, b_med)
    dest = R.temp_path(BIAS_NAME)
    prof = dict(width=W, height=H, count=1, dtype="float32", crs="EPSG:4326", transform=tr, nodata=None,
                **{**R.COG_PROFILE, "predictor": 3})
    with rasterio.open(dest, "w", **prof) as dst:
        dst.write(field, 1)
        dst.set_band_description(1, "tmin_bias_station_minus_chelsa")
        dst.update_tags(units="degC", season=season, h_km=f"{h:.0f}", w0=f"{w0}", k=f"{k:.2f}",
                        b_median=f"{b_med:.3f}", stations=str(len(st)),
                        method="b(x) = (sum w_j beta_j + w0 beta_med)/(sum w_j + w0), w = exp(-(d/h)^2/2); beta = "
                               "station - CHELSA tasmin (elevation-adjusted); chosen by leave-one-out CV on frost days "
                               "(v02c_frost_bias_field.py)")
    print(f"field: {field.min():+.2f} … {field.max():+.2f} °C (median {np.median(field):+.2f})", flush=True)
    R.publish(dest)
    R.write_csv(st.round(3), "v02c_frost_bias_stations.csv")
    R.write_csv(cv.round(3), "v02c_frost_bias_cv.csv")
    R.write_csv(rep.round(3), "v02c_frost_bias_sets.csv")
    print(f"→ Release: {BIAS_NAME}, v02c_frost_bias_{{stations,cv,sets}}.csv")


if __name__ == "__main__":
    main()
