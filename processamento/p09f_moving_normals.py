# -*- coding: utf-8 -*-
"""Plan §3.4 F: moving 30-year normals (windows ending 1930…2024), on the 10 000 V3 points.

Delta method at the point, as for 1961–1990: CHELSA 1991–2020 inputs + the window anomaly of each month,
T additive (window mean − 1991–2020 mean) and P as the ratio (P + 10)/(P̄1991–2020 + 10) averaged over the window
(= (window mean + 10)/(normal + 10)), limited to [0.25, 4]. Monthly anomalies, each against its own product's
1991–2020 normal: CRU TS 4.08 (0.5°, bilinear, 1901–1957) and TerraClimate (point, 1958–2024), spliced in 1958.
Frost days of a window: interpolated linearly in the window's annual ΔT between the 1991–2020 (ΔT = 0) and the
1961–1990 frost maps (ΔT of 1961–90 at the point), clipped at 0, threshold as in p04.
Low support: mean CRU station count (stn) over the window < 1 → flagged (Amazonia, Andes early in the century).

Products: share of area (points weighted by zone area / points of the zone) in another zone than 1961–1990, per
window end year, with a bootstrap 95% band (points); share per thermal class and humidity province; year of the
first change after 1990 (first window end year whose zone differs from the 1961–90 window); time of emergence
(first end year after which the zone stays outside the set of zones of the windows ending 1960–1990);
change rate before and after 1980 (slope of the changed share, % per decade).
Check: the window 1961–1990 must equal the 1961–90 map at the points (delta at 0.1° vs point: near 100%).

Outputs (Release): p09f_anomalies_points.npz (cache), p09f_windows_points.csv, p09f_windows_latam.csv,
p09f_emergence_latam.csv.
Usage: python p09f_moving_normals.py [data|analyse]
"""
import gzip
import io
import shutil
import sys
import time
import urllib.request

import numpy as np
import pandas as pd
import rasterio
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import distance_transform_edt

import config as C
import release as R
from p09b_attribution import _delta_at
from p09d_robust import CRU
from v09_monte_carlo import _axes, _classify

TCOLS = [f"T{m:02d}" for m in range(1, 13)]
PCOLS = [f"P{m:02d}" for m in range(1, 13)]
P_FLOOR, R_MIN, R_MAX = 10.0, 0.25, 4.0
FIRST_YEAR, LAST_YEAR, SPLICE = 1901, 2024, 1958
CRU_LAST = 2023
WIN = 30
ANOM = "p09f_anomalies_points.npz"
TMP = C.RAW_DIR / "_tmp" / "p09f"
N_BOOT = 300
SEED = 20261212


# --- data --------------------------------------------------------------------------------------------
def _cru_points(var, lon, lat):
    """CRU monthly values (n_months, n_points) of var and the station count, 1901–CRU_LAST, one decade file at a time."""
    TMP.mkdir(parents=True, exist_ok=True)
    ys = 89.75 - 0.5 * np.arange(360)
    xs = -179.75 + 0.5 * np.arange(720)
    q = np.column_stack([lat, lon])
    vals, stns, fill_idx = [], [], None
    for a in range(FIRST_YEAR, CRU_LAST + 1, 10):
        b = min(a + 9, CRU_LAST)
        ck = TMP / f"cru_{var}_{a}.npz"
        if ck.exists():
            z = np.load(ck)
            vals.append(z["v"])
            stns.append(z["s"])
            continue
        nc = TMP / f"cru_{var}_{a}.nc"
        gz = nc.with_suffix(".nc.gz")
        R.retry(urllib.request.urlretrieve, CRU.format(v=var, a=a, b=b), gz)
        with gzip.open(gz) as f, open(nc, "wb") as g:
            shutil.copyfileobj(f, g)
        gz.unlink()
        out_v, out_s = [], []
        for name, out in ((var, out_v), ("stn", out_s)):
            with rasterio.open(f'NETCDF:"{nc}":{name}') as src:
                nd, flip = src.nodata, src.transform.e > 0
                for k in range(src.count):
                    d = src.read(k + 1).astype("float32")
                    d[(d == nd) | (np.abs(d) > 1e30) | (d < -1e3)] = np.nan
                    d = d[::-1] if flip else d
                    if name == var and fill_idx is None:
                        fill_idx = distance_transform_edt(~np.isfinite(d), return_distances=False, return_indices=True)
                    d = d[tuple(fill_idx)] if name == var else np.nan_to_num(d)
                    f = RegularGridInterpolator((ys[::-1], xs), d[::-1], bounds_error=False, fill_value=None)
                    out.append(f(q).astype("float32"))
        nc.unlink()
        np.savez_compressed(ck, v=np.array(out_v), s=np.array(out_s))
        vals.append(np.array(out_v))
        stns.append(np.array(out_s))
        print(f"  CRU {var} {a}–{b}", flush=True)
    return np.concatenate(vals), np.concatenate(stns)


def _tc_points(pts):
    """TerraClimate monthly T and P (n_months, n_points), SPLICE–LAST_YEAR, sampled at the points (GEE)."""
    import ee
    ee.Initialize(project="mapbiomas-brazil")
    tc = ee.ImageCollection("IDAHO_EPSCOR/TERRACLIMATE")
    T, P = [], []
    for y in range(SPLICE, LAST_YEAR + 1):
        ck = TMP / f"tc_{y}.npz"
        if ck.exists():
            z = np.load(ck)
            T.append(z["t"])
            P.append(z["p"])
            continue
        col = tc.filterDate(f"{y}-01-01", f"{y + 1}-01-01")
        img = (col.map(lambda i: i.select("tmmx").add(i.select("tmmn")).multiply(0.05)).toBands().rename(TCOLS)
               .addBands(col.select("pr").toBands().rename(PCOLS)).toFloat())
        rows = []
        for c0 in range(0, len(pts), 2500):
            sub = pts.iloc[c0:c0 + 2500]
            fc = ee.FeatureCollection([ee.Feature(ee.Geometry.Point([float(r.lon), float(r.lat)]), {"k": int(i)})
                                       for i, r in zip(range(c0, c0 + len(sub)), sub.itertuples())])
            got = R.retry(img.sampleRegions(fc, scale=4638.3, geometries=False).getInfo)
            rows += [f["properties"] for f in got["features"]]
        d = pd.DataFrame(rows).set_index("k").reindex(range(len(pts)))
        t, p = d[TCOLS].to_numpy("float32").T, d[PCOLS].to_numpy("float32").T
        np.savez_compressed(ck, t=t, p=p)
        T.append(t)
        P.append(p)
        print(f"  TerraClimate {y}", flush=True)
    return np.concatenate(T), np.concatenate(P)


def data(pts):
    if R.exists(ANOM):
        z = np.load(R.read_bytes(ANOM))
        return {k: z[k] for k in z.files}
    lon, lat = pts.lon.to_numpy(), pts.lat.to_numpy()
    ct, stn = _cru_points("tmp", lon, lat)
    cp, _ = _cru_points("pre", lon, lat)
    tt, tp = _tc_points(pts)

    def anoms(T, P, y0):
        nY = T.shape[0] // 12
        T, P = T[:nY * 12].reshape(nY, 12, -1), P[:nY * 12].reshape(nY, 12, -1)
        i0, i1 = 1991 - y0, 2020 - y0 + 1
        cT, cP = np.nanmean(T[i0:i1], 0), np.nanmean(P[i0:i1], 0)
        return T - cT, (P + P_FLOOR) / (cP + P_FLOOR)
    aT_c, rP_c = anoms(ct, cp, FIRST_YEAR)
    aT_t, rP_t = anoms(tt, tp, SPLICE)
    n_cru = SPLICE - FIRST_YEAR
    aT = np.concatenate([aT_c[:n_cru], aT_t])
    rP = np.concatenate([rP_c[:n_cru], rP_t])
    st = stn[:(CRU_LAST - FIRST_YEAR + 1) * 12].reshape(-1, 12, len(pts)).mean(1)          # per year
    st = np.concatenate([st, np.repeat(st[-1:], LAST_YEAR - CRU_LAST, 0)])
    out = dict(aT=aT.astype("float32"), rP=rP.astype("float32"), stn=st.astype("float32"),
               years=np.arange(FIRST_YEAR, LAST_YEAR + 1))
    buf = io.BytesIO()
    np.savez_compressed(buf, **out)
    path = R.temp_path(ANOM)
    path.write_bytes(buf.getvalue())
    R.publish(path)
    shutil.rmtree(TMP, ignore_errors=True)
    return out


def _frost_days(name, lon, lat):
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(name)) as s:
        raw = np.array([v[0] for v in s.sample(zip(lon, lat))]).astype("float64")
        scale, nd = float(s.tags()[R.SCALE_TAG]), s.nodata
    return np.where(raw == nd, 0.0, raw * scale)


# --- analysis ----------------------------------------------------------------------------------------
def analyse(pts, d):
    lon, lat = pts.lon.to_numpy(), pts.lat.to_numpy()
    T1 = pts[TCOLS].to_numpy("float32").T
    P1 = pts[PCOLS].to_numpy("float32").T
    la, el = lat.astype("float32"), pts.elev.to_numpy("float32")
    fd1 = _frost_days("frost_days_latam_1991_2020.tif", lon, lat)
    fd0 = _frost_days("frost_days_latam_1961_1990.tif", lon, lat)
    dT_ref = _delta_at("tas", lon, lat).mean(0)
    years = d["years"]
    ends = np.arange(FIRST_YEAR + WIN - 1, LAST_YEAR + 1)
    Z = np.zeros((len(ends), len(pts)), "uint16")
    low = np.zeros((len(ends), len(pts)), bool)
    meanT = np.zeros(len(ends))
    for k, e in enumerate(ends):
        sl = (years >= e - WIN + 1) & (years <= e)
        dT = np.nanmean(d["aT"][sl], 0)                         # (12, N)
        rP = np.clip(np.nanmean(d["rP"][sl], 0), R_MIN, R_MAX)
        dTa = dT.mean(0)
        with np.errstate(divide="ignore", invalid="ignore"):
            fd = np.where(np.abs(dT_ref) > 0.02, fd1 + (fd0 - fd1) * dTa / dT_ref, fd1)
        frost = np.maximum(fd, 0) >= C.FROST_THRESHOLD
        Z[k] = _classify(T1 + dT.astype("float32"), P1 * rP.astype("float32"), la, el, frost)
        low[k] = d["stn"][sl].mean(0) < 1
        meanT[k] = np.nanmean(dTa)
    comp = pd.read_csv(C.ROOT / "dados" / "composicao_latam_1991_2020.csv")
    z1 = _classify(T1, P1, la, el, pts.frost.to_numpy(bool))
    w = np.nan_to_num(comp.groupby("codigo").area_km2.sum().reindex(z1).to_numpy() /
                      pd.Series(z1).value_counts().reindex(z1).to_numpy())
    i6190 = int(np.flatnonzero(ends == 1990)[0])
    ref = Z[i6190]
    # check against the 1961–90 map
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi("holdridge_latam_1961_1990.tif")) as s:
        zmap = np.array([v[0] for v in s.sample(zip(lon, lat), indexes=1)])
    print(f"check: window 1961–1990 = 1961–90 map at {100 * (ref == zmap).mean():.1f}% of the points", flush=True)
    rng = np.random.default_rng(SEED)
    boot = rng.integers(0, len(pts), (N_BOOT, len(pts)))
    rows = []
    a_ref = _axes(ref)
    for k, e in enumerate(ends):
        ch = Z[k] != ref
        ak = _axes(Z[k])
        bs = [(w[b] * ch[b]).sum() / w[b].sum() for b in boot]
        r = dict(end_year=int(e), mean_dT_vs_1991_2020=meanT[k], changed_vs_1961_1990_pct=100 * (w * ch).sum() / w.sum(),
                 ci_low=100 * np.percentile(bs, 2.5), ci_high=100 * np.percentile(bs, 97.5),
                 warmer_pct=100 * w[ak["termica"] > a_ref["termica"]].sum() / w.sum(),
                 colder_pct=100 * w[ak["termica"] < a_ref["termica"]].sum() / w.sum(),
                 drier_pct=100 * w[(ak["umidade"] < a_ref["umidade"]) & (ak["umidade"] >= 0)].sum() / w.sum(),
                 wetter_pct=100 * w[ak["umidade"] > a_ref["umidade"]].sum() / w.sum(),
                 low_support_pct=100 * w[low[k]].sum() / w.sum())
        for t in range(1, 8):
            r[f"T{t}_pct"] = 100 * w[ak["termica"] == t].sum() / w.sum()
        rows.append(r)
    win = pd.DataFrame(rows)
    # change rate before/after 1980 (slope of the changed share, % per decade)
    for lab, m in (("<=1980", win.end_year <= 1980), (">1980", win.end_year > 1980)):
        sl = np.polyfit(win.end_year[m], win.changed_vs_1961_1990_pct[m], 1)[0] * 10
        print(f"changed share slope {lab}: {sl:+.2f} % per decade", flush=True)
    R.write_csv(win, "p09f_windows_latam.csv")
    # first change after 1990 and time of emergence
    after = ends > 1990
    first = np.full(len(pts), np.nan)
    for k in np.flatnonzero(after):
        new = np.isnan(first) & (Z[k] != ref)
        first[new] = ends[k]
    env_idx = np.flatnonzero((ends >= 1960) & (ends <= 1990))
    outside = np.ones((len(ends), len(pts)), bool)
    for k in env_idx:
        outside &= Z != Z[k][None, :]
    toe = np.full(len(pts), np.nan)
    stays = np.flip(np.cumprod(np.flip(outside, 0), 0), 0).astype(bool)       # outside from k to the last window
    for k in range(len(ends)):
        new = np.isnan(toe) & stays[k] & (ends[k] > 1990)
        toe[new] = ends[k]
    units = pd.read_csv(C.ROOT / "dados" / "unidades_latam.csv").drop_duplicates("id_pais").set_index("id_pais").GID_0
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi("limites_latam.tif")) as s:
        iso = units.reindex([v[0] for v in s.sample(zip(lon, lat), indexes=1)]).to_numpy()
    out = pts[["pid", "lon", "lat"]].assign(GID_0=iso, w=w, zone_1961_1990=ref, zone_last=Z[-1], first_change=first,
                                            emergence=toe, low_support_1930=low[0])
    R.write_csv(out, "p09f_windows_points.csv")
    rows = []
    for g, m in [("ALL", np.ones(len(pts), bool))] + [(c, iso == c) for c in pd.unique(iso[pd.notna(iso)])]:
        if m.sum() < 30:
            continue
        ww = w[m]
        rows.append(dict(GID_0=g, points=int(m.sum()),
                         changed_by_2024_pct=100 * ww[np.isfinite(first[m])].sum() / ww.sum(),
                         emerged_by_2024_pct=100 * ww[np.isfinite(toe[m])].sum() / ww.sum(),
                         median_first_change=float(np.nanmedian(first[m])) if np.isfinite(first[m]).any() else np.nan,
                         median_emergence=float(np.nanmedian(toe[m])) if np.isfinite(toe[m]).any() else np.nan,
                         low_support_1930_pct=100 * ww[low[0][m]].sum() / ww.sum()))
    em = pd.DataFrame(rows).sort_values("points", ascending=False)
    R.write_csv(em, "p09f_emergence_latam.csv")
    pd.set_option("display.width", 250)
    print(win.iloc[::10][["end_year", "mean_dT_vs_1991_2020", "changed_vs_1961_1990_pct", "ci_low", "ci_high",
                          "warmer_pct", "drier_pct", "wetter_pct", "low_support_pct"]].round(2).to_string(index=False))
    print(win.tail(3)[["end_year", "mean_dT_vs_1991_2020", "changed_vs_1961_1990_pct", "warmer_pct"]].round(2)
          .to_string(index=False))
    print(em.round(1).to_string(index=False))


def main(step=None):
    pts = R.read_csv("v03_points_inputs.csv")
    pts = pts[pts.zona_map > 0].reset_index(drop=True)
    t0 = time.time()
    d = data(pts)
    print(f"data ready, {time.time() - t0:.0f} s", flush=True)
    if step != "data":
        analyse(pts, d)


if __name__ == "__main__":
    main(*sys.argv[1:])
