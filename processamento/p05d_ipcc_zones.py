# -*- coding: utf-8 -*-
"""Change of the IPCC default climate zones (Tier 1 stratification of AFOLU inventories) between 1961–1990 and
1991–2020, and in the moving CRU TS windows, at the 10 000 V3 points.

Decision tree: IPCC 2019 Refinement, Vol. 4, Ch. 3, Annex 3A.5, Fig. 3A.5.2, with the 1st corrigenda (polar test
"each mean monthly temperature < 10 °C"; MAP:PET threshold 1 for temperate climates; frost criterion applied):
  MAT > 18 °C and ≤ 7 frost days/yr → tropical: elevation > 1000 m montane; else MAP > 2000 wet, > 1000 moist, else dry
  else MAT > 10 °C → warm temperate; else MAT > 0 °C → cool temperate; moist if MAP:PET > 1, else dry
  else each month < 10 °C → polar, else boreal; moist if MAP:PET > 1, else dry
The IPCC map was made with CRU TS 1985–2015 (Harris et al. 2014). Here: MAT and MAP from the CHELSA normal at the
point (1991–2020) or shifted by the anomaly (TerraClimate delta for 1961–1990, as the map; CRU TS for the windows);
frost days from the frost maps (windows: interpolated in ΔT as p09f). PET, two variants:
  pm        CHELSA Penman-Monteith PET 1991–2020 at the point, scaled in other periods by the Holdridge PET ratio
            (PET ∝ biotemperature), main
  holdridge Holdridge PET (58.93 × biotemperature)
A change is thermal if the temperature group changes (tropical incl. montane, warm temperate, cool temperate,
boreal, polar), else hydric. Shares use the design weights (as p09b).

Outputs (Release): p05d_ipcc_points.csv, p05d_ipcc_change.csv (per country and LATAM, with bootstrap 95% CI),
p05d_ipcc_transitions.csv, p05d_ipcc_windows.csv (CRU windows: share in another zone than the 1961–1990 window,
and pairs 30 years apart).
Usage: HOLDRIDGE_DOMAIN=LATAM python p05d_ipcc_zones.py
"""
import numpy as np
import pandas as pd
import rasterio

import classif as K
import config as C
import design_weights
import p09f_moving_normals as F
import p09g_single_product as G
import release as R
from p09b_attribution import _delta_at

ZONES = ["Tropical montane", "Tropical wet", "Tropical moist", "Tropical dry", "Warm temperate moist",
         "Warm temperate dry", "Cool temperate moist", "Cool temperate dry", "Boreal moist", "Boreal dry",
         "Polar moist", "Polar dry"]
GROUP = np.array([0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4])
N_BOOT = 500
SEED = 20261217


def ipcc(T, P, pet, fd, elev):
    """T, P (12, n) monthly °C and mm; pet annual mm; fd frost days/yr; elev m → zone index (n,)."""
    mat, map_ = T.mean(0), P.sum(0)
    moist = map_ / pet > 1
    z = np.where(moist, 10, 11)                                            # polar
    z = np.where((T >= 10).any(0), np.where(moist, 8, 9), z)               # boreal
    z = np.where(mat > 0, np.where(moist, 6, 7), z)
    z = np.where(mat > 10, np.where(moist, 4, 5), z)
    trop = np.where(elev > 1000, 0, np.where(map_ > 2000, 1, np.where(map_ > 1000, 2, 3)))
    return np.where((mat > 18) & (fd <= 7), trop, z)


def _pet_pm(lon, lat):
    out = np.zeros(len(lon))
    for m in range(1, 13):
        with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(f"chelsa_latam_pet_normal_1991_2020_m{m:02d}.tif")) as s:
            raw = np.array([v[0] for v in s.sample(zip(lon, lat))]).astype("float64")
            sc, nd = float(s.tags().get(R.SCALE_TAG, 0.1)), s.nodata
        out += np.where(raw == nd, np.nan, raw * sc)
    return out


def _pet_h(T, P, la, el):
    r, _ = K.holdridge(T, P, la, el)
    return r["ETP_anual"].astype("float64")


def _share(w, m):
    return 100 * w[m].sum() / w.sum()


def main():
    p = R.read_csv("v03_points_inputs.csv")
    p = p[p.zona_map > 0].reset_index(drop=True)
    lon, lat = p.lon.to_numpy(), p.lat.to_numpy()
    T1 = p[F.TCOLS].to_numpy("float32").T
    P1 = p[F.PCOLS].to_numpy("float32").T
    la, el = lat.astype("float32"), p.elev.to_numpy("float32")
    fd1 = F._frost_days("frost_days_latam_1991_2020.tif", lon, lat)
    fd0 = F._frost_days("frost_days_latam_1961_1990.tif", lon, lat)
    T0 = T1 + _delta_at("tas", lon, lat)
    P0 = P1 * _delta_at("pr", lon, lat)
    pm1 = _pet_pm(lon, lat)
    h1, h0 = _pet_h(T1, P1, la, el), _pet_h(T0, P0, la, el)
    pm1 = np.where(np.isfinite(pm1) & (pm1 > 0), pm1, h1)                    # no CHELSA PET: Holdridge
    with np.errstate(divide="ignore", invalid="ignore"):
        pm0 = pm1 * np.where(h1 > 0, h0 / h1, 1.0)
    w = design_weights.weights(p)
    units = pd.read_csv(C.ROOT / "dados" / "unidades_latam.csv")
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi("limites_latam.tif")) as s:
        pais = np.array([v[0] for v in s.sample(zip(lon, lat), indexes=1)])
    iso = units.drop_duplicates("id_pais").set_index("id_pais").GID_0.reindex(pais).to_numpy()

    Z = {}
    for v, (pa, pb) in {"pm": (pm0, pm1), "holdridge": (h0, h1)}.items():
        Z[v] = (ipcc(T0, P0, pa, fd0, el), ipcc(T1, P1, pb, fd1, el))
    R.write_csv(p[["pid", "lon", "lat"]].assign(GID_0=iso, w=w, **{f"z{y}_{v}": Z[v][k] for v in Z
                                                                     for k, y in ((0, 1961), (1, 1991))}),
                "p05d_ipcc_points.csv")
    rng = np.random.default_rng(SEED)
    rows = []
    groups = [("LATAM", np.ones(len(p), bool))] + [(c, iso == c) for c in pd.unique(iso[pd.notna(iso)])]
    for v, (z0, z1) in Z.items():
        ch = z0 != z1
        th = ch & (GROUP[z0] != GROUP[z1])
        warm = th & (GROUP[z1] < GROUP[z0])
        for g, m in groups:
            ix = np.flatnonzero(m)
            if len(ix) < 20:
                continue
            bs = [_share(w[b], ch[b]) for b in (rng.choice(ix, len(ix)) for _ in range(N_BOOT))]
            rows.append(dict(pet=v, GID_0=g, n_points=len(ix), changed_pct=_share(w[ix], ch[ix]),
                             ci_low=np.percentile(bs, 2.5), ci_high=np.percentile(bs, 97.5),
                             thermal_pct=_share(w[ix], th[ix]), warmer_pct=_share(w[ix], warm[ix]),
                             hydric_pct=_share(w[ix], (ch & ~th)[ix]),
                             drier_pct=_share(w[ix], (ch & ~th & (z1 > z0))[ix]),
                             wetter_pct=_share(w[ix], (ch & ~th & (z1 < z0) & (GROUP[z1] == GROUP[z0]))[ix])))
    chg = pd.DataFrame(rows)
    R.write_csv(chg, "p05d_ipcc_change.csv")
    z0, z1 = Z["pm"]
    tr = (pd.DataFrame({"from": np.array(ZONES)[z0], "to": np.array(ZONES)[z1], "w": w})[z0 != z1]
          .groupby(["from", "to"]).w.sum().sort_values(ascending=False))
    tr = (100 * tr / w.sum()).rename("pct_area").reset_index()
    R.write_csv(tr, "p05d_ipcc_transitions.csv")

    # CRU TS windows (PET pm, scaled by the Holdridge PET of the window)
    prod = G.products(p)["cru"]
    years = prod["years"]
    ends = np.arange(1930, years[-1] + 1)
    dT_ref = _delta_at("tas", lon, lat).mean(0)
    Zw = np.zeros((len(ends), len(p)), "int8")
    for k, e in enumerate(ends):
        sl = (years >= e - F.WIN + 1) & (years <= e)
        dT = np.nanmean(prod["aT"][sl], 0)
        rP = np.clip(np.nanmean(prod["rP"][sl], 0), F.R_MIN, F.R_MAX)
        Tw, Pw = T1 + dT.astype("float32"), P1 * rP.astype("float32")
        with np.errstate(divide="ignore", invalid="ignore"):
            fd = np.where(np.abs(dT_ref) > 0.02, fd1 + (fd0 - fd1) * dT.mean(0) / dT_ref, fd1)
            pw = pm1 * np.where(h1 > 0, _pet_h(Tw, Pw, la, el) / h1, 1.0)
        Zw[k] = ipcc(Tw, Pw, pw, np.maximum(fd, 0), el)
    ref = Zw[ends == 1990][0]
    win = [dict(kind="vs_1961_1990", end_year=int(e), changed_pct=_share(w, Zw[k] != ref),
                thermal_pct=_share(w, GROUP[Zw[k]] != GROUP[ref])) for k, e in enumerate(ends)]
    win += [dict(kind="pair_30y", end_year=int(e + 30), changed_pct=_share(w, Zw[k + 30] != Zw[k]),
                 thermal_pct=_share(w, GROUP[Zw[k + 30]] != GROUP[Zw[k]])) for k, e in enumerate(ends[:-30])]
    win = pd.DataFrame(win)
    R.write_csv(win, "p05d_ipcc_windows.csv")

    with pd.option_context("display.width", 220, "display.float_format", "{:.1f}".format):
        print(chg[chg.pet == "pm"].sort_values("changed_pct", ascending=False).to_string(index=False))
        print(chg[(chg.pet == "holdridge") & chg.GID_0.isin(["LATAM", "BRA", "ARG", "MEX", "COL", "PER"])]
              .to_string(index=False))
        print(tr.head(12).to_string(index=False))
        sh = pd.Series(w).groupby(np.array(ZONES)[z1]).sum()
        print((100 * sh / sh.sum()).sort_values(ascending=False).round(1).to_string())
        pr = win[win.kind == "pair_30y"]
        early = pr[pr.end_year <= 1990]
        print(f"CRU pairs 30 y apart ending ≤ 1990: changed {early.changed_pct.min():.1f}–{early.changed_pct.max():.1f}%,"
              f" thermal ≤ {early.thermal_pct.max():.1f}%")
        print(pr[pr.end_year >= 2018].to_string(index=False))


if __name__ == "__main__":
    main()
