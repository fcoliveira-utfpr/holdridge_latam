# -*- coding: utf-8 -*-
"""Summary per country and per first-level unit for the site and the atlas (plan §6).

One pass over the 1 km grid in row stripes (inputs read from the Release through /vsicurl/):
  zone composition 1961–1990 and 1991–2020 (raw `zona` band, as p05), majority zone, change 1961–90 → 1991–2020
  by kind (as p05), area-weighted means of BT, thermal BT, P, PET and PET ratio, and elevation (mean, min, max).
Coarser grids (unit id read from the overview of limites_latam.tif):
  1/4 (~4 km): monthly CHELSA tas/pr (climogram), Monte Carlo probability of the zone (V9), climate velocity
               (median of |v|);
  0.1°: trends 1981–2024 (mean Sen slope, % of the area with an FDR-significant increase / decrease).
Outputs (repository, small, used by the site): dados/atlas_unidades.csv, dados/atlas_paises.csv,
  dados/composicao_unidades.json (country and unit: [[code, % area], …] ≥ 0.5% per period),
  dados/mensal_unidades.json (country and unit: tas, pr per month), dados/paises_latam.geojson.
Resumable: one checkpoint per 1 km stripe in dados_brutos/_tmp/p06.
Usage: HOLDRIDGE_DOMAIN=LATAM python p06_units.py
"""
import json

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import Window

import classif as K
import config as C
import release as R
from p05_change import _axes

DOM = C.DOMAIN.lower()
STRIPE = 1200
MIN_PCT = 0.5
CK = C.ROOT / "dados_brutos" / "_tmp" / "p06"
OUT = C.ROOT / "dados"
PERIODS = {"1961_1990": f"holdridge_{DOM}_1961_1990.tif", "1991_2020": f"holdridge_{DOM}_1991_2020.tif"}
VARS = ["biotemperatura", "biotemperatura_termica", "P_anual", "ETP_anual", "razao_ETP"]
KINDS = ["changed", "warmer", "colder", "drier", "wetter", "region_changed", "belt_changed"]


def _codes():
    c = set()
    for f in OUT.glob(f"legenda_zonas_{DOM}*.csv"):
        c |= set(pd.read_csv(f).codigo.astype(int))
    return np.array(sorted(c))


def stripes(n_adm, codes):
    """Per-stripe sums (area, composition, change kinds, variables, elevation) indexed by id_adm1."""
    CK.mkdir(parents=True, exist_ok=True)
    lut = np.full(10000, -1, np.int64)
    lut[codes] = np.arange(len(codes))
    nc = len(codes)
    with rasterio.Env(**R.GDAL_ENV):
        src = {p: rasterio.open(R.vsi(f)) for p, f in PERIODS.items()}
        src["lim"] = rasterio.open(R.vsi(f"limites_{DOM}.tif"))
        src["vars"] = rasterio.open(R.vsi(R.vrt_or_tif(f"holdridge_vars_{DOM}_1991_2020.tif")))
        src["dem"] = rasterio.open(R.vsi(f"dem_{DOM}.tif"))
        vb = [list(src["vars"].descriptions).index(v) + 1 for v in VARS]
        H, W, tr = src["lim"].height, src["lim"].width, src["lim"].transform
        area_row = K.area_km2(tr, (H, 1))[:, 0]
        for r0 in range(0, H, STRIPE):
            ck = CK / f"s{r0:05d}.npz"
            if ck.exists():
                continue
            h = min(STRIPE, H - r0)
            win = Window(0, r0, W, h)
            adm = R.retry(src["lim"].read, 2, window=win).astype(np.int64)
            z = {p: R.retry(src[p].read, 1, window=win).astype(np.int64) for p in PERIODS}
            land = (adm > 0) & (z["1991_2020"] > 0)
            res = {"area": np.zeros(n_adm + 1), "elev_min": np.full(n_adm + 1, np.inf),
                   "elev_max": np.full(n_adm + 1, -np.inf)}
            if land.any():
                a = np.broadcast_to(area_row[r0:r0 + h, None], (h, W))[land].astype("float64")
                u = adm[land]
                bc = lambda w: np.bincount(u, weights=w, minlength=n_adm + 1)  # noqa: E731
                res["area"] = bc(a)
                for p in PERIODS:
                    zi = lut[z[p][land]]
                    ok = zi >= 0
                    res["comp_" + p] = np.bincount(u[ok] * nc + zi[ok], weights=a[ok],
                                                   minlength=(n_adm + 1) * nc).reshape(n_adm + 1, nc)
                z0, z1 = z["1961_1990"][land], z["1991_2020"][land]
                both = (z0 > 0).astype("float64")
                t0, h0, g0, b0 = _axes(z0)
                t1, h1, g1, b1 = _axes(z1)
                dh = np.nan_to_num(h1 - h0)
                res["area_both"] = bc(a * both)
                for k, m in {"changed": z0 != z1, "warmer": t1 > t0, "colder": t1 < t0, "drier": dh > 0,
                             "wetter": dh < 0, "region_changed": g0 != g1, "belt_changed": b0 != b1}.items():
                    res[k] = bc(a * both * m)
                V = R.retry(src["vars"].read, vb, window=win)
                for v, x in zip(VARS, V):
                    x = x[land].astype("float64")
                    f = np.isfinite(x)
                    res["sum_" + v] = bc(np.where(f, x * a, 0))
                    res["w_" + v] = bc(np.where(f, a, 0))
                e = R.retry(src["dem"].read, 1, window=win)[land].astype("float64")
                f = np.isfinite(e) & (e > -1000)
                res["sum_elev"], res["w_elev"] = bc(np.where(f, e * a, 0)), bc(np.where(f, a, 0))
                np.minimum.at(res["elev_min"], u[f], e[f])
                np.maximum.at(res["elev_max"], u[f], e[f])
            np.savez_compressed(ck, **res)
            print(f"  rows {r0}–{r0 + h}", flush=True)
        for s in src.values():
            s.close()
    tot = {}
    for ck in sorted(CK.glob("s*.npz")):
        d = np.load(ck)
        for k in d.files:
            if k == "elev_min":
                tot[k] = np.minimum(tot.get(k, np.inf), d[k])
            elif k == "elev_max":
                tot[k] = np.maximum(tot.get(k, -np.inf), d[k])
            else:
                tot[k] = tot.get(k, 0) + d[k]
    return tot


def _read_coarse(name, band, shape, resampling=rasterio.enums.Resampling.nearest):
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(name)) as s:
        x = R.retry(s.read, band, out_shape=shape, resampling=resampling).astype("float64")
        if s.nodata is not None and not np.isnan(s.nodata):
            x[x == s.nodata] = np.nan
        return x, s.transform * s.transform.scale(s.width / shape[1], s.height / shape[0])


def coarse(n_adm):
    """Monthly climogram, MC probability, velocity (1/4) and trends (0.1°) per id_adm1."""
    ck = CK / "coarse.npz"
    if ck.exists():
        return dict(np.load(ck))
    with rasterio.open(R.vsi(f"limites_{DOM}.tif")) as s:
        H, W = s.height, s.width
    out = {}
    for fac, key in ((4, "q"), (12, "t")):
        sh = (int(np.ceil(H / fac)), int(np.ceil(W / fac)))
        if key == "t":
            with rasterio.open(R.vsi(f"p09_trends_{DOM}_1981_2024.tif")) as s:
                sh = s.shape
        adm, tr = _read_coarse(f"limites_{DOM}.tif", 2, sh)
        adm = np.nan_to_num(adm).astype(np.int64)
        a = K.area_km2(tr, sh).astype("float64")
        m = adm > 0
        u, w = adm[m], a[m]

        def mean(x):
            f = np.isfinite(x[m])
            s_ = np.bincount(u[f], weights=(x[m] * w)[f], minlength=n_adm + 1)
            n_ = np.bincount(u[f], weights=w[f], minlength=n_adm + 1)
            return s_, n_

        if key == "q":
            for v, sc in (("tas", 0.01), ("pr", 0.1)):
                for mth in range(1, 13):
                    x, _ = _read_coarse(f"chelsa_{DOM}_{v}_normal_1991_2020_m{mth:02d}.tif", 1, sh,
                                        rasterio.enums.Resampling.average)
                    out[f"sum_{v}{mth:02d}"], out[f"w_{v}{mth:02d}"] = mean(x * sc)
                    print(f"  {v} {mth:02d}", flush=True)
            x, _ = _read_coarse(f"v09_map_prob_{DOM}.tif", 1, sh)
            out["sum_mc"], out["w_mc"] = mean(x)
            x, _ = _read_coarse(f"p09c_velocity_{DOM}.tif", 1, sh)
            df = pd.DataFrame({"u": u, "v": np.abs(x[m])}).dropna()
            med = df.groupby("u").v.median()
            out["vel_median"] = np.full(n_adm + 1, np.nan)
            out["vel_median"][med.index.values] = med.values
        else:
            with rasterio.open(R.vsi(f"p09_trends_{DOM}_1981_2024.tif")) as s:
                desc = list(s.descriptions)
                T = {d: s.read(i + 1).astype("float64") for i, d in enumerate(desc)}
            for var in ("btt", "bt", "log2p", "log2ratio"):
                sen = T[f"{var}_sen_per_decade"]
                fdr = T[f"{var}_fdr_q0.1"] == 1
                out[f"sum_{var}"], out[f"w_{var}"] = mean(sen)
                out[f"up_{var}"], _ = mean(np.where(np.isfinite(sen), (fdr & (sen > 0)).astype(float), np.nan))
                out[f"down_{var}"], _ = mean(np.where(np.isfinite(sen), (fdr & (sen < 0)).astype(float), np.nan))
    np.savez_compressed(ck, **out)
    return out


def _div(s, w):
    return np.where(w > 0, s / np.where(w > 0, w, 1), np.nan)


def table(tot, co, codes, ids):
    """Per-key table (key = id_adm1 or country index after aggregation)."""
    a = tot["area"][ids]
    t = pd.DataFrame({"area_km2": a.round(1)})
    for p in PERIODS:
        comp = tot["comp_" + p][ids]
        t[f"zona_{p}"] = codes[comp.argmax(1)]
        t[f"pct_zona_{p}"] = (100 * comp.max(1) / np.maximum(comp.sum(1), 1e-9)).round(1)
    for k in KINDS:
        t[k + "_pct"] = (100 * _div(tot[k][ids], tot["area_both"][ids])).round(2)
    for v in VARS:
        t[v] = _div(tot["sum_" + v][ids], tot["w_" + v][ids]).round(2)
    t["elev_mean"] = _div(tot["sum_elev"][ids], tot["w_elev"][ids]).round(0)
    t["elev_min"] = np.where(np.isfinite(tot["elev_min"][ids]), tot["elev_min"][ids], np.nan).round(0)
    t["elev_max"] = np.where(np.isfinite(tot["elev_max"][ids]), tot["elev_max"][ids], np.nan).round(0)
    t["mc_p_same_zone"] = _div(co["sum_mc"][ids], co["w_mc"][ids]).round(3)
    t["velocity_km_decade_median"] = co["vel_median"][ids].round(2)
    for var, sc in (("btt", 1), ("bt", 1), ("log2p", 1), ("log2ratio", 1)):
        t[f"{var}_sen_decade"] = (sc * _div(co["sum_" + var][ids], co["w_" + var][ids])).round(4)
        t[f"{var}_up_pct"] = (100 * _div(co["up_" + var][ids], co["w_" + var][ids])).round(1)
        t[f"{var}_down_pct"] = (100 * _div(co["down_" + var][ids], co["w_" + var][ids])).round(1)
    return t


def _aggregate(d, groups, n):
    """Sums per group (country) of per-adm arrays; min/max/median handled by the caller."""
    out = {}
    for k, v in d.items():
        v = np.asarray(v)
        if k == "elev_min":
            out[k] = np.full(n, np.inf)
            np.minimum.at(out[k], groups, v)
        elif k == "elev_max":
            out[k] = np.full(n, -np.inf)
            np.maximum.at(out[k], groups, v)
        elif k == "vel_median":
            continue
        elif v.ndim == 2:
            out[k] = np.zeros((n, v.shape[1]))
            np.add.at(out[k], groups, v)
        else:
            out[k] = np.zeros(n)
            np.add.at(out[k], groups, v)
    return out


def main():
    units = pd.read_csv(OUT / f"unidades_{DOM}.csv")
    n_adm = int(units.id_adm1.max())
    codes = _codes()
    tot = stripes(n_adm, codes)
    co = coarse(n_adm)
    ids = units.id_adm1.values

    ut = table(tot, co, codes, ids)
    ut.insert(0, "GID_1", units.GID_1.values)
    ut.insert(1, "NAME_1", units.NAME_1.values)
    ut.insert(2, "GID_0", units.GID_0.values)
    ut.insert(3, "COUNTRY", units.COUNTRY.values)

    # countries (index 1..n) and LATAM (index 0): aggregate the per-adm sums
    countries = units.drop_duplicates("GID_0").sort_values("COUNTRY").reset_index(drop=True)
    gidx = {g: i + 1 for i, g in enumerate(countries.GID_0)}
    grp = np.zeros(n_adm + 1, np.int64)
    grp[units.id_adm1.values] = units.GID_0.map(gidx).values
    nG = len(countries) + 1
    totc = _aggregate({k: v for k, v in tot.items()}, grp, nG)
    coc = _aggregate(co, grp, nG)
    for d in (totc, coc):     # LATAM = sum of the countries (index 0 is empty)
        for k, v in d.items():
            if k == "elev_min":
                v[0] = v[1:].min()
            elif k == "elev_max":
                v[0] = v[1:].max()
            else:
                v[0] = v[1:].sum(0)
    # median velocity per country: area-weighted median of the unit medians (approximation, documented)
    vm = np.full(nG, np.nan)
    for i in range(nG):
        sel = np.where((grp == i) if i else (grp > 0))[0]
        v, w = co["vel_median"][sel], tot["area"][sel]
        f = np.isfinite(v) & (w > 0)
        if f.any():
            o = np.argsort(v[f])
            cw = np.cumsum(w[f][o])
            vm[i] = v[f][o][np.searchsorted(cw, cw[-1] / 2)]
    coc["vel_median"] = vm
    ct = table(totc, coc, codes, np.arange(nG))
    ct.insert(0, "GID_0", ["LATAM"] + list(countries.GID_0))
    ct.insert(1, "COUNTRY", ["Latin America"] + list(countries.COUNTRY))
    ut.to_csv(OUT / "atlas_unidades.csv", index=False)
    ct.to_csv(OUT / "atlas_paises.csv", index=False)

    comp, mensal = {}, {}
    for keyset, T, CO, keys in ((ids, tot, co, units.GID_1.values), (np.arange(nG), totc, coc, ct.GID_0.values)):
        for i, k in zip(keyset, keys):
            comp[k] = {}
            for p in PERIODS:
                c = T["comp_" + p][i]
                s = c.sum()
                if s <= 0:
                    continue
                pc = 100 * c / s
                o = np.argsort(-pc)
                comp[k][p] = [[int(codes[j]), round(float(pc[j]), 1)] for j in o if pc[j] >= MIN_PCT]
            mensal[k] = {v: [None if not np.isfinite(x) else round(float(x), 1) for x in
                             (_div(CO[f"sum_{v}{m:02d}"][i], CO[f"w_{v}{m:02d}"][i]) for m in range(1, 13))]
                         for v in ("tas", "pr")}
    dump = dict(ensure_ascii=False, separators=(",", ":"))
    (OUT / "composicao_unidades.json").write_text(json.dumps(comp, **dump), encoding="utf-8")
    (OUT / "mensal_unidades.json").write_text(json.dumps(mensal, **dump), encoding="utf-8")

    adm = gpd.read_file(OUT / f"adm1_{DOM}.geojson")
    pais = adm.dissolve("GID_0", as_index=False)[["GID_0", "COUNTRY", "geometry"]]
    pais["geometry"] = pais.geometry.simplify(0.02, preserve_topology=True)
    pais.to_file(OUT / f"paises_{DOM}.geojson", driver="GeoJSON", COORDINATE_PRECISION=4)

    with pd.option_context("display.width", 250, "display.max_columns", 40):
        print(ct[["GID_0", "area_km2", "zona_1991_2020", "pct_zona_1991_2020", "changed_pct", "warmer_pct",
                  "drier_pct", "wetter_pct", "biotemperatura", "P_anual", "mc_p_same_zone",
                  "velocity_km_decade_median", "btt_sen_decade", "btt_up_pct", "log2p_down_pct"]].to_string(index=False))
    print(f"{len(ut)} units, {ut.area_km2.gt(0).sum()} with data")


if __name__ == "__main__":
    main()
