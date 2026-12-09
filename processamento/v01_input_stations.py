# -*- coding: utf-8 -*-
"""V1 (inputs): station monthly normals 1991–2020 × the CHELSA normals used in the classification (tas, pr).

Two networks, with the ClimaTec series criteria (as in chile_clima p08):
  GHCN-Daily  T: TAVG, else (TMAX + TMIN)/2, no quality flag; valid month ≥ 25 days.
              P: PRCP, no quality flag; valid month ≥ 27 days (total scaled to the whole month).
  NOAA GSOD   T: TEMP from ≥ 4 observations in the day; valid month ≥ 25 days.
              P: days with a complete total (flags D, E, F, G) or no report (I) with no rain/snow in FRSHTT = 0 mm;
              valid month ≥ 27 days (scaled to the whole month).
Station normal: mean of the valid months of each calendar month, with ≥ MIN_YEARS valid years in all 12 months.
Grid: CHELSA 1991–2020 monthly normals at the station pixel (nearest). T is compared raw and adjusted to the
station elevation with LAPSE_RATE (station elevation − DEM pixel mean elevation).

Metrics (series standard): ME, MAE, RMSE, r, Willmott's d, c = r·d (Camargo & Sentelhas 1997), on station annual
values and on station × month normal pairs; for P also the relative bias of the annual total. For Holdridge:
share of stations where grid and station fall in the same log2 interval of annual P (provinces) and of
biotemperature (belts; monthly T limited to [0, 30], D11).
Stations of both networks closer than DUP_KM are counted once in the pooled statistics (GHCN-D kept).

Station series are fetched one by one from the NOAA open-data buckets; the monthly series of each station are cached in
dados_brutos/v01_cache_<domain>/ (small) so the download resumes after a fall.
Outputs (git): dados/v01_inputs_t_<domain>.csv, v01_inputs_p_<domain>.csv (one row per station), v01_inputs_summary_<domain>.csv.

Usage: HOLDRIDGE_DOMAIN=LATAM python v01_input_stations.py [download|analyse]   (default: both)
"""
import io
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import rasterio
import requests

import config as C
import release as R

GHCN = "https://noaa-ghcn-pds.s3.amazonaws.com"
GSOD = "https://noaa-gsod-pds.s3.amazonaws.com"
ISD_HISTORY = "https://www.ncei.noaa.gov/pub/data/noaa/isd-history.csv"
CACHE = C.RAW_DIR / f"v01_cache_{C.DOMAIN.lower()}"
DOM = C.DOMAIN.lower()
Y0, Y1 = C.PERIODS["current"]
MIN_YEARS = 10          # valid years required in each calendar month
DUP_KM = 2.0
P_BINS = [62.5, 125, 250, 500, 1000, 2000, 4000, 8000]   # Holdridge log2 intervals of annual P (mm)
BT_BINS = [1.5, 3, 6, 12, 24]                            # log2 intervals of biotemperature (°C)
ELEV_CLASSES = [-1e9, 500, 1500, 3000, 1e9]
ELEV_LABELS = ["<500 m", "500–1500 m", "1500–3000 m", "≥3000 m"]


def _get(url, tries=4):
    for i in range(tries):
        try:
            r = requests.get(url, timeout=180)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return r.text
        except requests.RequestException:
            if i == tries - 1:
                raise
    return None


def _in_mask(df):
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(f"limites_{C.DOMAIN.lower()}.tif")) as s:
        v = np.array([x for x in s.sample(zip(df.lon, df.lat))])
    df = df.assign(id_pais=v[:, 0], id_adm1=v[:, 1])
    return df[df.id_adm1 > 0].reset_index(drop=True)


def _overlap(y0, y1):
    return np.minimum(y1, Y1) - np.maximum(y0, Y0) + 1


# --- station lists --------------------------------------------------------------------------------
def ghcnd_stations():
    st = pd.read_fwf(io.StringIO(_get(f"{GHCN}/ghcnd-stations.txt")), header=None,
                     colspecs=[(0, 11), (12, 20), (21, 30), (31, 37), (41, 71)],
                     names=["id", "lat", "lon", "elev", "name"])
    inv = pd.read_csv(io.StringIO(_get(f"{GHCN}/ghcnd-inventory.txt")), sep=r"\s+", header=None,
                      names=["id", "lat", "lon", "el", "y0", "y1"])
    inv = inv[inv.el.isin(["TAVG", "TMAX", "TMIN", "PRCP"]) & (_overlap(inv.y0, inv.y1) >= MIN_YEARS)]
    st = st[st.id.isin(inv.id)]
    st = st[(st.lon > C.WEST) & (st.lon < C.EAST) & (st.lat > C.SOUTH) & (st.lat < C.NORTH)]
    st.loc[st.elev < -900, "elev"] = np.nan
    return _in_mask(st)


def gsod_stations():
    h = pd.read_csv(io.StringIO(_get(ISD_HISTORY)), dtype=str).dropna(subset=["LAT", "LON", "BEGIN", "END"])
    h = h[(h.USAF != "999999")]
    st = pd.DataFrame({"id": h.USAF + h.WBAN, "lat": h.LAT.astype(float), "lon": h.LON.astype(float),
                       "elev": pd.to_numeric(h["ELEV(M)"], errors="coerce"), "name": h["STATION NAME"],
                       "y0": h.BEGIN.str[:4].astype(int), "y1": h.END.str[:4].astype(int)})
    st = st[(_overlap(st.y0, st.y1) >= MIN_YEARS) & (st.lat != 0)]
    st = st[(st.lon > C.WEST) & (st.lon < C.EAST) & (st.lat > C.SOUTH) & (st.lat < C.NORTH)]
    st.loc[st.elev < -900, "elev"] = np.nan
    return _in_mask(st.drop_duplicates("id"))


# --- monthly series of one station (year, month, t, p) --------------------------------------------
def _monthly(dates, t, t_ok, p, p_ok):
    d = pd.DataFrame({"date": pd.to_datetime(dates), "t": t.where(t_ok), "p": p.where(p_ok)})
    d = d.drop_duplicates("date")
    g = d.groupby([d.date.dt.year.rename("year"), d.date.dt.month.rename("month")])
    nt, npr, tm, ps = g.t.count(), g.p.count(), g.t.mean(), g.p.sum()
    days = pd.Series([pd.Period(f"{a}-{m:02d}").days_in_month for a, m in nt.index], index=nt.index)
    out = pd.DataFrame({"t": tm.where(nt >= 25), "p": (ps / npr.replace(0, np.nan) * days).where(npr >= 27)})
    return out.dropna(how="all").reset_index()


def ghcnd_series(sid):
    txt = _get(f"{GHCN}/csv/by_station/{sid}.csv")
    if txt is None:
        return pd.DataFrame(columns=["year", "month", "t", "p"])
    d = pd.read_csv(io.StringIO(txt), usecols=["DATE", "ELEMENT", "DATA_VALUE", "Q_FLAG"], dtype={"Q_FLAG": str})
    d = d[d.ELEMENT.isin(["TAVG", "TMAX", "TMIN", "PRCP"]) & d.Q_FLAG.isna()
          & (d.DATE >= Y0 * 10000 + 101) & (d.DATE <= Y1 * 10000 + 1231)]
    if d.empty:
        return pd.DataFrame(columns=["year", "month", "t", "p"])
    w = d.pivot_table(index="DATE", columns="ELEMENT", values="DATA_VALUE", aggfunc="first") / 10.0
    for c in ("TAVG", "TMAX", "TMIN", "PRCP"):
        if c not in w:
            w[c] = np.nan
    t = w.TAVG.fillna((w.TMAX + w.TMIN) / 2)
    return _monthly(pd.to_datetime(w.index.astype(str), format="%Y%m%d"), t, t.notna(), w.PRCP, w.PRCP.notna())


def gsod_series(row):
    parts = []
    for y in range(max(row.y0, Y0), min(row.y1, Y1) + 1):
        txt = _get(f"{GSOD}/{y}/{row.id}.csv")
        if txt:
            parts.append(pd.read_csv(io.StringIO(txt), dtype=str,
                                     usecols=["DATE", "TEMP", "TEMP_ATTRIBUTES", "PRCP", "PRCP_ATTRIBUTES", "FRSHTT"]))
    if not parts:
        return pd.DataFrame(columns=["year", "month", "t", "p"])
    d = pd.concat(parts, ignore_index=True)
    t = pd.to_numeric(d.TEMP, errors="coerce")
    t_ok = (t < 9999) & (pd.to_numeric(d.TEMP_ATTRIBUTES, errors="coerce") >= 4)
    p = pd.to_numeric(d.PRCP, errors="coerce")
    fl = d.PRCP_ATTRIBUTES.str.strip()
    oc = d.FRSHTT.str.strip().str.zfill(6)
    dry = (oc.str[1] == "0") & (oc.str[2] == "0")
    p_ok = (p < 99) & (fl.isin(["D", "E", "F", "G"]) | ((fl == "I") & dry))
    return _monthly(d.DATE, (t - 32) * 5 / 9, t_ok, p * 25.4, p_ok)


def download():
    for net, stations, series in (("ghcnd", ghcnd_stations, lambda r: ghcnd_series(r.id)),
                                  ("gsod", gsod_stations, gsod_series)):
        st = stations()
        folder = CACHE / net
        folder.mkdir(parents=True, exist_ok=True)
        st.to_csv(CACHE / f"{net}_stations.csv", index=False)
        todo = [r for r in st.itertuples() if not (folder / f"{r.id}.csv").exists()]
        print(f"{net}: {len(st)} stations inside the mask, {len(todo)} to fetch", flush=True)

        def job(r):
            try:
                m = series(r)
            except Exception as e:  # noqa: BLE001 — keep going; the station is retried on the next run
                print(f"  {r.id}: {e}", flush=True)
                return
            m.to_csv(folder / f"{r.id}.csv", index=False)

        with ThreadPoolExecutor(12) as ex:
            for i, _ in enumerate(ex.map(job, todo), 1):
                if i % 200 == 0:
                    print(f"  {net}: {i}/{len(todo)}", flush=True)


# --- analysis -------------------------------------------------------------------------------------
def normals(net, var):
    """Station monthly normals of var ('t' or 'p'): DataFrame with id, years_min, obs_m01..m12."""
    rows = []
    for f in sorted((CACHE / net).glob("*.csv")):
        m = pd.read_csv(f)
        if m.empty or m[var].notna().sum() < 12 * MIN_YEARS:
            continue
        m = m.dropna(subset=[var])
        n = m.groupby("month")[var].count().reindex(range(1, 13), fill_value=0)
        if n.min() < MIN_YEARS:
            continue
        mean = m.groupby("month")[var].mean()
        rows.append({"id": f.stem, "years_min": int(n.min()),
                     **{f"obs_m{k:02d}": float(mean[k]) for k in range(1, 13)}})
    return pd.DataFrame(rows)


def sample_grid(df, var):
    pts = list(zip(df.lon, df.lat))
    g = {}
    with rasterio.Env(**R.GDAL_ENV):
        if C.DOMAIN == "CRI":      # one 12-band float32 COG (see p02_normals)
            with rasterio.open(R.vsi(C.normal_name(var))) as s:
                v = np.array([x for x in s.sample(pts)], float)
                v[v == s.nodata] = np.nan
            for m in range(1, 13):
                g[f"grid_m{m:02d}"] = v[:, m - 1]
        else:                      # one scaled-integer COG per month
            for m in range(1, 13):
                with rasterio.open(R.vsi(C.normal_name(var).replace(".tif", f"_m{m:02d}.tif"))) as s:
                    sc, nd = float(s.tags()[R.SCALE_TAG]), s.nodata
                    g[f"grid_m{m:02d}"] = [v[0] * sc if v[0] != nd else np.nan for v in s.sample(pts)]
        with rasterio.open(R.vsi(f"dem_{C.DOMAIN.lower()}.tif")) as s:
            g["elev_grid"] = [float(v[0]) for v in s.sample(pts)]
    return pd.DataFrame(g)


def metrics(pred, obs):
    pred, obs = np.asarray(pred, float), np.asarray(obs, float)
    ok = np.isfinite(pred) & np.isfinite(obs)
    pred, obs = pred[ok], obs[ok]
    e = pred - obs
    ob = obs.mean()
    d = 1 - np.sum(e ** 2) / np.sum((np.abs(pred - ob) + np.abs(obs - ob)) ** 2)
    r = np.corrcoef(pred, obs)[0, 1]
    return {"n": int(ok.sum()), "ME": e.mean(), "MAE": np.abs(e).mean(), "RMSE": np.sqrt((e ** 2).mean()),
            "r": r, "d": d, "c": r * d}


PRIORITY = ["inmet", "wmo", "ghcnd", "gsod"]   # official national normals first


def _wmo_id(net, sid):
    """WMO block/station number when the identifier carries it (used to match the same station across networks)."""
    sid = str(sid)
    if net in ("inmet", "wmo"):
        return sid.strip().zfill(5)[-5:] if sid.strip().isdigit() else None
    if net == "gsod":                                     # USAF = WMO × 10 for synoptic stations
        return sid[:5] if sid[5] == "0" and sid[6:] == "99999" else None
    if net == "ghcnd" and sid[3:6] == "000" and sid[2] in "0M":
        return sid[-5:]
    return None


def _dups(df):
    """Duplicate = same WMO number or within DUP_KM of a station of a higher-priority network (kept once)."""
    dup = pd.Series(False, index=df.index)
    kept_ids, kept_lat, kept_lon = set(), np.array([]), np.array([])
    for net in PRIORITY:
        g = df[df.network == net]
        for r in g.itertuples():
            near = False
            if kept_lat.size:
                h = (np.sin((kept_lat - np.radians(r.lat)) / 2) ** 2 + np.cos(kept_lat) * np.cos(np.radians(r.lat))
                     * np.sin((kept_lon - np.radians(r.lon)) / 2) ** 2)
                near = 6371 * 2 * np.arcsin(np.sqrt(h)).min() < DUP_KM
            if near or (isinstance(r.wmo_id, str) and r.wmo_id in kept_ids):
                dup[r.Index] = True
        keep = g[~dup[g.index]]
        kept_ids |= {w for w in keep.wmo_id if isinstance(w, str)}
        kept_lat = np.r_[kept_lat, np.radians(keep.lat.to_numpy(float))]
        kept_lon = np.r_[kept_lon, np.radians(keep.lon.to_numpy(float))]
    return dup


INMET_FILES = {"t": "TMEDSECA", "p": "PREC", "tmin": "TMIN"}   # INMET 1991–2020 normals (compensated mean T)
WMO_PARAMS = {"t": "tavg", "p": "prcp", "tmin": "tmin"}


def official_normals(var):
    """National 1991–2020 normals (WMO 1203 rules, ≥ 10 years): INMET for Brazil, WMO submissions elsewhere.
    Only stations with all 12 months."""
    tabs = []
    f = C.ROOT / "inmet" / f"Normal-Climatologica-{INMET_FILES[var]}.xlsx"
    if f.exists():
        d = pd.read_excel(f, header=None)
        d = d[pd.to_numeric(d[0], errors="coerce").notna()]
        nm = pd.DataFrame({"id": d[0].astype(int).astype(str).to_numpy()})
        for m in range(1, 13):
            nm[f"obs_m{m:02d}"] = pd.to_numeric(d[2 + m], errors="coerce").to_numpy()
        st = pd.read_csv(C.ROOT / "inmet" / "estacoes_inmet.csv", dtype={"cod_estacao": str})
        st = st.rename(columns={"cod_estacao": "id", "alt": "elev", "municipio": "name"})
        tabs.append(nm.merge(st[["id", "name", "lat", "lon", "elev"]], on="id").assign(network="inmet"))
    f = C.ROOT / "dados" / f"wmo_normals_9120_{DOM}.csv"
    if f.exists():
        w = pd.read_csv(f, dtype={"wmo_id": str})
        w = w[(w.param == WMO_PARAMS[var]) & (w.country != "Brazil")]          # Brazil: INMET's own (larger) set
        w = w.rename(columns={"wmo_id": "id", **{f"m{m:02d}": f"obs_m{m:02d}" for m in range(1, 13)}})
        tabs.append(w[["id", "name", "lat", "lon", "elev"] + [f"obs_m{m:02d}" for m in range(1, 13)]]
                    .assign(network="wmo", years_min=w.noy_min))
    if not tabs:
        return pd.DataFrame()
    df = pd.concat(tabs, ignore_index=True).dropna(subset=[f"obs_m{m:02d}" for m in range(1, 13)])
    return _in_mask(df.reset_index(drop=True))


def build(var):
    gvar = {"t": "tas", "p": "pr", "tmin": "tasmin"}[var]
    tabs = [official_normals(var)]
    for net in (("ghcnd", "gsod") if var != "tmin" else ()):   # tmin: official normals only
        st = pd.read_csv(CACHE / f"{net}_stations.csv", dtype={"id": str})
        nm = normals(net, var)
        if nm.empty:
            continue
        tabs.append(st[["id", "name", "lat", "lon", "elev", "id_pais", "id_adm1"]].merge(nm, on="id")
                    .assign(network=net))
    tabs = [t for t in tabs if not t.empty]
    if not tabs:
        return None
    df = pd.concat(tabs, ignore_index=True)
    df["wmo_id"] = [_wmo_id(n, i) for n, i in zip(df.network, df.id)]
    df = pd.concat([df, sample_grid(df, gvar)], axis=1)
    df = df.dropna(subset=["grid_m01"]).reset_index(drop=True)
    units = pd.read_csv(C.ROOT / "dados" / f"unidades_{C.DOMAIN.lower()}.csv")
    df["GID_0"] = df.id_pais.map(units.drop_duplicates("id_pais").set_index("id_pais").GID_0)
    df["duplicate"] = _dups(df)
    obs = df[[f"obs_m{m:02d}" for m in range(1, 13)]].to_numpy()
    grd = df[[f"grid_m{m:02d}" for m in range(1, 13)]].to_numpy()
    if var in ("t", "tmin"):
        df["dz"] = df.elev - df.elev_grid
        adj = grd - C.LAPSE_RATE * df.dz.fillna(0).to_numpy()[:, None] / 1000
        bt = lambda x: np.clip(x, 0, 30).mean(1)                                     # noqa: E731
        df["obs_annual"], df["grid_annual"], df["grid_adj_annual"] = obs.mean(1), grd.mean(1), adj.mean(1)
        df["obs_bt"], df["grid_bt"], df["grid_adj_bt"] = bt(obs), bt(grd), bt(adj)
        for m in range(1, 13):
            df[f"grid_adj_m{m:02d}"] = adj[:, m - 1]
    else:
        df["obs_annual"], df["grid_annual"] = obs.sum(1), grd.sum(1)
        df["rel_bias"] = 100 * (df.grid_annual - df.obs_annual) / df.obs_annual
    return df


def summarise(df, var):
    rows = []
    pooled = df[~df.duplicate]
    groups = [("all (pooled)", pooled)] + [(f"network {n}", g) for n, g in df.groupby("network")]
    groups += [(f"country {c}", g) for c, g in pooled.groupby("GID_0") if len(g) >= 10]
    ec = pd.cut(pooled.elev.fillna(pooled.elev_grid), ELEV_CLASSES, labels=ELEV_LABELS)
    groups += [(f"elevation {c}", g) for c, g in pooled.groupby(ec, observed=True)]
    variants = [("raw", "grid")] + ([("elevation-adjusted", "grid_adj")] if var in ("t", "tmin") else [])
    for name, g in groups:
        for vname, gcol in variants:
            mon_p = g[[f"{gcol}_m{m:02d}" for m in range(1, 13)]].to_numpy().ravel()
            mon_o = g[[f"obs_m{m:02d}" for m in range(1, 13)]].to_numpy().ravel()
            base = {"variable": var, "group": name, "grid": vname, "stations": len(g)}
            rows.append({**base, "scale": "annual", **metrics(g[f"{gcol}_annual"], g.obs_annual)})
            rows.append({**base, "scale": "monthly normals", **metrics(mon_p, mon_o)})
            if var in ("t", "tmin"):
                if var == "tmin":
                    continue
                rows[-2]["same_log2_interval_%"] = 100 * np.mean(np.digitize(g[f"{gcol}_bt"], BT_BINS)
                                                                 == np.digitize(g.obs_bt, BT_BINS))
            else:
                rows[-2]["same_log2_interval_%"] = 100 * np.mean(np.digitize(g.grid_annual, P_BINS)
                                                                 == np.digitize(g.obs_annual, P_BINS))
                rows[-2]["rel_bias_median_%"] = g.rel_bias.median()
                rows[-2]["within_10_%"] = 100 * np.mean(g.rel_bias.abs() <= 10)
                rows[-2]["within_20_%"] = 100 * np.mean(g.rel_bias.abs() <= 20)
    return pd.DataFrame(rows)


def analyse():
    out = []
    for var in ("t", "p", "tmin"):
        df = build(var)
        if df is None:
            print(f"\n=== {var}: no station passes the criteria ===")
            continue
        df.round(3).to_csv(C.ROOT / "dados" / f"v01_inputs_{var}_{DOM}.csv", index=False)
        s = summarise(df, var)
        out.append(s)
        show = s[(s.scale == "annual") & ~s.group.str.startswith("country")]
        label = {"t": "temperature (°C)", "p": "precipitation (mm)", "tmin": "minimum temperature (°C)"}[var]
        print(f"\n=== {label}: "
              f"{len(df)} stations ({(~df.duplicate).sum()} after removing duplicates) ===")
        print(show.drop(columns=["variable", "scale"]).round(2).to_string(index=False))
    s = pd.concat(out, ignore_index=True)
    s.round(4).to_csv(C.ROOT / "dados" / f"v01_inputs_summary_{DOM}.csv", index=False)
    print(f"\n→ dados/v01_inputs_{{t,p,tmin,summary}}_{DOM}.csv")


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    if stage in ("download", "all"):
        download()
    if stage in ("analyse", "all"):
        analyse()
