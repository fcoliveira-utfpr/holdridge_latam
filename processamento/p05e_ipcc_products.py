# -*- coding: utf-8 -*-
"""Review round 2, item R2: is the change of IPCC climate zone robust to the climate product?

The IPCC zones of p05d changed in 7.1% of the area between 1961–1990 and 1991–2020, three quarters of it by moisture
class. Here the 1961–1990 IPCC zone is rebuilt at the 10 000 V3 points with the anomalies of each product, as for the
Holdridge zones in p09h (TerraClimate, CRU TS, ERA5-Land, GPCC precipitation with the CRU TS temperature), and the
change is reported per product and as the share of the TerraClimate change that the products without shared gauges
(TerraClimate, ERA5-Land and GPCC) reproduce with the same 1961–1990 zone. Thermal (temperature group) and hydric
parts are given separately. PET: CHELSA Penman-Monteith, scaled by the Holdridge PET ratio (p05d, main variant).

Outputs (Release): p05e_ipcc_products.csv (per product and country: changed, thermal, hydric),
p05e_ipcc_consistency.csv (LATAM and countries: share of the TerraClimate change reproduced).
Usage: HOLDRIDGE_DOMAIN=LATAM python p05e_ipcc_products.py
"""
import numpy as np
import pandas as pd
import rasterio

import design_weights
import p09f_moving_normals as F
import release as R
from p05d_ipcc_zones import GROUP, _pet_h, _pet_pm, ipcc
from p09d_robust import PCOLS, TCOLS, deltas
from p09h_products_pairwise import gpcc
import config as C


def main():
    p = R.read_csv("v03_points_inputs.csv")
    p = p[p.zona_map > 0].reset_index(drop=True)
    lon, lat = p.lon.to_numpy(), p.lat.to_numpy()
    T1 = p[TCOLS].to_numpy("float32").T
    P1 = p[PCOLS].to_numpy("float32").T
    la, el = lat.astype("float32"), p.elev.to_numpy("float32")
    fd1 = F._frost_days("frost_days_latam_1991_2020.tif", lon, lat)
    fd0 = F._frost_days("frost_days_latam_1961_1990.tif", lon, lat)
    h1 = _pet_h(T1, P1, la, el)
    pm1 = _pet_pm(lon, lat)
    pm1 = np.where(np.isfinite(pm1) & (pm1 > 0), pm1, h1)
    z1 = ipcc(T1, P1, pm1, fd1, el)
    w = design_weights.weights(p)

    units = pd.read_csv(C.ROOT / "dados" / "unidades_latam.csv")
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi("limites_latam.tif")) as s:
        pais = np.array([v[0] for v in s.sample(zip(lon, lat), indexes=1)])
    iso = units.drop_duplicates("id_pais").set_index("id_pais").GID_0.reindex(pais).to_numpy()

    d = deltas(p)
    dd = {k: v.set_index("pid").reindex(p.pid) for k, v in d.groupby("product")}
    g = gpcc(p)
    dd["gpcc"] = dd["cru"].copy()
    for m in range(1, 13):
        dd["gpcc"][f"rP{m:02d}"] = g[f"rP{m:02d}"].reindex(p.pid).to_numpy()

    z0, ok = {}, np.ones(len(p), bool)
    for k, t in dd.items():
        dT = t[[f"dT{m:02d}" for m in range(1, 13)]].to_numpy("float32").T
        rP = t[[f"rP{m:02d}" for m in range(1, 13)]].to_numpy("float32").T
        good = np.all(np.isfinite(dT), 0) & np.all(np.isfinite(rP), 0)
        ok &= good
        T0, P0 = T1 + np.nan_to_num(dT), P1 * np.nan_to_num(rP, nan=1.0)
        with np.errstate(divide="ignore", invalid="ignore"):
            pm0 = pm1 * np.where(h1 > 0, _pet_h(T0, P0, la, el) / h1, 1.0)
        z0[k] = ipcc(T0, P0, pm0, fd0, el)
        print(f"  {k}: mean ΔT {np.nanmean(dT):+.2f} °C", flush=True)

    W = w * ok
    groups = [("LATAM", np.ones(len(p), bool))] + [(c, iso == c) for c in ("BRA", "MEX", "ARG", "COL", "PER",
                                                                           "BOL", "VEN", "CHL", "ECU")]
    rows, cons = [], []
    for gname, m in groups:
        Wm = W * m
        if Wm.sum() == 0:
            continue
        for k, z in z0.items():
            ch = z != z1
            th = ch & (GROUP[z] != GROUP[z1])
            rows.append(dict(GID_0=gname, product=k, n_points=int((m & ok).sum()),
                             changed_pct=100 * Wm[ch].sum() / Wm.sum(), thermal_pct=100 * Wm[th].sum() / Wm.sum(),
                             hydric_pct=100 * Wm[ch & ~th].sum() / Wm.sum()))
        tc = z0["terraclimate"] != z1
        trio = tc & (z0["era5land"] == z0["terraclimate"]) & (z0["gpcc"] == z0["terraclimate"])
        allf = trio & (z0["cru"] == z0["terraclimate"])
        thm = GROUP[z0["terraclimate"]] != GROUP[z1]
        base = Wm[tc].sum()
        cons.append(dict(GID_0=gname, tc_changed_pct=100 * base / Wm.sum(),
                         trio_of_tc_pct=100 * Wm[trio].sum() / base if base else np.nan,
                         all4_of_tc_pct=100 * Wm[allf].sum() / base if base else np.nan,
                         trio_area_pct=100 * Wm[trio].sum() / Wm.sum(),
                         trio_thermal_of_tc_thermal_pct=(100 * Wm[trio & thm].sum() / Wm[tc & thm].sum()
                                                         if Wm[tc & thm].sum() else np.nan),
                         trio_hydric_of_tc_hydric_pct=(100 * Wm[trio & ~thm].sum() / Wm[tc & ~thm].sum()
                                                       if Wm[tc & ~thm].sum() else np.nan)))
    rows, cons = pd.DataFrame(rows), pd.DataFrame(cons)
    R.write_csv(rows, "p05e_ipcc_products.csv")
    R.write_csv(cons, "p05e_ipcc_consistency.csv")
    with pd.option_context("display.width", 220, "display.float_format", "{:.1f}".format):
        print(rows[rows.GID_0 == "LATAM"].to_string(index=False))
        print(cons.to_string(index=False))


if __name__ == "__main__":
    main()
