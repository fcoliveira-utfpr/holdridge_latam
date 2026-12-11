# -*- coding: utf-8 -*-
"""V6 (functional validation): do the life zones separate productivity, canopy height, biomass and tree cover?

1. sample   Stratified, spatially thinned sample of the main zone map (holdridge_latam_1991_2020.tif, raw `zona`):
            per full zone (id38 × region × belt) with ≥ MIN_PX pixels, up to N_PER_ZONE pixels, at most one per
            THIN × THIN pixel cell (~10 km). Release: v06_points.csv.
2. gee      Earth Engine (D16, project mapbiomas-brazil), sampled at the 1 km points in chunks (interactive, no asset
            upload). Coarser than native → EE pyramids average the 10–30 m products.
              npp        MODIS MOD17A3HGF Npp, mean 2001–2020 (kg C m⁻² yr⁻¹)
              agbd_gedi  GEDI L4B gridded AGBD (MU, Mg ha⁻¹, 1 km, 2019–2023)
              agb_cci    ESA CCI Biomass AGB, mean of the available years (Mg ha⁻¹)
              height     ETH global canopy height 2020 (Lang et al. 2023), mean (m)
              treecover  Hansen GFC treecover2000 (%)
              ghm        Global Human Modification (0–1): natural = ghm < GHM_NATURAL
            Cache (resumable): dados_brutos/v06_cache/chunk_NNN.csv.
3. analyse  On natural points (and all points, as a check), per variable:
              Kruskal–Wallis across zones (≥ MIN_N points), ε² = (H − k + 1)/(n − k); η² of the zone on the ranks
              (share of rank variance between zones)
              humidity gradient: inside each region × belt (a row of hexagons), Spearman ρ between the variable and
              the humidity province (−log2 of the PET-ratio lower limit; desert → rain forest), weighted summary
              Dunn (Holm) between hexagons adjacent in humidity inside the same row: share of pairs that differ
            Release: v06_functional_{points_values,kw,gradient,dunn}.csv; figure figuras/validation/v06_functional.png.
Usage: HOLDRIDGE_DOMAIN=LATAM python v06_functional.py [sample|gee|analyse|bootstrap]   (default: all)
"""
import sys

import numpy as np
import pandas as pd
import rasterio
from scipy import stats

import config as C
import release as R
from agrometeorologiapy.en.climate_classification import _HOLDRIDGE_HEXAGONS

DOM = C.DOMAIN.lower()
ZONES = f"holdridge_{DOM}_1991_2020.tif"
N_PER_ZONE = 400
MIN_PX = 200
THIN = 10
MIN_N = 20
GHM_NATURAL = 0.1
CHUNK = 2500
SEED = 20261210
CACHE = C.RAW_DIR / "v06_cache"
VARS = ["npp", "agbd_gedi", "agb_cci", "height", "treecover"]
LABELS = {"npp": "NPP (kg C m⁻² yr⁻¹)", "agbd_gedi": "GEDI AGBD (Mg ha⁻¹)", "agb_cci": "CCI AGB (Mg ha⁻¹)",
          "height": "Canopy height (m)", "treecover": "Tree cover 2000 (%)"}


# --- 1. sample ------------------------------------------------------------------------------------
def sample():
    rng = np.random.default_rng(SEED)
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(ZONES)) as s:
        z = R.retry(s.read, 1)
        tr = s.transform
    rows, cols = np.nonzero(z)
    code = z[rows, cols]
    del z
    cell = (rows // THIN).astype(np.int64) * 100000 + cols // THIN
    pts = []
    for c in np.unique(code):
        i = np.flatnonzero(code == c)
        if len(i) < MIN_PX:
            continue
        i = rng.permutation(i)
        _, first = np.unique(cell[i], return_index=True)       # one pixel per thinning cell
        i = i[rng.permutation(first)][:N_PER_ZONE]
        pts.append(pd.DataFrame({"codigo": c, "row": rows[i], "col": cols[i]}))
    p = pd.concat(pts, ignore_index=True)
    p["lon"] = tr.c + tr.a * (p.col + 0.5)
    p["lat"] = tr.f + tr.e * (p.row + 0.5)
    p["id38"], p["regiao"], p["faixa"] = p.codigo // 100, p.codigo // 10 % 10, p.codigo % 10
    p.insert(0, "pid", np.arange(len(p)))
    print(f"{len(p):,} points in {p.codigo.nunique()} zones", flush=True)
    R.write_csv(p, "v06_points.csv")


# --- 2. Earth Engine ------------------------------------------------------------------------------
def _stack():
    import ee
    npp = (ee.ImageCollection("MODIS/061/MOD17A3HGF").filterDate("2001-01-01", "2021-01-01").select("Npp")
           .map(lambda i: i.updateMask(i.lt(32700)).multiply(0.0001)).mean().rename("npp"))
    gedi = ee.Image("LARSE/GEDI/GEDI04_B_002").select("MU").rename("agbd_gedi")
    cci = ee.ImageCollection("projects/sat-io/open-datasets/ESA/ESA_CCI_AGB").select("AGB").mean().rename("agb_cci")
    height = ee.Image("users/nlang/ETH_GlobalCanopyHeight_2020_10m_v1").rename("height")
    tc = ee.Image("UMD/hansen/global_forest_change_2023_v1_11").select("treecover2000").rename("treecover")
    ghm = ee.ImageCollection("CSP/HM/GlobalHumanModification").first().rename("ghm")
    return ee.Image.cat([npp, gedi, cci, height, tc, ghm])


def gee():
    import ee
    ee.Initialize(project="mapbiomas-brazil")
    p = R.read_csv("v06_points.csv")
    CACHE.mkdir(parents=True, exist_ok=True)
    img = _stack()
    for k, a in enumerate(range(0, len(p), CHUNK)):
        f = CACHE / f"chunk_{k:03d}.csv"
        if f.exists():
            continue
        d = p.iloc[a:a + CHUNK]
        fc = ee.FeatureCollection([ee.Feature(ee.Geometry.Point([x, y]), {"pid": int(i)})
                                   for i, x, y in zip(d.pid, d.lon, d.lat)])
        for t in range(5):
            try:
                res = img.reduceRegions(fc, ee.Reducer.first(), scale=927.67, tileScale=4).getInfo()
                break
            except ee.EEException as e:
                print(f"  chunk {k}: retry {t + 1} ({str(e)[:80]})", flush=True)
                if t == 4:
                    raise
        out = pd.DataFrame([x["properties"] for x in res["features"]])
        out.reindex(columns=["pid", *VARS, "ghm"]).to_csv(f, index=False)
        print(f"  chunk {k}: {len(out)} points", flush=True)


# --- 3. analysis ----------------------------------------------------------------------------------
def _humidity(id38):
    return -np.log2(np.array([_HOLDRIDGE_HEXAGONS.get(int(i), (None, None, None, np.nan))[3] for i in id38], float))


def _kw(d, v, by="codigo"):
    g = [x[v].to_numpy() for _, x in d.groupby(by) if len(x) >= MIN_N]
    n, k = sum(map(len, g)), len(g)
    if k < 2:
        return dict(n=n, k=k)
    H, p = stats.kruskal(*g)
    r = stats.rankdata(np.concatenate(g))
    grp = np.repeat(np.arange(k), [len(x) for x in g])
    means = pd.Series(r).groupby(grp).transform("mean").to_numpy()
    eta2 = ((means - r.mean()) ** 2).sum() / ((r - r.mean()) ** 2).sum()
    return dict(n=n, k=k, H=H, p=p, eps2=(H - k + 1) / (n - k), eta2_rank=eta2)


def _dunn(a, b, ranks_all_n, tie):
    """Dunn z for two groups given their mean ranks (a, b: (mean rank, n)); ranks over all groups of the test."""
    N = ranks_all_n
    se = np.sqrt((N * (N + 1) / 12 - tie / (12 * (N - 1))) * (1 / a[1] + 1 / b[1]))
    z = (a[0] - b[0]) / se
    return z, 2 * stats.norm.sf(abs(z))


def analyse():
    p = R.read_csv("v06_points.csv")
    vals = pd.concat([pd.read_csv(f) for f in sorted(CACHE.glob("chunk_*.csv"))])
    d = p.merge(vals, on="pid")
    leg = pd.read_csv(C.ROOT / "dados" / f"legenda_zonas_{DOM}.csv").set_index("codigo").classe_en
    d["zone"] = d.codigo.map(leg)
    d["humidity"] = _humidity(d.id38)
    d["natural"] = d.ghm < GHM_NATURAL
    R.write_csv(d, "v06_functional_points_values.csv")
    print(f"{len(d):,} points; natural (gHM < {GHM_NATURAL}): {d.natural.sum():,}", flush=True)

    kw, grad, dunn = [], [], []
    for subset, s in (("natural", d[d.natural]), ("all", d)):
        for v in VARS:
            x = s.dropna(subset=[v])
            kw.append(dict(subset=subset, var=v, level="zone", **_kw(x, v)))
            kw.append(dict(subset=subset, var=v, level="region", **_kw(x, v, "regiao")))
            kw.append(dict(subset=subset, var=v, level="belt", **_kw(x, v, "faixa")))
            kw.append(dict(subset=subset, var=v, level="hexagon (id38)", **_kw(x, v, "id38")))
            for (reg, belt), g in x[x.faixa != 1].groupby(["regiao", "faixa"]):   # nival has no hexagons
                g = g.groupby("id38").filter(lambda t: len(t) >= MIN_N)
                if g.id38.nunique() < 3:
                    continue
                rho, pv = stats.spearmanr(g.humidity, g[v])
                grad.append(dict(subset=subset, var=v, regiao=reg, faixa=belt, n=len(g), hexagons=g.id38.nunique(),
                                 rho=rho, p=pv))
                # Dunn between hexagons adjacent in humidity
                r = stats.rankdata(g[v])
                N = len(r)
                _, cnt = np.unique(r, return_counts=True)
                tie = (cnt ** 3 - cnt).sum()
                mr = pd.Series(r, index=g.index).groupby(g.id38).agg(["mean", "size"])
                hum = mr.index.map(lambda i: _humidity([i])[0])
                mr = mr.assign(h=hum).sort_values("h")
                for (i1, a), (i2, b) in zip(mr.iterrows(), list(mr.iterrows())[1:]):
                    z, pz = _dunn((a["mean"], a["size"]), (b["mean"], b["size"]), N, tie)
                    dunn.append(dict(subset=subset, var=v, regiao=reg, faixa=belt, id38_dry=i1, id38_wet=i2, z=-z, p=pz))
    kw, grad, dunn = pd.DataFrame(kw), pd.DataFrame(grad), pd.DataFrame(dunn)
    # Holm inside each subset × variable
    dunn["p_holm"] = dunn.groupby(["subset", "var"]).p.transform(_holm)
    for t, name in ((kw, "kw"), (grad, "gradient"), (dunn, "dunn")):
        R.write_csv(t, f"v06_functional_{name}.csv")
    with pd.option_context("display.width", 220, "display.max_columns", 20, "display.float_format", "{:.3f}".format):
        print(kw[kw.subset == "natural"].to_string(index=False))
        gs = grad.assign(w=grad.n).groupby(["subset", "var"]).apply(
            lambda t: pd.Series({"rows": len(t), "rho_weighted": np.average(t.rho, weights=t.w),
                                 "rho>0 & p<0.05 %": 100 * ((t.rho > 0) & (t.p < 0.05)).mean()}))
        print(gs.to_string())
        ds = dunn.groupby(["subset", "var"]).apply(
            lambda t: pd.Series({"pairs": len(t), "differ (Holm 0.05) %": 100 * (t.p_holm < 0.05).mean(),
                                 "wetter higher %": 100 * ((t.p_holm < 0.05) & (t.z > 0)).mean()}))
        print(ds.to_string())
    figure(d[d.natural])


def bootstrap(n_boot=500, block_deg=2.0):
    """Spatial block bootstrap (plan, 'Estatística espacial'): blocks of block_deg × block_deg degrees resampled with
    replacement; 95% intervals of ε² (zone, natural points) and of the weighted humidity-gradient ρ."""
    d = R.read_csv("v06_functional_points_values.csv")
    d = d[d.natural]
    d["block"] = (np.floor(d.lat / block_deg) * 1000 + np.floor(d.lon / block_deg)).astype(int)
    blocks = d.block.unique()
    groups = {b: g for b, g in d.groupby("block")}
    rng = np.random.default_rng(SEED)

    def stats_of(x):
        out = {}
        for v in VARS:
            y = x.dropna(subset=[v])
            out[f"{v} eps2"] = _kw(y, v).get("eps2", np.nan)
            rs, ws = [], []
            for _, g in y[y.faixa != 1].groupby(["regiao", "faixa"]):
                g = g.groupby("id38").filter(lambda t: len(t) >= MIN_N)
                if g.id38.nunique() >= 3:
                    rs.append(stats.spearmanr(g.humidity, g[v])[0])
                    ws.append(len(g))
            out[f"{v} rho"] = np.average(rs, weights=ws) if rs else np.nan
        return out

    est = stats_of(d)
    reps = []
    for i in range(n_boot):
        x = pd.concat([groups[b] for b in rng.choice(blocks, len(blocks))], ignore_index=True)
        reps.append(stats_of(x))
        if (i + 1) % 50 == 0:
            print(f"  bootstrap {i + 1}/{n_boot}", flush=True)
    reps = pd.DataFrame(reps)
    res = pd.DataFrame({"estimate": pd.Series(est), "ci2.5": reps.quantile(0.025), "ci97.5": reps.quantile(0.975)})
    res = res.rename_axis("stat").reset_index().assign(blocks=len(blocks), block_deg=block_deg, n_boot=n_boot)
    R.write_csv(res, "v06_functional_bootstrap.csv")
    with pd.option_context("display.float_format", "{:.3f}".format):
        print(res.to_string(index=False))


def _holm(q):
    q = q.to_numpy()
    o = np.argsort(q)
    m = len(q)
    adj = np.maximum.accumulate((m - np.arange(m)) * q[o])
    out = np.empty(m)
    out[o] = np.minimum(adj, 1)
    return out


def figure(d):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = C.ROOT / "figuras" / "validation"
    out.mkdir(parents=True, exist_ok=True)
    basal = d[(d.faixa == 0) & d.regiao.isin([5, 6, 7])]
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.2), constrained_layout=True)
    names = {5: "Warm temperate", 6: "Subtropical", 7: "Tropical"}
    for ax, v in zip(axs, ["npp", "agbd_gedi", "height"]):
        for k, (reg, c) in enumerate(((5, "#7a9e3a"), (6, "#e0a030"), (7, "#2a6f97"))):
            g = basal[basal.regiao == reg].dropna(subset=[v])
            st = g.groupby("humidity")[v].describe()[["25%", "50%", "75%", "count"]]
            st = st[st["count"] >= MIN_N]
            x = st.index + (k - 1) * 0.12
            ax.errorbar(x, st["50%"], yerr=[st["50%"] - st["25%"], st["75%"] - st["50%"]], fmt="o-", c=c, ms=4,
                        lw=1, capsize=2, label=names[reg])
        ax.set_xlabel("Humidity province (dry → wet)")
        ax.set_ylabel(LABELS[v])
    axs[0].legend(frameon=False)
    fig.suptitle("Basal belt, natural points (gHM < 0.1): median and IQR by humidity province", fontsize=10)
    fig.savefig(out / "v06_functional.png", dpi=200)
    print(f"  → {out / 'v06_functional.png'}")


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    if step in ("sample", "all") and not R.exists("v06_points.csv"):
        sample()
    if step in ("gee", "all"):
        gee()
    if step in ("analyse", "all"):
        analyse()
    if step in ("bootstrap", "all"):
        bootstrap()
