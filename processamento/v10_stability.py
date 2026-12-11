# -*- coding: utf-8 -*-
"""V10 stability: life zone of each year 1991–2020 against the zone of the normal, on the V3 points.

Each year is built by the delta method used for 1961–1990 (p02 reference): CHELSA 1991–2020 monthly normal at
the point + TerraClimate anomaly of that year-month (T additive; P as the ratio (P_y + 10)/(P_norm + 10), limited
to [0.25, 4]), with TerraClimate sampled at the point (~4 km). Frost stays the normal one (frost days are a
climatological property; one cold winter does not make a frost line). Then the same classification as p04.

Result: per point, % of the 30 years in the normal zone (and per axis: region, belt, thermal class, humidity
province); area-weighted (zone area / points of the zone) by zone and country; per year, % of the area in
another zone (wet/dry and warm/cold years: ENSO).

Outputs (Release): v10_anomalies_points.csv (cache of the GEE step), v10_stability_points.csv,
v10_stability_{zone,year}.csv.
Usage: python v10_stability.py [gee|analyse]   (no step = both)
"""
import sys

import numpy as np
import pandas as pd

import config as C
import release as R
from v09_monte_carlo import _axes, _classify

YEARS = range(C.PERIODS["current"][0], C.PERIODS["current"][1] + 1)
P_FLOOR, R_MIN, R_MAX = 10.0, 0.25, 4.0
ANOM = "v10_anomalies_points.csv"
TCOLS = [f"T{m:02d}" for m in range(1, 13)]
PCOLS = [f"P{m:02d}" for m in range(1, 13)]


def gee(pts, chunk=2500):
    """TerraClimate anomalies (year-month − 1991–2020 month mean) at the points: dT and P ratio, 30 × 12 each."""
    if R.exists(ANOM):
        return R.read_csv(ANOM)
    import ee
    ee.Initialize(project="mapbiomas-brazil")
    tc = ee.ImageCollection("IDAHO_EPSCOR/TERRACLIMATE")
    a0, a1 = C.PERIODS["current"]

    def tmean(i):
        return i.select("tmmx").add(i.select("tmmn")).multiply(0.05)

    clim_t, clim_p = {}, {}
    for m in range(1, 13):
        cm = tc.filterDate(f"{a0}-01-01", f"{a1 + 1}-01-01").filter(ee.Filter.calendarRange(m, m, "month"))
        clim_t[m], clim_p[m] = cm.map(tmean).mean(), cm.select("pr").mean()
    out = []
    for y in YEARS:
        bands = []
        for m in range(1, 13):
            i = tc.filterDate(f"{y}-{m:02d}-01", ee.Date(f"{y}-{m:02d}-01").advance(1, "month")).first()
            bands.append(tmean(i).subtract(clim_t[m]).rename(f"dT{m:02d}"))
            bands.append(i.select("pr").add(P_FLOOR).divide(clim_p[m].add(P_FLOOR)).clamp(R_MIN, R_MAX)
                         .rename(f"rP{m:02d}"))
        img = ee.Image.cat(bands).toFloat()
        for c0 in range(0, len(pts), chunk):
            sub = pts.iloc[c0:c0 + chunk]
            fc = ee.FeatureCollection([ee.Feature(ee.Geometry.Point([float(r.lon), float(r.lat)]), {"pid": int(r.pid)})
                                       for r in sub.itertuples()])
            got = R.retry(img.sampleRegions(fc, scale=4638.3, geometries=False).getInfo)
            d = pd.DataFrame([f["properties"] for f in got["features"]])
            out.append(d.assign(year=y))
        print(f"  {y}: {sum(len(o) for o in out if o.year.iloc[0] == y):,} points with TerraClimate", flush=True)
    a = pd.concat(out, ignore_index=True)
    R.write_csv(a, ANOM)
    return a


def analyse(pts, an):
    pts = pts[pts.zona_map > 0].reset_index(drop=True)
    lat, elev = pts.lat.to_numpy("float32"), pts.elev.to_numpy("float32")
    frost = pts.frost.to_numpy(bool)
    T0 = pts[TCOLS].to_numpy("float32").T
    P0 = pts[PCOLS].to_numpy("float32").T
    base = _classify(T0, P0, lat, elev, frost)
    ax0 = _axes(base)
    comp = pd.read_csv(C.ROOT / "dados" / "composicao_latam_1991_2020.csv")
    w = (comp.groupby("codigo").area_km2.sum().reindex(base).to_numpy() /
         pd.Series(base).value_counts().reindex(base).to_numpy())
    w = np.nan_to_num(w)
    same = {k: np.zeros(len(pts)) for k in ax0}
    nyear = np.zeros(len(pts))
    per_year = []
    for y in YEARS:
        a = an[an.year == y].drop_duplicates("pid").set_index("pid").reindex(pts.pid)
        ok = a[[f"dT{m:02d}" for m in range(1, 13)] + [f"rP{m:02d}" for m in range(1, 13)]].notna().all(1).to_numpy()
        dT = a[[f"dT{m:02d}" for m in range(1, 13)]].to_numpy("float32").T
        rP = a[[f"rP{m:02d}" for m in range(1, 13)]].to_numpy("float32").T
        z = _classify(T0[:, ok] + dT[:, ok], P0[:, ok] * rP[:, ok], lat[ok], elev[ok], frost[ok])
        ax = _axes(z)
        for k in same:
            same[k][ok] += ax[k] == ax0[k][ok]
        nyear[ok] += 1
        ch = ax["zona"] != ax0["zona"][ok]
        tw, th = ax["termica"] - ax0["termica"][ok], ax["umidade"] - ax0["umidade"][ok]
        ww = w[ok]
        per_year.append(dict(year=y, n=int(ok.sum()), other_zone_pct=100 * ww[ch].sum() / ww.sum(),
                             warmer_pct=100 * ww[tw > 0].sum() / ww.sum(), colder_pct=100 * ww[tw < 0].sum() / ww.sum(),
                             wetter_pct=100 * ww[th > 0].sum() / ww.sum(), drier_pct=100 * ww[th < 0].sum() / ww.sum(),
                             mean_dT=float(np.nanmean(dT[:, ok])), mean_lnP=float(np.nanmean(np.log(rP[:, ok])))))
    keep = nyear > 0
    st = pts.loc[keep, ["pid", "lon", "lat"]].assign(zona=base[keep], n_years=nyear[keep],
                                                     **{f"pct_{k}": 100 * same[k][keep] / nyear[keep] for k in same})
    R.write_csv(st, "v10_stability_points.csv")
    st["w"] = w[keep]
    z = (st.groupby("zona").apply(lambda g: pd.Series({"n": len(g), "area_km2": g.w.sum(),
                                                       "pct_years_same_zone": np.average(g.pct_zona, weights=g.w),
                                                       "share_stable_ge90": 100 * g.w[g.pct_zona >= 90].sum() / g.w.sum()}))
         .reset_index())
    R.write_csv(z, "v10_stability_zone.csv")
    yr = pd.DataFrame(per_year)
    R.write_csv(yr, "v10_stability_year.csv")
    print("area-weighted % of years in the normal class:")
    for k in same:
        print(f"  {k}: {np.average(st[f'pct_{k}'], weights=st.w):.1f}")
    print(f"share of area with the normal zone in >= 90% of years: "
          f"{100 * st.w[st.pct_zona >= 90].sum() / st.w.sum():.1f}%; in < 50%: "
          f"{100 * st.w[st.pct_zona < 50].sum() / st.w.sum():.1f}%")
    print(yr.round(2).to_string(index=False))


def main(step=None):
    pts = R.read_csv("v03_points_inputs.csv")
    an = gee(pts)
    if step != "gee":
        analyse(pts, an)


if __name__ == "__main__":
    main(*sys.argv[1:])
