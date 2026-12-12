# -*- coding: utf-8 -*-
"""Review round 1, item R4: product dependence in the signal-versus-noise test, with a fourth product and pairwise
consistency.

p09d rebuilt 1961–1990 with TerraClimate, ERA5-Land and CRU TS. TerraClimate takes its monthly anomalies mostly
from CRU TS, so those two are not independent; ERA5-Land precipitation is not constrained by gauges. Here:
  gpcc   GPCC Full Data Monthly v2022 (0.5°, gauge-based with a much larger station archive than CRU TS) for the
         precipitation ratio, with the CRU TS temperature anomaly (there is no GPCC temperature)
and, for every pair of the four products, on the 10 000 V3 points with design weights:
  changed_both_same_direction / changed_either   (pairwise agreement of the change)
  share of the TerraClimate changed area that the other product also changes in the same direction
plus the consistent share under the most independent combination (TerraClimate, ERA5-Land and GPCC).
GPCC delta: monthly means 1961–1990 and 1991–2020 from the decadal files (downloaded one at a time to
dados_brutos/_tmp/gpcc and deleted), ratio (P0 + 10)/(P1 + 10) in [0.25, 4], interpolated bilinearly (sea filled
with the nearest land value), as in p09d.
Outputs (Release): p09h_gpcc_points.csv (cache), p09h_pairwise_latam.csv, p09h_products_latam.csv.
Usage: HOLDRIDGE_DOMAIN=LATAM python p09h_products_pairwise.py
"""
import gzip
import itertools
import shutil
import urllib.request

import numpy as np
import pandas as pd
import rasterio
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import distance_transform_edt

import config as C
import design_weights
import release as R
from p09b_attribution import _frost_at
from p09d_robust import PCOLS, TCOLS, _ratio, deltas
from v09_monte_carlo import _axes, _classify

GPCC = "https://opendata.dwd.de/climate_environment/GPCC/full_data_monthly_v2022/05/full_data_monthly_v2022_{a}_{b}_05.nc.gz"
CACHE = "p09h_gpcc_points.csv"
REF, CUR = (1961, 1990), (1991, 2020)
TMP = C.RAW_DIR / "_tmp" / "gpcc"


def _decade(a):
    ck = TMP / f"gpcc_{a}.npz"
    if ck.exists():
        z = np.load(ck)
        return z["s"], z["n"]
    TMP.mkdir(parents=True, exist_ok=True)
    nc = TMP / f"gpcc_{a}.nc"
    gz = nc.with_suffix(".nc.gz")
    R.retry(urllib.request.urlretrieve, GPCC.format(a=a, b=a + 9), gz)
    with gzip.open(gz) as f, open(nc, "wb") as g:
        shutil.copyfileobj(f, g)
    gz.unlink()
    with rasterio.open(f'NETCDF:"{nc}":precip') as src:
        nd, flip, nb = src.nodata, src.transform.e > 0, src.count
        S = np.zeros((nb, 360, 720), "float32")
        for k in range(nb):
            d = src.read(k + 1).astype("float32")
            d[(d == nd) | (d < 0) | (np.abs(d) > 1e30)] = np.nan
            S[k] = d[::-1] if flip else d
    nc.unlink()
    n = np.isfinite(S)
    np.savez_compressed(ck, s=np.nan_to_num(S), n=n)
    print(f"  GPCC {a}–{a + 9}", flush=True)
    return np.nan_to_num(S), n


def _clim(years):
    acc, cnt = np.zeros((12, 360, 720)), np.zeros((12, 360, 720))
    for a in range(years[0], years[1] + 1, 10):
        S, n = _decade(a)
        for k in range(S.shape[0]):
            acc[k % 12] += S[k]
            cnt[k % 12] += n[k]
    with np.errstate(invalid="ignore"):
        return np.where(cnt > 0, acc / cnt, np.nan)


def gpcc(pts):
    if R.exists(CACHE):
        return R.read_csv(CACHE).set_index("pid")
    c0, c1 = _clim(REF), _clim(CUR)
    d = _ratio(c0, c1)
    ys = 89.75 - 0.5 * np.arange(360)
    xs = -179.75 + 0.5 * np.arange(720)
    q = np.column_stack([pts.lat.to_numpy(), pts.lon.to_numpy()])
    out = {}
    for m in range(12):
        a = d[m]
        idx = distance_transform_edt(~np.isfinite(a), return_distances=False, return_indices=True)
        a = a[tuple(idx)]
        f = RegularGridInterpolator((ys[::-1], xs), a[::-1], bounds_error=False, fill_value=None)
        out[f"rP{m + 1:02d}"] = f(q)
    g = pd.DataFrame(out, index=pts.pid)
    R.write_csv(g.reset_index(), CACHE)
    shutil.rmtree(TMP, ignore_errors=True)
    return g


def main():
    p = R.read_csv("v03_points_inputs.csv")
    p = p[p.zona_map > 0].reset_index(drop=True)
    d = deltas(p)
    g = gpcc(p)
    T1 = p[TCOLS].to_numpy("float32").T
    P1 = p[PCOLS].to_numpy("float32").T
    la, el = p.lat.to_numpy("float32"), p.elev.to_numpy("float32")
    f1 = p.frost.to_numpy(bool)
    f0 = _frost_at("frost_days_latam_1961_1990.tif", p.lon.to_numpy(), p.lat.to_numpy())
    z1 = _classify(T1, P1, la, el, f1)
    w = design_weights.weights(p)
    dd = {k: v.set_index("pid").reindex(p.pid) for k, v in d.groupby("product")}
    dd["gpcc"] = dd["cru"].copy()
    for m in range(1, 13):
        dd["gpcc"][f"rP{m:02d}"] = g[f"rP{m:02d}"].reindex(p.pid).to_numpy()
    zs, ok = {}, np.ones(len(p), bool)
    for k, t in dd.items():
        dT = t[[f"dT{m:02d}" for m in range(1, 13)]].to_numpy("float32").T
        rP = t[[f"rP{m:02d}" for m in range(1, 13)]].to_numpy("float32").T
        good = np.all(np.isfinite(dT), 0) & np.all(np.isfinite(rP), 0)
        ok &= good
        z = np.zeros(len(p), "uint16")
        z[good] = _classify(T1[:, good] + dT[:, good], P1[:, good] * rP[:, good], la[good], el[good], f0[good])
        zs[k] = z
        print(f"  {k}: mean ΔT {np.nanmean(dT):+.2f} °C, mean ln P ratio {np.nanmean(np.log(rP)):+.3f}", flush=True)
    a1 = _axes(z1)
    ch = {k: (z != z1) & ok for k, z in zs.items()}
    sgn = {k: (np.sign(_axes(z)["termica"] - a1["termica"]), np.sign(_axes(z)["umidade"] - a1["umidade"]))
           for k, z in zs.items()}

    def same(a, b):
        return ch[a] & ch[b] & (sgn[a][0] == sgn[b][0]) & (sgn[a][1] == sgn[b][1])

    W = w * ok
    rows = [dict(product=k, changed_pct=100 * W[ch[k]].sum() / W.sum()) for k in zs]
    prods = pd.DataFrame(rows)
    R.write_csv(prods, "p09h_products_latam.csv")
    base = W[ch["terraclimate"]].sum()
    pair = []
    for a, b in itertools.combinations(zs, 2):
        either = W[ch[a] | ch[b]].sum()
        pair.append(dict(pair=f"{a} × {b}", both_same_dir_over_either_pct=100 * W[same(a, b)].sum() / either,
                         of_terraclimate_change_pct=100 * W[same(a, b) & ch["terraclimate"]].sum() / base))
    trio = same("terraclimate", "era5land") & same("terraclimate", "gpcc")
    allf = trio & same("terraclimate", "cru")
    pair.append(dict(pair="terraclimate × era5land × gpcc", both_same_dir_over_either_pct=np.nan,
                     of_terraclimate_change_pct=100 * W[trio].sum() / base))
    pair.append(dict(pair="all four", both_same_dir_over_either_pct=np.nan,
                     of_terraclimate_change_pct=100 * W[allf].sum() / base))
    pair = pd.DataFrame(pair)
    R.write_csv(pair, "p09h_pairwise_latam.csv")
    with pd.option_context("display.width", 200, "display.float_format", "{:.1f}".format):
        print(prods.to_string(index=False))
        print(pair.to_string(index=False))


if __name__ == "__main__":
    main()
