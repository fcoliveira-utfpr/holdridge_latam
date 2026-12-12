# -*- coding: utf-8 -*-
"""Review round 1, item R2: moving normals with a single product, noise floor between products and early variability.

p09f splices CRU TS (windows before 1958) onto TerraClimate (from 1958), exactly where early and recent change are
compared. Here, on the same 10 000 V3 points, with the same delta method and frost interpolation as p09f and the
design weights of design_weights.py:

  series      share of area in another zone than the product's own 1961–1990 window, per window end year, for
              CRU TS alone (1930–2023), TerraClimate alone (1987–2024) and the old splice (bootstrap 95% band)
  noise       share of area where CRU TS and TerraClimate put the same window in different zones (window ends
              1987–2023): the product noise floor
  variability CRU TS only: share of area that changes zone between two windows 30 years apart (end years e and
              e + 30), for every e from 1930 to 1994, so that 1990 → 2020 can be read against the earlier spread

Inputs: p09f_anomalies_points.npz (CRU before 1958 and TerraClimate after, both relative to their own 1991–2020),
CRU TS 4.08 tmp/pre at the points 1951–2023 (downloaded one decade at a time, cached in dados_brutos/_tmp/p09f and
published as p09g_cru_points.npz).
Outputs (Release): p09g_cru_points.npz (cache), p09g_series_latam.csv, p09g_noise_latam.csv,
p09g_variability_latam.csv, p09g_series_points.csv.
Usage: HOLDRIDGE_DOMAIN=LATAM python p09g_single_product.py [data|analyse]
"""
import io
import shutil
import sys
import time

import numpy as np
import pandas as pd

import config as C
import design_weights
import p09f_moving_normals as F
import release as R
from p09b_attribution import _delta_at
from v09_monte_carlo import _axes, _classify

CRU_CACHE = "p09g_cru_points.npz"
CRU_FROM = 1951
SEED = 20261213
N_BOOT = 300


def cru_data(pts):
    if R.exists(CRU_CACHE):
        z = np.load(R.read_bytes(CRU_CACHE))
        return {k: z[k] for k in z.files}
    lon, lat = pts.lon.to_numpy(), pts.lat.to_numpy()
    first = F.FIRST_YEAR
    F.FIRST_YEAR = CRU_FROM                                    # _cru_points loops over decades from FIRST_YEAR
    try:
        ct, stn = F._cru_points("tmp", lon, lat)
        cp, _ = F._cru_points("pre", lon, lat)
    finally:
        F.FIRST_YEAR = first
    out = dict(t=ct.astype("float32"), p=cp.astype("float32"), stn=stn.astype("float32"),
               years=np.arange(CRU_FROM, F.CRU_LAST + 1))
    buf = io.BytesIO()
    np.savez_compressed(buf, **out)
    path = R.temp_path(CRU_CACHE)
    path.write_bytes(buf.getvalue())
    R.publish(path)
    shutil.rmtree(F.TMP, ignore_errors=True)
    return out


def _anoms(T, P, y0):
    nY = T.shape[0] // 12
    T, P = T[:nY * 12].reshape(nY, 12, -1), P[:nY * 12].reshape(nY, 12, -1)
    i0, i1 = 1991 - y0, 2020 - y0 + 1
    cT, cP = np.nanmean(T[i0:i1], 0), np.nanmean(P[i0:i1], 0)
    return T - cT, (P + F.P_FLOOR) / (cP + F.P_FLOOR)


def products(pts):
    d = F.data(pts)                                            # splice: CRU < 1958, TerraClimate ≥ 1958
    c = cru_data(pts)
    yrs = d["years"]
    aT_c, rP_c = _anoms(c["t"], c["p"], CRU_FROM)              # CRU 1951–2023, own 1991–2020 normal
    early = yrs < CRU_FROM
    cru = dict(aT=np.concatenate([d["aT"][early], aT_c]), rP=np.concatenate([d["rP"][early], rP_c]),
               years=np.concatenate([yrs[early], np.arange(CRU_FROM, CRU_FROM + aT_c.shape[0])]))
    assert len(cru["years"]) == cru["aT"].shape[0], (len(cru["years"]), cru["aT"].shape)
    tc_m = yrs >= F.SPLICE
    tc = dict(aT=d["aT"][tc_m], rP=d["rP"][tc_m], years=yrs[tc_m])
    return {"splice": dict(aT=d["aT"], rP=d["rP"], years=yrs), "cru": cru, "terraclimate": tc}


def classify_windows(pts, prod):
    lon, lat = pts.lon.to_numpy(), pts.lat.to_numpy()
    T1 = pts[F.TCOLS].to_numpy("float32").T
    P1 = pts[F.PCOLS].to_numpy("float32").T
    la, el = lat.astype("float32"), pts.elev.to_numpy("float32")
    fd1 = F._frost_days("frost_days_latam_1991_2020.tif", lon, lat)
    fd0 = F._frost_days("frost_days_latam_1961_1990.tif", lon, lat)
    dT_ref = _delta_at("tas", lon, lat).mean(0)
    years = prod["years"]
    ends = np.arange(max(years[0] + F.WIN - 1, 1930), years[-1] + 1)
    Z = np.zeros((len(ends), len(pts)), "uint16")
    for k, e in enumerate(ends):
        sl = (years >= e - F.WIN + 1) & (years <= e)
        dT = np.nanmean(prod["aT"][sl], 0)
        rP = np.clip(np.nanmean(prod["rP"][sl], 0), F.R_MIN, F.R_MAX)
        dTa = dT.mean(0)
        with np.errstate(divide="ignore", invalid="ignore"):
            fd = np.where(np.abs(dT_ref) > 0.02, fd1 + (fd0 - fd1) * dTa / dT_ref, fd1)
        Z[k] = _classify(T1 + dT.astype("float32"), P1 * rP.astype("float32"), la, el,
                         np.maximum(fd, 0) >= C.FROST_THRESHOLD)
    return ends, Z


def _share(w, m):
    return 100 * w[m].sum() / w.sum()


def analyse(pts):
    w = design_weights.weights(pts)
    rng = np.random.default_rng(SEED)
    boot = rng.integers(0, len(pts), (N_BOOT, len(pts)))
    W = {}
    rows = []
    for name, prod in products(pts).items():
        ends, Z = classify_windows(pts, prod)
        W[name] = (ends, Z)
        ref = Z[int(np.flatnonzero(ends == 1990)[0])]
        a_ref = _axes(ref)
        for k, e in enumerate(ends):
            ch = Z[k] != ref
            ak = _axes(Z[k])
            bs = [(w[b] * ch[b]).sum() / w[b].sum() for b in boot]
            rows.append(dict(product=name, end_year=int(e), changed_pct=_share(w, ch),
                             ci_low=100 * np.percentile(bs, 2.5), ci_high=100 * np.percentile(bs, 97.5),
                             warmer_pct=_share(w, ak["termica"] > a_ref["termica"]),
                             colder_pct=_share(w, ak["termica"] < a_ref["termica"]),
                             drier_pct=_share(w, (ak["umidade"] < a_ref["umidade"]) & (ak["umidade"] >= 0)),
                             wetter_pct=_share(w, ak["umidade"] > a_ref["umidade"])))
        print(f"  {name}: windows {ends[0]}–{ends[-1]}", flush=True)
    series = pd.DataFrame(rows)
    R.write_csv(series, "p09g_series_latam.csv")
    # noise floor: same window, CRU vs TerraClimate
    ec, Zc = W["cru"]
    et, Zt = W["terraclimate"]
    common = np.intersect1d(ec, et)
    noise = []
    for e in common:
        zc, zt = Zc[ec == e][0], Zt[et == e][0]
        ac, at = _axes(zc), _axes(zt)
        noise.append(dict(end_year=int(e), differ_pct=_share(w, zc != zt),
                          thermal_differ_pct=_share(w, ac["termica"] != at["termica"]),
                          humidity_differ_pct=_share(w, ac["umidade"] != at["umidade"])))
    noise = pd.DataFrame(noise)
    R.write_csv(noise, "p09g_noise_latam.csv")
    # early variability: CRU, windows 30 years apart
    var = []
    for e in ec:
        if e + 30 > ec[-1]:
            break
        z0, z1 = Zc[ec == e][0], Zc[ec == e + 30][0]
        a0, a1 = _axes(z0), _axes(z1)
        var.append(dict(end_year_0=int(e), end_year_1=int(e + 30), changed_pct=_share(w, z0 != z1),
                        warmer_pct=_share(w, a1["termica"] > a0["termica"]),
                        colder_pct=_share(w, a1["termica"] < a0["termica"]),
                        drier_pct=_share(w, (a1["umidade"] < a0["umidade"]) & (a1["umidade"] >= 0)),
                        wetter_pct=_share(w, a1["umidade"] > a0["umidade"])))
    var = pd.DataFrame(var)
    R.write_csv(var, "p09g_variability_latam.csv")
    R.write_csv(pts[["pid", "lon", "lat"]].assign(w=w, **{f"z_{n}_last": W[n][1][-1] for n in W},
                                                    **{f"z_{n}_1990": W[n][1][W[n][0] == 1990][0] for n in W}),
                "p09g_series_points.csv")
    pd.set_option("display.width", 250)
    for n in W:
        s = series[(series["product"] == n) & series.end_year.isin([1930, 1945, 1957, 1960, 1990, 2020, 2023, 2024])]
        print(s.round(2).to_string(index=False))
    print("noise floor (CRU vs TerraClimate, same window):")
    print(noise[noise.end_year.isin([1987, 1990, 2000, 2010, 2020, 2023])].round(2).to_string(index=False))
    print(f"  mean {noise.differ_pct.mean():.2f}%, thermal {noise.thermal_differ_pct.mean():.2f}%, "
          f"humidity {noise.humidity_differ_pct.mean():.2f}%")
    print("CRU, windows 30 years apart:")
    print(var.iloc[::5].round(2).to_string(index=False))
    early = var[var.end_year_1 <= 1990]
    print(f"  pairs ending ≤ 1990: changed {early.changed_pct.min():.1f}–{early.changed_pct.max():.1f}% "
          f"(median {early.changed_pct.median():.1f}); warmer max {early.warmer_pct.max():.1f}%")
    last = var[var.end_year_1 >= 2020]
    print(last.round(2).to_string(index=False))


def main(step=None):
    pts = R.read_csv("v03_points_inputs.csv")
    pts = pts[pts.zona_map > 0].reset_index(drop=True)
    t0 = time.time()
    cru_data(pts)
    print(f"CRU ready, {time.time() - t0:.0f} s", flush=True)
    if step != "data":
        analyse(pts)


if __name__ == "__main__":
    main(*sys.argv[1:])
