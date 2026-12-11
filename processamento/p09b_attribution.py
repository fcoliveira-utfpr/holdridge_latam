# -*- coding: utf-8 -*-
"""Plan §3.4 E (H2) attribution of the 1961–1990 → 1991–2020 zone change to temperature and precipitation, and
§3.4 A intensity analysis (Aldwaik & Pontius 2012) of the zone transitions.

E, on the 10 000 V3 points (v03_points_inputs.csv: CHELSA 1991–2020 inputs at the pixel): the 1961–1990 inputs
are rebuilt as in p02 (delta method: TerraClimate anomaly at 0.1°, interpolated bilinearly at the point; T and
tasmin additive, P × ratio), and three counterfactual states classified against 1991–2020:
  full: T and P of 1961–90 (frost of 1961–90);   thermal: only T (and frost) of 1961–90, P of 1991–2020;
  hydric: only P of 1961–90.
Changed area (points weighted by area of their 1991–2020 zone / points of the zone): full, thermal-only,
hydric-only and interaction = full − thermal − hydric; per country.

A, on p05_transitions_latam.csv (1 km): interval intensity is one interval; category level, gross gain and loss
intensity of each zone against the uniform intensity (active / dormant); transition level for the largest gains:
which zones are targeted (intensity above the uniform one).

Outputs (Release): p09b_attribution_points.csv, p09b_attribution_latam.csv, p09b_intensity_{category,transition}.csv.
Usage: python p09b_attribution.py [attribution|intensity]
"""
import sys

import numpy as np
import pandas as pd
import rasterio
from scipy.interpolate import RegularGridInterpolator

import config as C
import release as R
from gee_delta_reference import delta_name
from v09_monte_carlo import _axes, _classify

TCOLS = [f"T{m:02d}" for m in range(1, 13)]
PCOLS = [f"P{m:02d}" for m in range(1, 13)]


def _delta_at(var, lon, lat):
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(delta_name(var))) as s:
        d, tr = s.read(), s.transform
    ys = tr.f + tr.e * (np.arange(d.shape[1]) + 0.5)
    xs = tr.c + tr.a * (np.arange(d.shape[2]) + 0.5)
    out = np.empty((12, len(lon)), "float32")
    for m in range(12):
        f = RegularGridInterpolator((ys[::-1], xs), d[m][::-1], bounds_error=False, fill_value=None)
        out[m] = f(np.column_stack([lat, lon]))
    return out


def _frost_at(name, lon, lat):
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(name)) as s:
        raw = np.array([v[0] for v in s.sample(zip(lon, lat))])
        scale, nd = float(s.tags()[R.SCALE_TAG]), s.nodata
    return (raw != nd) & (raw * scale >= C.FROST_THRESHOLD)


def attribution():
    p = R.read_csv("v03_points_inputs.csv")
    p = p[p.zona_map > 0].reset_index(drop=True)
    lon, lat = p.lon.to_numpy(), p.lat.to_numpy()
    T1 = p[TCOLS].to_numpy("float32").T
    P1 = p[PCOLS].to_numpy("float32").T
    la, el = lat.astype("float32"), p.elev.to_numpy("float32")
    f1 = p.frost.to_numpy(bool)
    f0 = _frost_at("frost_days_latam_1961_1990.tif", lon, lat)
    T0 = T1 + _delta_at("tas", lon, lat)
    P0 = P1 * _delta_at("pr", lon, lat)
    z1 = _classify(T1, P1, la, el, f1)
    states = {"full": _classify(T0, P0, la, el, f0), "thermal": _classify(T0, P1, la, el, f0),
              "hydric": _classify(T1, P0, la, el, f1)}
    comp = pd.read_csv(C.ROOT / "dados" / "composicao_latam_1991_2020.csv")
    w = np.nan_to_num(comp.groupby("codigo").area_km2.sum().reindex(z1).to_numpy() /
                      pd.Series(z1).value_counts().reindex(z1).to_numpy())
    units = pd.read_csv(C.ROOT / "dados" / "unidades_latam.csv")
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi("limites_latam.tif")) as s:
        pais = np.array([v[0] for v in s.sample(zip(lon, lat), indexes=1)])
    iso = units.drop_duplicates("id_pais").set_index("id_pais").GID_0.reindex(pais).to_numpy()
    pts = p[["pid", "lon", "lat"]].assign(GID_0=iso, z1991=z1, w=w, **{f"z_{k}": v for k, v in states.items()})
    R.write_csv(pts, "p09b_attribution_points.csv")
    a1 = _axes(z1)
    rows = []
    for g, m in [("ALL", np.ones(len(p), bool))] + [(c, iso == c) for c in pd.unique(iso[pd.notna(iso)])]:
        ww = w[m]
        if m.sum() < 30:
            continue
        r = dict(GID_0=g, points=int(m.sum()))
        for k, z in states.items():
            ch = z[m] != z1[m]
            r[f"{k}_changed_%"] = 100 * ww[ch].sum() / ww.sum()
            a0 = _axes(z[m])
            r[f"{k}_thermal_axis_%"] = 100 * ww[a0["termica"] != a1["termica"][m]].sum() / ww.sum()
            r[f"{k}_humidity_axis_%"] = 100 * ww[a0["umidade"] != a1["umidade"][m]].sum() / ww.sum()
        r["interaction_%"] = r["full_changed_%"] - r["thermal_changed_%"] - r["hydric_changed_%"]
        # shares of the changed area (the thinned V6 points over-represent zone edges, so the absolute % is high;
        # the map value is p05: use these shares on it)
        chg = states["full"][m] != z1[m]
        wc = ww[chg].sum()
        th, hy = states["thermal"][m] != z1[m], states["hydric"][m] != z1[m]
        r["share_thermal_only_%"] = 100 * ww[chg & th & ~hy].sum() / wc
        r["share_hydric_only_%"] = 100 * ww[chg & hy & ~th].sum() / wc
        r["share_both_%"] = 100 * ww[chg & th & hy].sum() / wc
        r["share_neither_%"] = 100 * ww[chg & ~th & ~hy].sum() / wc       # only the combination changes it
        rows.append(r)
    d = pd.DataFrame(rows).sort_values("full_changed_%", ascending=False)
    R.write_csv(d, "p09b_attribution_latam.csv")
    print(d[["GID_0", "points", "full_changed_%", "share_thermal_only_%", "share_hydric_only_%", "share_both_%",
             "share_neither_%"]]
          .round(1).to_string(index=False))


def intensity():
    t = R.read_csv("p05_transitions_latam.csv")
    t = t.groupby(["z0", "z1", "from", "to"], as_index=False).area.sum()
    total = pd.concat([t.groupby("z0").area.sum().rename("a0"), t.groupby("z1").area.sum().rename("a1")], axis=1)
    # p05 lists only changed pixels; the persistence is not there: domain area from p05_change
    ch = R.read_csv("p05_change_latam.csv").set_index("GID_0")
    A = float(ch.loc["ALL", "area_km2"])
    changed = t.area.sum()
    S = 100 * changed / A                              # interval intensity (one interval, % of domain)
    comp0 = pd.read_csv(C.ROOT / "dados" / "composicao_latam_1961_1990.csv").groupby("codigo").area_km2.sum()
    comp1 = pd.read_csv(C.ROOT / "dados" / "composicao_latam_1991_2020.csv").groupby("codigo").area_km2.sum()
    names = pd.concat([t.set_index("z0")["from"], t.set_index("z1")["to"]])
    names = names[~names.index.duplicated()]
    cat = pd.DataFrame({"area_1961": comp0, "area_1991": comp1}).fillna(0)
    cat["gross_loss"] = t.groupby("z0").area.sum().reindex(cat.index).fillna(0)
    cat["gross_gain"] = t.groupby("z1").area.sum().reindex(cat.index).fillna(0)
    cat["loss_intensity_%"] = 100 * cat.gross_loss / cat.area_1961.replace(0, np.nan)
    cat["gain_intensity_%"] = 100 * cat.gross_gain / cat.area_1991.replace(0, np.nan)
    cat["uniform_%"] = S
    cat["loss_active"] = cat["loss_intensity_%"] > S
    cat["gain_active"] = cat["gain_intensity_%"] > S
    cat["net_km2"] = cat.area_1991 - cat.area_1961
    cat["swap_km2"] = 2 * np.minimum(cat.gross_gain, cat.gross_loss)
    cat.insert(0, "name", names.reindex(cat.index))
    cat = cat.sort_values("gross_gain", ascending=False)
    R.write_csv(cat.reset_index(names="codigo"), "p09b_intensity_category.csv")
    # transition level: for each gaining zone n, intensity of the transition from each other zone i, relative to the
    # area of i at the start not already in n; uniform W_n = gain of n / (domain − area of n at the start)
    rows = []
    for n in cat.head(12).index:
        g = t[t.z1 == n]
        Wn = 100 * g.area.sum() / (A - cat.area_1961.get(n, 0))
        for r in g.itertuples():
            a_i = cat.area_1961.get(r.z0, np.nan)
            rows.append(dict(gain_to=n, gain_to_name=r.to, from_code=r.z0, from_name=r._3, area=r.area,
                             intensity_pct=100 * r.area / a_i, uniform_pct=Wn, targeted=100 * r.area / a_i > Wn))
    tr = pd.DataFrame(rows).sort_values(["gain_to", "area"], ascending=[True, False])
    R.write_csv(tr, "p09b_intensity_transition.csv")
    print(f"interval intensity: {S:.2f}% of the domain changed zone")
    print(cat.head(12)[["name", "area_1961", "area_1991", "loss_intensity_%", "gain_intensity_%", "loss_active",
                        "gain_active", "swap_km2"]].round(1).to_string())
    print(f"active (gain): {int(cat.gain_active.sum())} of {len(cat)} zones; active (loss): {int(cat.loss_active.sum())}")


def main(step=None):
    if step in (None, "attribution"):
        attribution()
    if step in (None, "intensity"):
        intensity()


if __name__ == "__main__":
    main(*sys.argv[1:])
