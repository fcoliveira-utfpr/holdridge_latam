# -*- coding: utf-8 -*-
"""Q3 review (round 2): can the window agreement of v05c tell the age of a national map from a bias of the map?

Quantity agreement Σ min(pᵢ, qᵢ) is not additive in a bias: if the present map is warmer than a national map, any
warmer climate lowers agreement and any cooler one raises it. So the fall of agreement after 1990 (v05c) may only
say that the national map is cooler than today, for any reason. Test: classify the 1991–2020 points with a uniform
temperature offset (−1.5 to +0.5 °C, frost days interpolated as in p09f) and compare the agreement with that of
each CRU TS window at the window's mean temperature anomaly over the country's points. If the window curve lies on
the offset curve, the windows add nothing beyond "the national map is cooler than the present map"; only a window
curve that departs from the offset curve (e.g. peaks within the data period) could carry an age signal.

Outputs (Release): v05d_offset_agreement.csv (iso3, axis, rule, offset, agreement, CI),
v05d_window_anomaly.csv (iso3, product, end_year, dT: design-weighted mean annual anomaly vs 1991–2020).
Usage: HOLDRIDGE_DOMAIN=LATAM python v05d_offset_agreement.py
"""
import time

import numpy as np
import pandas as pd

import config as C
import p09f_moving_normals as F
import p09g_single_product as G
import release as R
import classif as K
from p09b_attribution import _delta_at
from v05_literature import LIT
from v05c_window_agreement import COUNTRIES, N_BOOT, SEED, RULES, agreement_curves, axes_for, countries

OFFSETS = np.round(np.arange(-1.5, 0.51, 0.1), 2)


def classify_offsets(pts, rule):
    """Zones (n_offsets, n_points) of the 1991–2020 points with a uniform temperature offset."""
    lon, lat = pts.lon.to_numpy(), pts.lat.to_numpy()
    T1 = pts[F.TCOLS].to_numpy("float32").T
    P1 = pts[F.PCOLS].to_numpy("float32").T
    la, el = lat.astype("float32"), pts.elev.to_numpy("float32")
    fd1 = F._frost_days("frost_days_latam_1991_2020.tif", lon, lat)
    fd0 = F._frost_days("frost_days_latam_1961_1990.tif", lon, lat)
    dT_ref = _delta_at("tas", lon, lat).mean(0)
    Z = np.zeros((len(OFFSETS), len(pts)), "uint16")
    for k, d in enumerate(OFFSETS):
        if rule == "critline":
            frost = None
        else:
            with np.errstate(divide="ignore", invalid="ignore"):
                fd = np.where(np.abs(dT_ref) > 0.02, fd1 + (fd0 - fd1) * d / dT_ref, fd1)
            frost = np.maximum(fd, 0) >= C.FROST_THRESHOLD
        r, _ = K.holdridge(T1 + np.float32(d), P1, la, el, frost=frost)
        Z[k] = r["zona"]
    return Z


def main():
    t0 = time.time()
    pts = R.read_csv("v03_points_inputs.csv")
    pts = pts[pts.zona_map > 0].reset_index(drop=True)
    iso = countries(pts)
    comp = pd.read_csv(C.ROOT / "dados" / "composicao_latam_1991_2020.csv").groupby(["GID_0", "codigo"]).area_km2.sum()
    lit = pd.read_csv(LIT)
    rng = np.random.default_rng(SEED)

    sets = {}
    for c in COUNTRIES:   # same post-stratified bootstrap sets as v05c (same seed and order)
        ix = np.flatnonzero(iso == c)
        A = comp.loc[c]
        S = []
        for b in range(N_BOOT + 1):
            jj = ix if b == 0 else rng.choice(ix, len(ix))
            zb = pts.zona_map.to_numpy()[jj].astype(int)
            n = pd.Series(zb).map(pd.Series(zb).value_counts()).to_numpy()
            S.append((jj, A.reindex(zb).fillna(0).to_numpy() / n))
        sets[c] = S

    rows = []
    for rule in RULES:
        Z = classify_offsets(pts, rule)
        for c in COUNTRIES:
            for axis, (pub, lab) in axes_for(c, lit).items():
                a = agreement_curves(Z, lab, pub, sets[c])
                lo, hi = np.percentile(a[1:], [2.5, 97.5], axis=0)
                rows += [dict(iso3=c, axis=axis, rule=rule, offset=float(d), agreement=a[0, k],
                              ci_low=lo[k], ci_high=hi[k]) for k, d in enumerate(OFFSETS)]
        print(f"offsets {rule}: {time.time() - t0:.0f} s", flush=True)
    R.write_csv(pd.DataFrame(rows), "v05d_offset_agreement.csv")

    prods = G.products(pts)
    an = []
    for pname in ("cru", "terraclimate"):
        prod = prods[pname]
        years = prod["years"]
        ends = np.arange(max(years[0] + F.WIN - 1, 1930), years[-1] + 1)
        for e in ends:
            sl = (years >= e - F.WIN + 1) & (years <= e)
            dT = np.nanmean(np.nanmean(prod["aT"][sl], 0), 0)     # annual mean anomaly per point
            for c in COUNTRIES:
                jj, w = sets[c][0]
                m = np.isfinite(dT[jj])
                an.append(dict(iso3=c, product=pname, end_year=int(e),
                               dT=float(np.sum(dT[jj][m] * w[m]) / np.sum(w[m]))))
    R.write_csv(pd.DataFrame(an), "v05d_window_anomaly.csv")

    # summary: agreement at the offset equal to each window's anomaly vs the window's own agreement
    off = pd.DataFrame(rows)
    win = R.read_csv("v05c_window_agreement.csv")
    win = win[(win["product"] == "cru") & (win["mode"] == "T")]
    an = pd.DataFrame(an)
    an = an[an["product"] == "cru"]
    out = []
    for (c, axis, rule), g in win.groupby(["iso3", "axis", "rule"]):
        o = off[(off.iso3 == c) & (off.axis == axis) & (off.rule == rule)].sort_values("offset")
        if o.empty:
            continue
        x = an[an.iso3 == c].set_index("end_year").dT.reindex(g.end_year).to_numpy()
        pred = np.interp(x, o.offset, o.agreement)
        res = g.agreement.to_numpy() - pred
        out.append(dict(iso3=c, axis=axis, rule=rule, rmse=float(np.sqrt(np.nanmean(res ** 2))),
                        max_abs_res=float(np.nanmax(np.abs(res))),
                        best_offset=float(o.offset.iloc[o.agreement.argmax()]), best_agreement=float(o.agreement.max()),
                        agreement_0=float(o.loc[o.offset == 0, "agreement"].iloc[0])))
    with pd.option_context("display.width", 200, "display.float_format", "{:.2f}".format):
        print(pd.DataFrame(out).to_string(index=False))
        print(an.pivot_table(index="end_year", columns="iso3", values="dT").loc[[1930, 1960, 1990, 2000, 2010, 2020]])


if __name__ == "__main__":
    main()
