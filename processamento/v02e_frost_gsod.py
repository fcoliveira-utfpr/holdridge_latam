# -*- coding: utf-8 -*-
"""V2e (frost): observed frost days from GSOD daily minimum temperature, south of 10° S, × the frost maps.

Why: the regional bias field (v02c) has no station of its own in Paraguay and few in Bolivia and the Chaco, where
the field changed the zones the most (v02d: Paraguay 8.9% of its area). GSOD (NOAA Global Summary of the Day)
has daily MIN for airports and synoptic stations in all these countries and is independent of the field wherever
no field station lies within INDEP_KM.

Daily MIN (°F): only 55–75% of the days carry a true reported minimum (MIN_ATTRIBUTES blank); the rest ("*") is
the lowest of the hourly synoptic readings, which can miss the night minimum. Two estimates of frost days/yr
(Tmin < 0 °C), both reported:
  frost_obs_all   all days (true + hourly-derived): a lower bound (an hourly reading < 0 °C is a frost day);
                  complete year ≥ 330 days.
  frost_obs_true  true minima only, as a rate scaled to 365.25 days; year kept with ≥ 180 true-minimum days.
A station needs ≥ MIN_YEARS such years in 1991–2020 (each estimate on its own years).
Stations: the GSOD list of the V1 cache (v01_input_stations.py), lat < LAT_MAX.

Cache (resumable): dados_brutos/v02e_gsod_tmin/<id>.csv (year, month, n/f0 all days, nt/f0t true minima).
Output (Release): v02e_frost_gsod_stations.csv (per station) and v02e_frost_gsod_scores.csv (per country and
subset, for the main map and the b = −2.4 map).
Usage: HOLDRIDGE_DOMAIN=LATAM python v02e_frost_gsod.py [download|analyse]   (default: both)
"""
import io
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import rasterio

import config as C
import release as R
from v01_input_stations import CACHE as V1_CACHE, GSOD, _get
from v02c_frost_bias_field import _dist_km, scores

DOM = C.DOMAIN.lower()
Y0, Y1 = C.PERIODS["current"]
LAT_MAX = -10.0
MIN_YEARS = 10
INDEP_KM = 5.0
CACHE = C.RAW_DIR / "v02e_gsod_tmin"
MAPS = {"main": "frost_days_latam_1991_2020.tif", "Tmin field": "frost_days_latam_1991_2020_tminfield.tif",
        "b -2.4": "frost_days_latam_1991_2020_b-2.4.tif"}


def stations():
    st = pd.read_csv(V1_CACHE / "gsod_stations.csv", dtype={"id": str})
    return st[(st.lat < LAT_MAX) & (st.y1 >= Y0) & (st.y0 <= Y1)].reset_index(drop=True)


def station_tmin(row):
    rows = []
    for y in range(max(int(row.y0), Y0), min(int(row.y1), Y1) + 1):
        txt = _get(f"{GSOD}/{y}/{row.id}.csv")
        if not txt:
            continue
        d = pd.read_csv(io.StringIO(txt), dtype=str, usecols=["DATE", "MIN", "MIN_ATTRIBUTES"])
        t = pd.to_numeric(d.MIN, errors="coerce")
        true = d.MIN_ATTRIBUTES.fillna("").str.strip() != "*"
        d = pd.DataFrame({"date": pd.to_datetime(d.DATE), "t": (t - 32) * 5 / 9, "true": true})[t < 9999]
        d = d.drop_duplicates("date")
        for m, x in d.groupby(d.date.dt.month):
            xt = x[x.true]
            rows.append({"year": y, "month": m, "n": len(x), "f0": int((x.t < 0).sum()),
                         "nt": len(xt), "f0t": int((xt.t < 0).sum())})
    return pd.DataFrame(rows, columns=["year", "month", "n", "f0", "nt", "f0t"])


def download():
    CACHE.mkdir(parents=True, exist_ok=True)
    st = stations()
    todo = [r for r in st.itertuples() if not (CACHE / f"{r.id}.csv").exists()]
    print(f"GSOD south of {LAT_MAX}°: {len(st)} stations, {len(todo)} to fetch", flush=True)

    def job(r):
        try:
            station_tmin(r).to_csv(CACHE / f"{r.id}.csv", index=False)
        except Exception as e:  # noqa: BLE001 — retried on the next run
            print(f"  {r.id}: {e}", flush=True)

    with ThreadPoolExecutor(12) as ex:
        for i, _ in enumerate(ex.map(job, todo), 1):
            if i % 50 == 0:
                print(f"  {i}/{len(todo)}", flush=True)


def analyse():
    st = stations()
    recs = []
    for r in st.itertuples():
        f = CACHE / f"{r.id}.csv"
        if not f.exists():
            continue
        m = pd.read_csv(f)
        if m.empty:
            continue
        yr = m.groupby("year")[["n", "f0", "nt", "f0t"]].sum()
        ya, yt = yr[yr.n >= 330], yr[yr.nt >= 180]
        if len(ya) < MIN_YEARS and len(yt) < MIN_YEARS:
            continue
        recs.append({"id": r.id, "name": r.name, "lat": r.lat, "lon": r.lon, "elev": r.elev, "id_pais": r.id_pais,
                     "years_all": len(ya), "frost_obs_all": ya.f0.mean() if len(ya) >= MIN_YEARS else np.nan,
                     "years_with_frost_%": 100 * (ya.f0 > 0).mean() if len(ya) >= MIN_YEARS else np.nan,
                     "years_true": len(yt), "true_min_share_%": 100 * yr.nt.sum() / max(yr.n.sum(), 1),
                     "frost_obs_true": (yt.f0t / yt.nt * 365.25).mean() if len(yt) >= MIN_YEARS else np.nan})
    df = pd.DataFrame(recs)
    units = pd.read_csv(C.ROOT / "dados" / f"unidades_{DOM}.csv").drop_duplicates("id_pais")
    df["GID_0"] = df.id_pais.map(units.set_index("id_pais").GID_0)
    # independence from the bias field: no field station within INDEP_KM
    fs = R.read_csv("v02c_frost_bias_stations.csv")
    dmin = _dist_km(df.lat.to_numpy(), df.lon.to_numpy(), fs.lat.to_numpy(), fs.lon.to_numpy()).min(1)
    df["dist_field_station_km"] = dmin
    df["independent"] = dmin >= INDEP_KM
    pts = list(zip(df.lon, df.lat))
    with rasterio.Env(**R.GDAL_ENV):
        for label, name in MAPS.items():
            with rasterio.open(R.vsi(name)) as s:
                sc = float(s.tags()[R.SCALE_TAG])
                df[f"frost_grid {label}"] = [v[0] * sc if v[0] != s.nodata else np.nan for v in s.sample(pts)]
        with rasterio.open(R.vsi(f"dem_{DOM}.tif")) as s:
            df["elev_grid"] = [v[0] for v in s.sample(pts)]
    df = df.dropna(subset=[f"frost_grid {k}" for k in MAPS]).reset_index(drop=True)
    print(f"{len(df)} GSOD stations with ≥ {MIN_YEARS} usable years "
          f"({df.independent.sum()} independent of the bias field)", flush=True)

    thr = C.FROST_THRESHOLD
    rows = []
    groups = [("all", "all", df), ("all", "independent", df[df.independent])]
    for g, x in df.groupby("GID_0"):
        groups += [(g, "all", x), (g, "independent", x[x.independent])]
    for (g, subset, x0), est in ((gr, e) for gr in groups for e in ("frost_obs_all", "frost_obs_true")):
        x = x0.dropna(subset=[est])
        if x.empty:
            continue
        obs = x[est].to_numpy()
        for label in MAPS:
            rows.append({"country": g, "subset": subset, "observed": est, "stations": len(x),
                         "with_frost": int((obs >= thr).sum()), "map": label,
                         **scores(obs, x[f"frost_grid {label}"].to_numpy(), thr)})
    res = pd.DataFrame(rows)
    pd.set_option("display.width", 220)
    print(res.round(2).to_string(index=False))
    show = df[df.GID_0 == "PRY"][["name", "lat", "lon", "elev", "years_all", "frost_obs_all", "years_with_frost_%",
                                   "true_min_share_%", "years_true", "frost_obs_true",
                                   "frost_grid main", "frost_grid Tmin field", "frost_grid b -2.4", "independent"]]
    print("\nParaguay:\n" + show.round(1).to_string(index=False))
    R.write_csv(df.round(3), "v02e_frost_gsod_stations.csv")
    R.write_csv(res.round(3), "v02e_frost_gsod_scores.csv")
    print("→ Release: v02e_frost_gsod_stations.csv, v02e_frost_gsod_scores.csv")


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    if step in ("download", "all"):
        download()
    if step in ("analyse", "all"):
        analyse()
