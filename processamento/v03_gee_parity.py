# -*- coding: utf-8 -*-
"""V3 implementation check: Earth Engine (holdridge_ee.py) × Python (agrometeorologiapy via classif.py) on
10 000 points with the same inputs, plus the published map at the same pixels (end-to-end check of p04).

1. inputs: 10 000 of the V6 points (v06_points.csv, stratified by zone, spatially thinned): the monthly CHELSA
   tas/pr normals 1991–2020, elevation and frost days read at each pixel from the Release (same files and
   scale factors as p04); the zone of the main map (band 'zona', before the mode filter) at the same pixel.
2. python: classif.holdridge on those inputs (the p04 call, same settings).
3. gee: the same inputs as a FeatureCollection, rasterised on a dummy 0.01° grid (one point per cell, the
   real latitude is a band), classified by holdridge_ee.holdridge and sampled back.
4. compare: agreement (%) of zone, id38, region, belt; GEE − Python of BT and PET ratio; for each mismatch,
   how close the point is to a class limit (float32 vs float64 arithmetic).

Outputs (Release): v03_points_inputs.csv, v03_parity_points.csv, v03_parity_summary.csv.
Usage: python v03_gee_parity.py [inputs|python|gee|compare]   (no step = all; published steps are skipped)
"""
import sys
import time

import numpy as np
import pandas as pd
import rasterio

import classif as K
import config as C
import release as R
from p02_normals import monthly_normal_name

N_POINTS = 10_000
SEED = 3
INPUTS = "v03_points_inputs.csv"
OUT = "v03_parity_points.csv"
SUMMARY = "v03_parity_summary.csv"
ZONES = "holdridge_latam_1991_2020.tif"
FROST = "frost_days_latam_1991_2020.tif"
TCOLS = [f"T{m:02d}" for m in range(1, 13)]
PCOLS = [f"P{m:02d}" for m in range(1, 13)]


def _sample(name, pts, band=1, scaled=True):
    """Values of one raster at the points (pixel centres), physical units, NaN = no data. Points sorted by
    row so consecutive reads hit GDAL's block cache."""
    def run():
        with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(name)) as s:
            raw = np.array([v[0] for v in s.sample(zip(pts.lon, pts.lat), indexes=band)])
            scale = float(s.tags().get(R.SCALE_TAG, 1)) if scaled else 1.0
            nd = s.nodata
        d = raw.astype("float32") * np.float32(scale) if scale != 1 else raw.astype("float32")
        if nd is not None and not np.isnan(nd):
            d[raw == nd] = np.nan
        return d
    # per-raster checkpoint (resumable; small, deleted once the inputs CSV is published)
    ck = C.RAW_DIR / "_tmp" / "v03" / f"{name.removesuffix('.tif')}_{len(pts)}.npy"
    if ck.exists():
        return np.load(ck)
    d = R.retry(run)
    ck.parent.mkdir(parents=True, exist_ok=True)
    np.save(ck, d)
    return d


def inputs():
    if R.exists(INPUTS):
        print(f"{INPUTS}: already in the Release")
        return
    p = R.read_csv("v06_points.csv")
    rng = np.random.default_rng(SEED)
    per = int(np.ceil(N_POINTS / p.codigo.nunique()))
    take = p.groupby("codigo", group_keys=False).apply(lambda g: g.sample(min(len(g), per), random_state=SEED))
    rest = p.drop(take.index)
    take = pd.concat([take, rest.iloc[rng.permutation(len(rest))[:max(0, N_POINTS - len(take))]]])
    pts = take.sort_values(["row", "col"]).reset_index(drop=True)[["pid", "row", "col", "lon", "lat"]]
    print(f"{len(pts):,} points, reading inputs…", flush=True)
    t0 = time.time()
    pts["zona_map"] = _sample(ZONES, pts, 1, scaled=False).astype("float64")
    pts["elev"] = _sample(f"dem_{C.DOMAIN.lower()}.tif", pts)
    pts["frost_days"] = _sample(FROST, pts)
    for m in range(1, 13):
        pts[f"T{m:02d}"] = _sample(monthly_normal_name("tas", m, "current"), pts)
        pts[f"P{m:02d}"] = _sample(monthly_normal_name("pr", m, "current"), pts)
        print(f"  month {m}: {time.time() - t0:.0f} s", flush=True)
    pts["frost"] = (pts.frost_days.notna() & (pts.frost_days >= C.FROST_THRESHOLD)).astype(int)
    R.write_csv(pts, INPUTS)


def python(pts):
    T = pts[TCOLS].to_numpy("float32").T
    P = pts[PCOLS].to_numpy("float32").T
    r, _ = K.holdridge(T, P, pts.lat.to_numpy("float32"), pts.elev.to_numpy("float32"),
                       frost=pts.frost.to_numpy(bool))
    return pd.DataFrame({"zona_py": r["zona"], "id38_py": r["id"], "regiao_py": r["regiao"], "faixa_py": r["faixa"],
                         "bt_py": r["biotemperatura"], "ratio_py": r["razao_ETP"],
                         "btt_py": r["biotemperatura_termica"],
                         "bt0c_py": r["biotemperatura_nivel_mar_corrigida"]})


def gee(pts, chunk=2000):
    import ee
    import holdridge_ee as H
    ee.Initialize(project="mapbiomas-brazil")
    cell = 0.01
    proj = ee.Projection("EPSG:4326", [cell, 0, 0, 0, -cell, 0])
    props = ["lat_true", "elev", "frost", *TCOLS, *PCOLS]
    out = []
    for c0 in range(0, len(pts), chunk):
        sub = pts.iloc[c0:c0 + chunk]
        feats = []
        for j, (_, r) in enumerate(sub.iterrows()):
            x, y = (j % 100 + 0.5) * cell, -(j // 100 + 0.5) * cell
            d = {k: float(r[k]) for k in ["elev", "frost", *TCOLS, *PCOLS]}
            d["lat_true"], d["k"] = float(r.lat), j
            feats.append(ee.Feature(ee.Geometry.Point([x, y]), d))
        fc = ee.FeatureCollection(feats)
        img = fc.reduceToImage(props, ee.Reducer.first().forEach(props)).reproject(proj)
        res = H.holdridge(img.select(TCOLS), img.select(PCOLS), img.select("elev"), img.select("frost"),
                          img.select("lat_true"), fuzzy=C.FUZZY,
                          region_by="corrected" if C.REGION_BY == "corrigida" else "thermal")
        s = res.addBands(img.select("lat_true")).sampleRegions(fc.select(["k"]), projection=proj, geometries=False)
        got = R.retry(s.getInfo)
        d = pd.DataFrame([f["properties"] for f in got["features"]]).sort_values("k")
        if len(d) != len(sub):
            sys.exit(f"chunk {c0}: {len(d)} of {len(sub)} points came back")
        d.index = sub.index
        out.append(d)
        print(f"  gee {c0 + len(sub):,}/{len(pts):,}", flush=True)
    g = pd.concat(out)
    return g.rename(columns={"zona": "zona_ee", "id38": "id38_ee", "regiao": "regiao_ee", "faixa": "faixa_ee",
                             "biotemperatura": "bt_ee", "razao_ETP": "ratio_ee", "bt_termica": "btt_ee",
                             "bt0c": "bt0c_ee", "lat_true": "lat_ee"}).drop(columns="k")


def compare(d):
    ok = d.zona_map > 0
    rows = []
    for a, b, lab in [("zona_ee", "zona_py", "GEE × Python: full zone"), ("id38_ee", "id38_py", "GEE × Python: id38"),
                      ("regiao_ee", "regiao_py", "GEE × Python: region"), ("faixa_ee", "faixa_py", "GEE × Python: belt"),
                      ("zona_py", "zona_map", "Python × published map: full zone"),
                      ("zona_ee", "zona_map", "GEE × published map: full zone")]:
        eq = d.loc[ok, a].astype(int) == d.loc[ok, b].astype(int)
        rows.append(dict(test=lab, n=int(ok.sum()), agree=int(eq.sum()), agree_pct=100 * eq.mean()))
    for v in ["bt", "ratio", "btt", "bt0c"]:
        diff = (d[f"{v}_ee"] - d[f"{v}_py"]).abs()
        rows.append(dict(test=f"|GEE − Python| {v}", n=int(diff.notna().sum()), max_abs=float(diff.max()),
                         mean_abs=float(diff.mean())))
    s = pd.DataFrame(rows)
    print(s.to_string(index=False))
    bad = d[ok & (d.zona_ee.astype(int) != d.zona_py.astype(int))]
    if len(bad):
        print(f"\n{len(bad)} GEE × Python mismatches; first ones:")
        print(bad[["pid", "lat", "elev", "frost", "zona_ee", "zona_py", "zona_map", "btt_py", "bt0c_py", "bt0c_ee",
                   "ratio_py"]].head(15).to_string(index=False))
    return s


def main(step=None):
    if step in (None, "inputs"):
        inputs()
    if step == "inputs":
        return
    pts = R.read_csv(INPUTS)
    if R.exists(OUT) and step is None:
        d = R.read_csv(OUT)
    else:
        py = python(pts)
        if step == "python":
            print(py.describe().T.to_string())
            return
        d = pd.concat([pts, py, gee(pts)], axis=1)
        R.write_csv(d, OUT)
    R.write_csv(compare(d), SUMMARY)


if __name__ == "__main__":
    main(*sys.argv[1:])
