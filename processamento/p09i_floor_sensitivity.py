# -*- coding: utf-8 -*-
"""Review round 1 (S12): sensitivity of the 1961–1990 → 1991–2020 change to the precipitation floor and the clip of
the delta-method ratio (eq. 4, gee_delta_reference: r = (P_6190 + F) / (P_9120 + F), clipped to [0.25, 4]).

On the 10 000 V3 points (v03_points_inputs.csv, CHELSA 1991–2020 inputs at the pixel), the monthly TerraClimate means
of 1961–1990 and 1991–2020 are sampled at each point (Earth Engine, 4 km; cache dados_brutos/_tmp/p09i_tc_means.npz),
the P ratio is rebuilt for each variant and the 1961–1990 state classified (T and frost as in p09b). Changed share
with the design weights (R3) and its bootstrap 95% interval; the floor-10/clip variant at the same points is the
reference, so the differences isolate the floor and the clip.

Release: p09i_floor_sensitivity.csv.
Usage: HOLDRIDGE_DOMAIN=LATAM python p09i_floor_sensitivity.py
"""
import numpy as np
import pandas as pd

import config as C
import design_weights
import release as R
from p09b_attribution import PCOLS, TCOLS, _delta_at, _frost_at
from v09_monte_carlo import _axes, _classify

CACHE = C.RAW_DIR / "_tmp" / "p09i_tc_means.npz"
VARIANTS = [("floor 1, clip", 1.0, True), ("floor 10, clip (main)", 10.0, True), ("floor 30, clip", 30.0, True),
            ("floor 1, no clip", 1.0, False), ("floor 10, no clip", 10.0, False)]
R_MIN, R_MAX = 0.25, 4.0
N_BOOT = 500
SEED = 20261212


def tc_means(lon, lat):
    if CACHE.exists():
        z = np.load(CACHE)
        return z["p6190"], z["p9120"]
    import ee
    ee.Initialize(project="mapbiomas-brazil")
    tc = ee.ImageCollection("IDAHO_EPSCOR/TERRACLIMATE").select("pr")

    def clim(y0, y1, tag):
        return ee.Image.cat([tc.filterDate(f"{y0}-01-01", f"{y1 + 1}-01-01")
                             .filter(ee.Filter.calendarRange(m, m, "month")).mean().rename(f"{tag}{m:02d}")
                             for m in range(1, 13)])
    img = clim(1961, 1990, "a").addBands(clim(1991, 2020, "b")).toFloat()
    rows = []
    for c0 in range(0, len(lon), 2500):
        fc = ee.FeatureCollection([ee.Feature(ee.Geometry.Point([float(x), float(y)]), {"k": int(i)})
                                   for i, x, y in zip(range(c0, c0 + 2500), lon[c0:c0 + 2500], lat[c0:c0 + 2500])])
        got = R.retry(img.sampleRegions(fc, scale=4638.3, geometries=False).getInfo)
        rows += [f["properties"] for f in got["features"]]
        print(f"  TerraClimate means {c0 + 2500}", flush=True)
    d = pd.DataFrame(rows).set_index("k").reindex(range(len(lon)))
    a = d[[f"a{m:02d}" for m in range(1, 13)]].to_numpy("float32").T
    b = d[[f"b{m:02d}" for m in range(1, 13)]].to_numpy("float32").T
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(CACHE, p6190=a, p9120=b)
    return a, b


def main():
    p = R.read_csv("v03_points_inputs.csv")
    p = p[p.zona_map > 0].reset_index(drop=True)
    lon, lat = p.lon.to_numpy(), p.lat.to_numpy()
    T1, P1 = p[TCOLS].to_numpy("float32").T, p[PCOLS].to_numpy("float32").T
    la, el = lat.astype("float32"), p.elev.to_numpy("float32")
    f1 = p.frost.to_numpy(bool)
    f0 = _frost_at("frost_days_latam_1961_1990.tif", lon, lat)
    T0 = T1 + _delta_at("tas", lon, lat)
    z1 = _classify(T1, P1, la, el, f1)
    a1 = _axes(z1)
    w = design_weights.weights(p)
    a, b = tc_means(lon, lat)
    have = np.isfinite(a).all(0) & np.isfinite(b).all(0)
    # map delta (0.1°, floor 10, clip) at the same points, for reference
    rows = [("map delta 0.1° (floor 10, clip)", _delta_at("pr", lon, lat))]
    for name, fl, clip in VARIANTS:
        r = (a + fl) / (b + fl)
        rows.append((name, np.clip(r, R_MIN, R_MAX) if clip else r))
    rng = np.random.default_rng(SEED)
    boot = [rng.integers(0, have.sum(), have.sum()) for _ in range(N_BOOT)]
    out = []
    for name, r in rows:
        z0 = _classify(T0, P1 * np.where(np.isfinite(r), r, 1.0), la, el, f0)
        ch = (z0 != z1)[have]
        hum = (_axes(z0)["umidade"] != a1["umidade"])[have]
        ww = w[have]
        bs = [100 * (ww[i] * ch[i]).sum() / ww[i].sum() for i in boot]
        clipped = 100 * np.mean((r[:, have] <= R_MIN) | (r[:, have] >= R_MAX))
        out.append(dict(variant=name, points=int(have.sum()), changed_pct=100 * (ww * ch).sum() / ww.sum(),
                        ci_lo=np.percentile(bs, 2.5), ci_hi=np.percentile(bs, 97.5),
                        humidity_axis_changed_pct=100 * (ww * hum).sum() / ww.sum(),
                        point_months_at_clip_pct=clipped))
    d = pd.DataFrame(out)
    R.write_csv(d.round(3), "p09i_floor_sensitivity.csv")
    print(d.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
