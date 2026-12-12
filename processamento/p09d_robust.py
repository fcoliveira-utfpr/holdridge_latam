# -*- coding: utf-8 -*-
"""Plan §3.4 G (H5): signal × noise of the 1961–1990 → 1991–2020 zone change, on the 10 000 V3 points.

The 1961–1990 state is rebuilt at each point by the delta method with three independent products (anomaly of
each month, 1961–90 minus 1991–2020, interpolated bilinearly at the point and added to the CHELSA 1991–2020
inputs; T additive, P × ratio (P0 + 10)/(P1 + 10) in [0.25, 4]):
  TerraClimate (the map, delta_latam_*), ERA5-Land monthly (GEE, 0.1°), CRU TS 4.08 (0.5°, decadal netCDF files
  downloaded to dados_brutos/_tmp and deleted after use).
Frost of 1961–90: the frost map of the reference period (TerraClimate tasmin) for all three (the products differ
little in Tmin trend; noted as a limitation).

A change is robust when the zone of 1961–90 differs from 1991–2020 in all three products (unanimous), or in at least
two (majority); 'robust and reliable' also needs the 1991–2020 zone to be kept in >= 50% of the V9 Monte Carlo
realisations. Shares are of the changed area of TerraClimate (the thinned points over-represent zone edges, so
the absolute percentages are applied to the p05 value).

Outputs (Release): p09d_deltas_points.csv (cache), p09d_robust_points.csv, p09d_robust_latam.csv.
Usage: python p09d_robust.py
"""
import gzip
import shutil
import urllib.request

import numpy as np
import pandas as pd
import rasterio
from scipy.interpolate import RegularGridInterpolator

import config as C
import release as R
from p09b_attribution import _delta_at, _frost_at
from v09_monte_carlo import _axes, _classify

TCOLS = [f"T{m:02d}" for m in range(1, 13)]
PCOLS = [f"P{m:02d}" for m in range(1, 13)]
REF, CUR = C.PERIODS["reference"], C.PERIODS["current"]
P_FLOOR, R_MIN, R_MAX = 10.0, 0.25, 4.0
CRU = "https://crudata.uea.ac.uk/cru/data/hrg/cru_ts_4.08/cruts.2406270035.v4.08/{v}/cru_ts4.08.{a}.{b}.{v}.dat.nc.gz"
DELTAS = "p09d_deltas_points.csv"


def _ratio(p0, p1):
    return np.clip((p0 + P_FLOOR) / (p1 + P_FLOOR), R_MIN, R_MAX)


# --- ERA5-Land (GEE) ---------------------------------------------------------------------------------
def era5land(pts):
    import ee
    ee.Initialize(project="mapbiomas-brazil")
    col = ee.ImageCollection("ECMWF/ERA5_LAND/MONTHLY_AGGR")

    def clim(years, m):
        c = col.filterDate(f"{years[0]}-01-01", f"{years[1] + 1}-01-01").filter(ee.Filter.calendarRange(m, m, "month"))
        t = c.select("temperature_2m").mean().subtract(273.15)
        p = c.select("total_precipitation_sum").mean().multiply(1000)          # m/month → mm/month
        return t, p
    bands = []
    for m in range(1, 13):
        t0, p0 = clim(REF, m)
        t1, p1 = clim(CUR, m)
        bands += [t0.subtract(t1).rename(f"dT{m:02d}"),
                  p0.add(P_FLOOR).divide(p1.add(P_FLOOR)).clamp(R_MIN, R_MAX).rename(f"rP{m:02d}")]
    img = ee.Image.cat(bands).toFloat()
    out = []
    for c0 in range(0, len(pts), 2500):
        sub = pts.iloc[c0:c0 + 2500]
        fc = ee.FeatureCollection([ee.Feature(ee.Geometry.Point([float(r.lon), float(r.lat)]), {"pid": int(r.pid)})
                                   for r in sub.itertuples()])
        # bilinear at the point (ERA5-Land 0.1°); coastal points without a land cell come back as nulls
        got = R.retry(img.resample("bilinear").sampleRegions(fc, scale=11132, geometries=False).getInfo)
        out.append(pd.DataFrame([f["properties"] for f in got["features"]]))
        print(f"  ERA5-Land {c0 + len(sub):,}/{len(pts):,}", flush=True)
    return pd.concat(out).set_index("pid").reindex(pts.pid)


# --- CRU TS 4.08 ---------------------------------------------------------------------------------------
def _cru_decade(var, a):
    """Monthly sums and counts (12, 360, 720) of one CRU decade file, north-up; cached as a small .npz and the
    500 MB netCDF deleted at once (the disk is small)."""
    tmp = C.RAW_DIR / "_tmp" / "cru"
    tmp.mkdir(parents=True, exist_ok=True)
    ck = tmp / f"cru_{var}_{a}_sums.npz"
    if ck.exists():
        z = np.load(ck)
        return z["s"], z["n"], int(z["y0"])
    nc = tmp / f"cru_{var}_{a}.nc"
    if not nc.exists():
        gz = nc.with_suffix(".nc.gz")
        R.retry(urllib.request.urlretrieve, CRU.format(v=var, a=a, b=a + 9), gz)
        with gzip.open(gz) as f, open(nc, "wb") as g:
            shutil.copyfileobj(f, g)
        gz.unlink()
    with rasterio.open(f'NETCDF:"{nc}":{var}') as src:
        nd, flip, nb = src.nodata, src.transform.e > 0, src.count
        S = np.zeros((nb, 360, 720), "float32")
        for k in range(nb):
            d = src.read(k + 1).astype("float32")
            d[(d == nd) | (np.abs(d) > 1e30)] = np.nan
            S[k] = d[::-1] if flip else d
    nc.unlink()
    n = np.isfinite(S)
    np.savez_compressed(ck, s=np.nan_to_num(S), n=n, y0=a)
    return np.nan_to_num(S), n, a


def _cru_clim(var, years):
    """Monthly mean of a CRU variable over the years (12, 360, 720), north-up, NaN = no data."""
    acc, cnt = np.zeros((12, 360, 720)), np.zeros((12, 360, 720))
    for a in range(years[0] - (years[0] - 1) % 10, years[1] + 1, 10):        # decades 1961, 1971, …
        S, n, y0 = _cru_decade(var, a)
        for k in range(S.shape[0]):
            y, m = y0 + k // 12, k % 12
            if years[0] <= y <= years[1]:
                acc[m] += S[k]
                cnt[m] += n[k]
    with np.errstate(invalid="ignore"):
        return np.where(cnt > 0, acc / cnt, np.nan)


def cru(pts):
    lat, lon = pts.lat.to_numpy(), pts.lon.to_numpy()
    ys = 89.75 - 0.5 * np.arange(360)
    xs = -179.75 + 0.5 * np.arange(720)
    out = {}
    for var, key in (("tmp", "dT"), ("pre", "rP")):
        c0, c1 = _cru_clim(var, REF), _cru_clim(var, CUR)
        d = c0 - c1 if var == "tmp" else _ratio(c0, c1)
        for m in range(12):
            a = d[m]
            # fill sea cells with the nearest land value so coastal points interpolate
            from scipy.ndimage import distance_transform_edt
            bad = ~np.isfinite(a)
            idx = distance_transform_edt(bad, return_distances=False, return_indices=True)
            a = a[tuple(idx)]
            f = RegularGridInterpolator((ys[::-1], xs), a[::-1], bounds_error=False, fill_value=None)
            out[f"{key}{m + 1:02d}"] = f(np.column_stack([lat, lon]))
        print(f"  CRU {var} done", flush=True)
    return pd.DataFrame(out, index=pts.pid)


def deltas(pts):
    if R.exists(DELTAS):
        return R.read_csv(DELTAS)
    lon, lat = pts.lon.to_numpy(), pts.lat.to_numpy()
    tc = pd.DataFrame({**{f"dT{m + 1:02d}": v for m, v in enumerate(_delta_at("tas", lon, lat))},
                       **{f"rP{m + 1:02d}": v for m, v in enumerate(_delta_at("pr", lon, lat))}}, index=pts.pid)
    ck = C.RAW_DIR / "_tmp" / "p09d_era5land.csv"
    if ck.exists():
        e5 = pd.read_csv(ck, index_col=0)
    else:
        e5 = era5land(pts)
        ck.parent.mkdir(parents=True, exist_ok=True)
        e5.to_csv(ck)
    d = pd.concat({"terraclimate": tc, "era5land": e5, "cru": cru(pts)}, names=["product", "pid"])
    d = d.reset_index()
    R.write_csv(d, DELTAS)
    shutil.rmtree(C.RAW_DIR / "_tmp" / "cru", ignore_errors=True)
    ck.unlink(missing_ok=True)
    return d


def main():
    p = R.read_csv("v03_points_inputs.csv")
    p = p[p.zona_map > 0].reset_index(drop=True)
    d = deltas(p)
    T1 = p[TCOLS].to_numpy("float32").T
    P1 = p[PCOLS].to_numpy("float32").T
    la, el = p.lat.to_numpy("float32"), p.elev.to_numpy("float32")
    f1 = p.frost.to_numpy(bool)
    f0 = _frost_at("frost_days_latam_1961_1990.tif", p.lon.to_numpy(), p.lat.to_numpy())
    z1 = _classify(T1, P1, la, el, f1)
    zs, okp = {}, np.ones(len(p), bool)
    for prod, g in d.groupby("product"):
        g = g.set_index("pid").reindex(p.pid)
        dT = g[[f"dT{m:02d}" for m in range(1, 13)]].to_numpy("float32").T
        rP = g[[f"rP{m:02d}" for m in range(1, 13)]].to_numpy("float32").T
        ok = np.all(np.isfinite(dT), 0) & np.all(np.isfinite(rP), 0)
        okp &= ok
        z = np.zeros(len(p), "uint16")
        z[ok] = _classify(T1[:, ok] + dT[:, ok], P1[:, ok] * rP[:, ok], la[ok], el[ok], f0[ok])
        zs[prod] = z
        print(f"  {prod}: mean ΔT {np.nanmean(dT):+.2f} °C, mean ln P ratio {np.nanmean(np.log(rP)):+.3f}", flush=True)
    comp = pd.read_csv(C.ROOT / "dados" / "composicao_latam_1991_2020.csv")
    w = np.nan_to_num(comp.groupby("codigo").area_km2.sum().reindex(z1).to_numpy() /
                      pd.Series(z1).value_counts().reindex(z1).to_numpy())
    mc = R.read_csv("v09_points_prob.csv").set_index("pid").p_zona.reindex(p.pid).to_numpy()
    ch = {k: (z != z1) & okp for k, z in zs.items()}
    nch = sum(c.astype(int) for c in ch.values())
    unanimous, majority = nch == len(zs), nch >= 2
    reliable = np.nan_to_num(mc) >= 0.5
    a1 = _axes(z1)
    same_dir = np.ones(len(p), bool)            # products agree on the direction of the thermal and humidity change
    for ax in ("termica", "umidade"):
        sg = np.stack([np.sign(_axes(z)[ax] - a1[ax]) for z in zs.values()])
        same_dir &= np.all(sg == sg[0], 0)
    pts = p[["pid", "lon", "lat"]].assign(z1991=z1, w=w, p_mc=mc, n_products_changed=nch,
                                          **{f"z_{k}": v for k, v in zs.items()})
    R.write_csv(pts, "p09d_robust_points.csv")
    units = pd.read_csv(C.ROOT / "dados" / "unidades_latam.csv").drop_duplicates("id_pais").set_index("id_pais").GID_0
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi("limites_latam.tif")) as s:
        iso = units.reindex([v[0] for v in s.sample(zip(p.lon, p.lat), indexes=1)]).to_numpy()
    rows = []
    for g, m in [("ALL", okp)] + [(c, okp & (iso == c)) for c in pd.unique(iso[pd.notna(iso)])]:
        if m.sum() < 30:
            continue
        ww = w[m]
        base = ww[ch["terraclimate"][m]].sum()
        if base == 0:
            continue
        r = dict(GID_0=g, points=int(m.sum()))
        for k in zs:
            r[f"changed_{k}_%"] = 100 * ww[ch[k][m]].sum() / ww.sum()
        r["robust_majority_share_%"] = 100 * ww[majority[m]].sum() / base
        r["robust_unanimous_share_%"] = 100 * ww[unanimous[m]].sum() / base
        r["robust_unanimous_same_direction_share_%"] = 100 * ww[(unanimous & same_dir)[m]].sum() / base
        r["robust_and_reliable_share_%"] = 100 * ww[(unanimous & same_dir & reliable)[m]].sum() / base
        rows.append(r)
    s = pd.DataFrame(rows).sort_values("points", ascending=False)
    R.write_csv(s, "p09d_robust_latam.csv")
    pd.set_option("display.width", 250)
    print(s.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
