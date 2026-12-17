# -*- coding: utf-8 -*-
"""Q3: does agreement with a national map peak at the climate of the map's own data?

V2 (v05_literature) found that the 1961–1990 map agrees better with the national maps than the 1991–2020 map, but a
map cooled uniformly by 0.5 °C did too, so the age of the national data could not be told from the warm bias of
monthly biotemperature. That bias is the same in every window. Here the national area shares are compared with the
classes of every moving 30-year window (end years 1930–2023, CRU TS alone; 1987–2024, TerraClimate alone), at the
10 000 V3 points, and the window of best agreement is located with a bootstrap. Three modes per window:
  both    T and P of the window (as p09g)
  T       T of the window, P of 1991–2020 (frost interpolated as in p09f)
  P       P of the window, T and frost of 1991–2020: free of any thermal bias
Two frost rules: the frost map (main) and the critical temperature line of the library (frost=None; as Derguy et al.
2019 for Argentina). Data periods of the maps (from the sources): BRA Tres et al. 2020 = Alvares et al. 2013,
stations 1950–1990; ARG Derguy et al. 2019 = precipitation isolines 1921–1961 and temperature fitted to 1986–2000;
COL Espinal & Montenegro 1963 (data period not stated; before 1963).

Country shares: points post-stratified inside each country by the 1991–2020 zone of the map,
w = A(country, zone) / n(country, zone), A from dados/composicao_latam_1991_2020.csv; zones of a country without a
point are left out (coverage reported). Harmonisation and the metric Σ min(pᵢ, qᵢ) as in v05_literature.

Outputs (Release): v05c_window_agreement.csv (country, axis, product, mode, rule, end_year, agreement, CI),
v05c_window_peak.csv (bootstrap distribution of the best window).
Usage: HOLDRIDGE_DOMAIN=LATAM python v05c_window_agreement.py
"""
import time

import geopandas as gpd
import numpy as np
import pandas as pd

import config as C
import p09f_moving_normals as F
import p09g_single_product as G
import release as R
from p09b_attribution import _delta_at
from v05_literature import BELTS, LIT, PROVINCES, REGIONS, _tclass
import classif as K
from agrometeorologiapy.en.climate_classification import _HOLDRIDGE_HEXAGONS

COUNTRIES = ("BRA", "ARG", "COL")
N_BOOT = 300
SEED = 20261217
MODES = ("both", "T", "P")
RULES = ("frost", "critline")


def _prov_name(r):
    return PROVINCES[min(PROVINCES, key=lambda k: abs(np.log2(k) - np.log2(r)))]


def _ratio(code):
    h = _HOLDRIDGE_HEXAGONS.get(int(code) // 100)
    return np.nan if h is None else h[3]


def _tcode(code):
    reg, belt = int(code) // 10 % 10, int(code) % 10
    return reg if belt == 0 else belt


def axes_for(iso, lit):
    """Published shares and a code → label function, per axis, for one country (as v05_literature)."""
    L = lit[lit.iso3 == iso]
    out = {}
    z = L[L.nivel == "zona"]
    if len(z):
        tmap = _tclass(z.termica.dropna().unique())
        tl = lambda c: tmap.get(_tcode(c), "other")  # noqa: E731
        out["thermal"] = (z.groupby(z.termica.astype(str)).pct.sum(), tl)
        Lh = z.dropna(subset=["razao_etp_min"])
        out["humidity"] = (Lh.groupby(Lh.razao_etp_min.map(_prov_name)).pct.sum(),
                           lambda c: None if np.isnan(_ratio(c)) else _prov_name(_ratio(c)))
        out["zone"] = (Lh.groupby([f"T{a} {_prov_name(b)}" for a, b in zip(Lh.termica.astype(str), Lh.razao_etp_min)])
                       .pct.sum(),
                       lambda c: None if np.isnan(_ratio(c)) else f"T{tl(c)} {_prov_name(_ratio(c))}")
    if iso == "ARG":
        for axis, names, f in (("region", REGIONS, lambda c: REGIONS[int(c) // 10 % 10]),
                               ("belt", BELTS, lambda c: BELTS[int(c) % 10])):
            a = L[L.nivel == {"region": "regiao", "belt": "faixa"}[axis]]
            out[axis] = (a.groupby(a.codigo.astype(int).map(names)).pct.sum(), f)
        h = L[L.nivel == "umidade"]
        out["humidity"] = (h.groupby(h.razao_etp_min.map(PROVINCES)).pct.sum(),
                           lambda c: None if np.isnan(_ratio(c)) else PROVINCES[_ratio(c)])
    return {k: (100 * s / s.sum(), f) for k, (s, f) in out.items()}


def classify(pts, prod, mode, rule):
    """Zones (n_windows, n_points) of every 30-year window for one product, mode and frost rule."""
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
        dT = np.nanmean(prod["aT"][sl], 0) if mode in ("both", "T") else np.zeros_like(T1)
        rP = np.clip(np.nanmean(prod["rP"][sl], 0), F.R_MIN, F.R_MAX) if mode in ("both", "P") else np.ones_like(P1)
        if rule == "critline":
            frost = None
        else:
            dTa = dT.mean(0)
            with np.errstate(divide="ignore", invalid="ignore"):
                fd = np.where(np.abs(dT_ref) > 0.02, fd1 + (fd0 - fd1) * dTa / dT_ref, fd1)
            frost = np.maximum(fd, 0) >= C.FROST_THRESHOLD
        r, _ = K.holdridge(T1 + dT.astype("float32"), P1 * rP.astype("float32"), la, el, frost=frost)
        Z[k] = r["zona"]
    return ends, Z


def countries(pts):
    adm = gpd.read_file(C.ROOT / "dados" / "adm1_latam.geojson")
    g = gpd.GeoDataFrame(pts[["pid"]], geometry=gpd.points_from_xy(pts.lon, pts.lat), crs=4326).to_crs(adm.crs)
    j = gpd.sjoin(g, adm[["GID_0", "geometry"]], how="left", predicate="within")
    return j[~j.index.duplicated()].GID_0.reindex(pts.index).to_numpy()


def agreement_curves(Z, lab, pub, idx_sets):
    """Z: zones (n_win, n) of the country's points; lab: code → label; pub: published shares (%).
    Returns agreement (n_sets, n_win) for each set of (indices, weights)."""
    codes = np.unique(Z)
    labels = list(pub.index)
    lmap = {}
    for c in codes:
        l = None if c == 0 else lab(c)                       # 0: no data in the product at the point
        if l is None:
            lmap[c] = -1                                     # outside the axis (nival on humidity)
            continue
        if l not in labels:
            labels.append(l)
        lmap[c] = labels.index(l)
    lut = np.full(int(codes.max()) + 1, -1)
    for c, i in lmap.items():
        lut[c] = i
    Lb = lut[Z]
    q = np.zeros(len(labels))
    q[:len(pub)] = pub.to_numpy()
    out = np.zeros((len(idx_sets), Z.shape[0]))
    for s, (ix, w) in enumerate(idx_sets):
        Ls = Lb[:, ix]
        for k in range(Z.shape[0]):
            m = Ls[k] >= 0
            p = np.bincount(Ls[k][m], weights=w[m], minlength=len(labels))
            out[s, k] = np.minimum(100 * p / p.sum(), q).sum()
    return out


def main():
    t0 = time.time()
    pts = R.read_csv("v03_points_inputs.csv")
    pts = pts[pts.zona_map > 0].reset_index(drop=True)
    iso = countries(pts)
    comp = pd.read_csv(C.ROOT / "dados" / "composicao_latam_1991_2020.csv").groupby(["GID_0", "codigo"]).area_km2.sum()
    lit = pd.read_csv(LIT)
    prods = G.products(pts)
    prods = {"cru": prods["cru"], "terraclimate": prods["terraclimate"]}
    print(f"data ready, {time.time() - t0:.0f} s", flush=True)
    rng = np.random.default_rng(SEED)

    # bootstrap index sets per country (resampled points, weights re-post-stratified in each resample)
    sets = {}
    for c in COUNTRIES:
        ix = np.flatnonzero(iso == c)
        z = pts.zona_map.to_numpy()[ix].astype(int)
        A = comp.loc[c]
        cover = 100 * A.reindex(np.unique(z)).sum() / A.sum()
        print(f"{c}: {len(ix)} points, {len(np.unique(z))} zones, area covered by sampled zones {cover:.1f}%")
        S = []
        for b in range(N_BOOT + 1):
            jj = ix if b == 0 else rng.choice(ix, len(ix))
            zb = pts.zona_map.to_numpy()[jj].astype(int)
            n = pd.Series(zb).map(pd.Series(zb).value_counts()).to_numpy()
            S.append((jj, A.reindex(zb).fillna(0).to_numpy() / n))
        sets[c] = S

    rows, peaks = [], []
    for pname, prod in prods.items():
        for mode in MODES:
            for rule in RULES:
                ends, Z = classify(pts, prod, mode, rule)
                for c in COUNTRIES:
                    for axis, (pub, lab) in axes_for(c, lit).items():
                        a = agreement_curves(Z, lab, pub, sets[c])
                        lo, hi = np.percentile(a[1:], [2.5, 97.5], axis=0)
                        rows += [dict(iso3=c, axis=axis, product=pname, mode=mode, rule=rule, end_year=int(e),
                                      agreement=a[0, k], ci_low=lo[k], ci_high=hi[k]) for k, e in enumerate(ends)]
                        best = ends[a[1:].argmax(1)]
                        peaks.append(dict(iso3=c, axis=axis, product=pname, mode=mode, rule=rule,
                                          best_end=int(ends[a[0].argmax()]), best_agreement=a[0].max(),
                                          best_p05=int(np.percentile(best, 5)), best_p50=int(np.median(best)),
                                          best_p95=int(np.percentile(best, 95)),
                                          agreement_2020=float(a[0, ends == 2020][0]) if (ends == 2020).any() else np.nan,
                                          gain_best_vs_2020=float(a[0].max() - (a[0, ends == 2020][0] if (ends == 2020).any() else np.nan)),
                                          p_gain_pos=float(((a[1:].max(1) - (a[1:, ends == 2020][:, 0] if (ends == 2020).any() else np.nan)) > 0.5).mean())))
                print(f"  {pname} {mode} {rule}: {len(ends)} windows, {time.time() - t0:.0f} s", flush=True)
    rows, peaks = pd.DataFrame(rows), pd.DataFrame(peaks)
    R.write_csv(rows, "v05c_window_agreement.csv")
    R.write_csv(peaks, "v05c_window_peak.csv")
    with pd.option_context("display.width", 250, "display.float_format", "{:.1f}".format):
        print(peaks[peaks["product"] == "cru"].to_string(index=False))


if __name__ == "__main__":
    main()
