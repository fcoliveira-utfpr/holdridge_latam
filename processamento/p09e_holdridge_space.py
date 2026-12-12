# -*- coding: utf-8 -*-
"""Plan §3.4 C: movement in the Holdridge space and time to the next zone limit, on the 10 000 V3 points.

1. Vectors 1961–1990 → 1991–2020 (delta method at the point, TerraClimate, as the map): Δlog2 BTt (thermal
   biotemperature) and Δlog2 P (annual); direction (degrees, 0 = wetter, 90 = warmer, counter-clockwise) and
   length; rose of directions by mountain system / country, area-weighted.
2. Time to the limit: the linear trend 1981–2024 at the point (p09, 0.1°: BTt °C/yr, log2 P /yr) projected
   forward from 1991–2020 (T shifted by the BTt trend in every month, P scaled by 2^(trend·k)), frost kept, k = 1…150
   years; the first k with another zone (and which axis changed first). Points without a significant trend in
   either variable (FDR) are also projected (the slope is the best estimate), but flagged.

Outputs (Release): p09e_vectors_points.csv, p09e_rose_latam.csv, p09e_time_to_limit_latam.csv.
Usage: python p09e_holdridge_space.py
"""
import numpy as np
import pandas as pd
import rasterio

import config as C
import release as R
from p09b_attribution import _delta_at
from v09_monte_carlo import _axes, _classify

TCOLS = [f"T{m:02d}" for m in range(1, 13)]
PCOLS = [f"P{m:02d}" for m in range(1, 13)]
HORIZON = 150
SECTORS = 16


def _btt(T):
    return np.clip(T, 0, 30).mean(0)


def _at(name, band, lon, lat):
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(name)) as s:
        return np.array([v[0] for v in s.sample(zip(lon, lat), indexes=band)], "float64")


def main():
    p = R.read_csv("v03_points_inputs.csv")
    p = p[p.zona_map > 0].reset_index(drop=True)
    lon, lat = p.lon.to_numpy(), p.lat.to_numpy()
    T1 = p[TCOLS].to_numpy("float32").T
    P1 = p[PCOLS].to_numpy("float32").T
    la, el, fr = lat.astype("float32"), p.elev.to_numpy("float32"), p.frost.to_numpy(bool)
    T0 = T1 + _delta_at("tas", lon, lat)
    P0 = P1 * _delta_at("pr", lon, lat)
    z1 = _classify(T1, P1, la, el, fr)
    dbt = np.log2(np.maximum(_btt(T1), 0.1)) - np.log2(np.maximum(_btt(T0), 0.1))
    dp = np.log2(P1.sum(0)) - np.log2(P0.sum(0))
    ang = (np.degrees(np.arctan2(dbt, dp)) + 360) % 360            # 0 = wetter, 90 = warmer, 180 = drier, 270 = colder
    length = np.hypot(dbt, dp)
    # trend at the point (p09, 0.1°)
    tr = "p09_trends_latam_1981_2024.tif"
    s_bt = _at(tr, 1, lon, lat) / 10          # btt °C per year
    sig_bt = _at(tr, 3, lon, lat) > 0.5
    s_p = _at(tr, 7, lon, lat) / 10           # log2 P per year
    sig_p = _at(tr, 9, lon, lat) > 0.5
    ok = np.isfinite(s_bt) & np.isfinite(s_p)
    first = np.full(len(p), np.nan)
    axis = np.full(len(p), "", object)
    a1 = _axes(z1)
    todo = ok.copy()
    for k in range(1, HORIZON + 1):
        if not todo.any():
            break
        i = np.flatnonzero(todo)
        Tk = T1[:, i] + (s_bt[i] * k).astype("float32")
        Pk = P1[:, i] * (2.0 ** (s_p[i] * k)).astype("float32")
        z = _classify(Tk, Pk, la[i], el[i], fr[i])
        hit = z != z1[i]
        if hit.any():
            j = i[hit]
            first[j] = k
            ak = _axes(z[hit])
            t_ch = ak["termica"] != a1["termica"][j]
            h_ch = ak["umidade"] != a1["umidade"][j]
            axis[j] = np.where(t_ch & h_ch, "both", np.where(t_ch, "thermal", np.where(h_ch, "humidity", "other")))
            todo[j] = False
    comp = pd.read_csv(C.ROOT / "dados" / "composicao_latam_1991_2020.csv")
    w = np.nan_to_num(comp.groupby("codigo").area_km2.sum().reindex(z1).to_numpy() /
                      pd.Series(z1).value_counts().reindex(z1).to_numpy())
    units = pd.read_csv(C.ROOT / "dados" / "unidades_latam.csv").drop_duplicates("id_pais").set_index("id_pais").GID_0
    iso = units.reindex(_at("limites_latam.tif", 1, lon, lat).astype(int)).to_numpy()
    belt = a1["faixa"]
    pts = p[["pid", "lon", "lat"]].assign(GID_0=iso, zona=z1, belt=belt, w=w, dlog2_btt=dbt, dlog2_p=dp,
                                          direction_deg=ang, length=length, trend_btt_yr=s_bt, trend_log2p_yr=s_p,
                                          sig_btt=sig_bt, sig_p=sig_p, years_to_limit=first, limit_axis=axis)
    R.write_csv(pts, "p09e_vectors_points.csv")
    # rose: area share per sector, all and lowlands / mountains
    sec = (ang // (360 / SECTORS)).astype(int)
    rose = []
    for g, m in [("ALL", np.ones(len(p), bool)), ("basal", belt == 0), ("montane belts", belt > 0)]:
        for k in range(SECTORS):
            mm = m & (sec == k)
            rose.append(dict(group=g, sector=k, from_deg=k * 360 / SECTORS, share_pct=100 * w[mm].sum() / w[m].sum(),
                             mean_length=float(np.average(length[mm], weights=w[mm])) if w[mm].sum() else np.nan))
    R.write_csv(pd.DataFrame(rose), "p09e_rose_latam.csv")
    rows = []
    for g, m in [("ALL", ok)] + [(c, ok & (iso == c)) for c in pd.unique(iso[pd.notna(iso)])]:
        if m.sum() < 30:
            continue
        ww, f = w[m], first[m]
        q = lambda x: np.nan if not np.isfinite(f).any() else float(  # noqa: E731
            pd.Series(np.where(np.isfinite(f), f, np.inf)).repeat(1).pipe(
                lambda s_: np.interp(x, np.cumsum(ww[np.argsort(s_.values)]) / ww.sum(), np.sort(s_.values))))
        r = dict(GID_0=g, points=int(m.sum()))
        for yrs in (10, 30, 50, 100):
            r[f"limit_within_{yrs}y_%"] = 100 * ww[f <= yrs].sum() / ww.sum()
        r["median_years"] = q(0.5)
        for ax in ("thermal", "humidity", "both", "other"):
            r[f"first_axis_{ax}_%"] = 100 * ww[np.isfinite(f) & (axis[m] == ax)].sum() / max(ww[np.isfinite(f)].sum(), 1e-9)
        rows.append(r)
    t = pd.DataFrame(rows).sort_values("points", ascending=False)
    R.write_csv(t, "p09e_time_to_limit_latam.csv")
    pd.set_option("display.width", 250)
    rs = pd.DataFrame(rose)
    print(rs[rs.group == "ALL"].round(2).to_string(index=False))
    print(t.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
