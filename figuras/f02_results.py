# -*- coding: utf-8 -*-
"""Result figures for following the runs: life-zone maps, 1961–1990 → 1991–2020 change, V8 sensitivity and
V5 agreement with the national maps. Exploratory (not the paper figures yet).

Maps are read from the Release at 1/4 resolution (~4 km, mode overviews of the zone maps) and cached in
dados_brutos/_cache_figures/. Each figure is drawn only if its inputs exist; re-running overwrites the PNGs,
so it can be run again as new variants arrive.

Zone colours: a 2-D palette, hue = humidity province (superarid brown → superhumid blue), lightness = thermal
class at the site (T7 tropical/basal light … T1 nival dark), so that the 100+ zones read as two gradients.

Output: figuras/results/*.png
Usage: .venv/bin/python figuras/f02_results.py [name ...]   (no name = every figure)
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("HOLDRIDGE_DOMAIN", "LATAM")
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "processamento"))

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import ListedColormap, to_rgb  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

import f01_exploratory as F  # noqa: E402  (style, readers, borders)
import release as R  # noqa: E402
from agrometeorologiapy.en.climate_classification import _HOLDRIDGE_HEXAGONS  # noqa: E402

OUT = Path(__file__).resolve().parent / "results"
OUT.mkdir(parents=True, exist_ok=True)
CACHE = F.CACHE
RED = 4                                    # 1/4 overview, ~4 km
MAIN = "holdridge_latam_1991_2020.tif"
REF = "holdridge_latam_1961_1990.tif"
VARIANTS = {"_t+0.5": "T +0.5 °C", "_t-0.5": "T −0.5 °C", "_p+10": "P +10 %", "_p-10": "P −10 %",
            "_hex-centroid": "hexagon: nearest centroid", "_region-thermal": "region by thermal BT",
            "_pet-pm": "PET Penman–Monteith", "_bthourly": "hourly biotemperature",
            "_critline": "frost: critical line", "_frost0.1": "frost threshold 0.1 d/yr",
            "_frost1": "frost threshold 1 d/yr", "_tminfield": "frost: Tmin field"}
PROV = ["superarid", "perarid", "arid", "semiarid", "subhumid", "humid", "perhumid", "superhumid"]
PROV_RATIO = {16: 0, 8: 1, 4: 2, 2: 3, 1: 4, 0.5: 5, 0.25: 6, 0.125: 7}
PROV_HUE = ["#7a4a1c", "#b5762a", "#d9a74a", "#e3d27a", "#9cc76a", "#3f9a4c", "#1f7a8c", "#1b4f9c"]
TNAME = {7: "T7 tropical", 6: "T6 subtropical / premontane", 5: "T5 warm temp. / lower montane",
         4: "T4 cool temp. / montane", 3: "T3 boreal / subalpine", 2: "T2 subpolar / alpine", 1: "T1 polar / nival"}
CHANGE = [("unchanged", "#e9e9e9"), ("warmer", "#d6452b"), ("colder", "#2b6fd6"),
          ("drier", "#c08a2d"), ("wetter", "#2a9d8f"), ("other (same T and province: region↔belt)", "#6f6f6f")]
plt.rcParams.update(F.plt.rcParams)


def _save(fig, name):
    fig.savefig(OUT / f"{name}.png")
    plt.close(fig)
    print(f"  → figuras/results/{name}.png", flush=True)


def zones(name):
    """Zone code (band 1) at 1/RED, cached. Returns (array uint16 with 0 = no data, extent) or None."""
    cache = CACHE / f"{name.removesuffix('.tif')}_f{RED}.npz"
    if cache.exists():
        z = np.load(cache)
        return z["z"], tuple(z["ext"])
    if not R.exists(name):
        print(f"  (missing {name})")
        return None
    CACHE.mkdir(parents=True, exist_ok=True)
    d, ext = F.read_reduced(name, 1, RED)
    z = d.filled(0).astype("uint16")
    np.savez_compressed(cache, z=z, ext=np.array(ext))
    return z, ext


def axes_of(code):
    """Zone code → thermal class T (1..7, 0 none) and humidity province index (0..7, -1 nival/none)."""
    code = np.asarray(code).astype(int)
    id38, reg, belt = code // 100, code // 10 % 10, code % 10
    T = np.where(code > 0, np.where(belt == 0, reg, belt), 0)
    lut = np.full(max(_HOLDRIDGE_HEXAGONS) + 1, -1, int)
    for i, h in _HOLDRIDGE_HEXAGONS.items():
        lut[i] = PROV_RATIO.get(h[3], -1)
    H = np.where(code > 0, lut[np.clip(id38, 0, len(lut) - 1)], -1)
    return T, H


def zone_rgb(code):
    """2-D palette: humidity hue mixed toward white (warm T) or black (cold T)."""
    T, H = axes_of(code)
    rgb = np.ones(code.shape + (3,), "float32")
    base = np.array([to_rgb(c) for c in PROV_HUE], "float32")
    ok = code > 0
    hue = np.where((H >= 0)[..., None], base[np.clip(H, 0, 7)], np.array(to_rgb("#bfc7d1"), "float32"))
    w = ((T - 4) / 3.0).astype("float32")[..., None]          # +1 = T7 (lighter), −1 = T1 (darker)
    light = np.where(w > 0, hue + (1 - hue) * 0.45 * w, hue * (1 + 0.6 * w))
    rgb[ok] = light[ok]
    return rgb


def _frame(ax, ext):
    F.borders("latam", ax)
    ax.set_xlim(ext[0], ext[1])
    ax.set_ylim(ext[2], ext[3])
    ax.set_aspect("equal")
    ax.tick_params(labelsize=7)


def _zone_legend(fig):
    """Legend as a small matrix: rows = T, columns = humidity province."""
    ax = fig.add_axes([0.9, 0.3, 0.09, 0.4])
    Ts = np.arange(7, 0, -1)
    codes = np.zeros((7, 8), int)
    # synthetic code with the wanted T (basal, region = T) and a hexagon of that province
    by_prov = {}
    for i, h in _HOLDRIDGE_HEXAGONS.items():
        by_prov.setdefault(PROV_RATIO.get(h[3], -1), i)
    for r, t in enumerate(Ts):
        for c in range(8):
            codes[r, c] = by_prov[c] * 100 + t * 10
    ax.imshow(zone_rgb(codes), aspect="auto")
    ax.set_xticks(range(8), PROV, rotation=70, fontsize=6.5)
    ax.set_yticks(range(7), [TNAME[t] for t in Ts], fontsize=6.5)
    ax.yaxis.tick_right()
    ax.set_title("thermal × humidity", fontsize=7.5, color=F.TXT2)


# ======================================================================================================
def maps_periods():
    """Life zones 1961–1990 and 1991–2020 side by side, with the 2-D palette."""
    a, b = zones(REF), zones(MAIN)
    if a is None or b is None:
        return
    fig, axs = plt.subplots(1, 2, figsize=(15, 8.6))
    for ax, (z, ext), t in zip(axs, (a, b), ("1961–1990 (delta method, TerraClimate)", "1991–2020 (CHELSA)")):
        ax.imshow(zone_rgb(z), extent=ext, interpolation="nearest")
        _frame(ax, ext)
        ax.set_title(f"Holdridge life zones · {t}")
    fig.subplots_adjust(left=0.03, right=0.86, wspace=0.05)
    _zone_legend(fig)
    _save(fig, "r01_zones_1961_1990_vs_1991_2020")


def _change_class(z0, z1):
    """Category of change between two zone maps (index into CHANGE)."""
    T0, H0 = axes_of(z0)
    T1, H1 = axes_of(z1)
    out = np.full(z0.shape, 255, "uint8")
    land = (z0 > 0) & (z1 > 0)
    out[land] = 5
    out[land & (z0 == z1)] = 0
    ch = land & (z0 != z1)
    out[ch & (T1 > T0)] = 1
    out[ch & (T1 < T0)] = 2
    same_t = ch & (T1 == T0)
    out[same_t & (H1 >= 0) & (H0 >= 0) & (H1 < H0)] = 3        # lower province index = drier
    out[same_t & (H1 >= 0) & (H0 >= 0) & (H1 > H0)] = 4
    return np.ma.masked_equal(out, 255)


def _change_map(ax, z0, z1, ext, title):
    c = _change_class(z0, z1)
    cm = ListedColormap([col for _, col in CHANGE])
    ax.imshow(c, extent=ext, cmap=cm, vmin=-0.5, vmax=len(CHANGE) - 0.5, interpolation="nearest")
    _frame(ax, ext)
    pct = 100 * (c.compressed() > 0).mean()
    ax.set_title(f"{title}\n{pct:.1f}% of the area changed zone", fontsize=9)
    return c


def change_1961_1991():
    """Map of the change in zone (by kind) and its share per country (p05)."""
    a, b = zones(REF), zones(MAIN)
    if a is None or b is None or not R.exists("p05_change_latam.csv"):
        return
    fig = plt.figure(figsize=(16, 8.4))
    ax = fig.add_axes([0.02, 0.05, 0.5, 0.88])
    _change_map(ax, a[0], b[0], b[1], "Life zone change 1961–1990 → 1991–2020 (thermal class first, then humidity)")
    ax.legend(handles=[Patch(color=c, label=n) for n, c in CHANGE], loc="lower left", fontsize=8, frameon=False)

    d = R.read_csv("p05_change_latam.csv")
    units = pd.read_csv(F.DATA / "unidades_latam.csv")[["GID_0", "COUNTRY"]].drop_duplicates()
    d = d.merge(units, on="GID_0", how="left")
    d["COUNTRY"] = d.COUNTRY.fillna("Latin America")
    d = d.sort_values("changed_%")
    bx = fig.add_axes([0.62, 0.07, 0.35, 0.85])
    # p05 columns overlap (a pixel can be warmer and drier): two bars per country, thermal axis and humidity axis
    y = np.arange(len(d))
    h = 0.36
    bx.barh(y + h / 2, d["warmer_%"], h, color=CHANGE[1][1], label="warmer")
    bx.barh(y + h / 2, d["colder_%"], h, left=d["warmer_%"], color=CHANGE[2][1], label="colder")
    bx.barh(y - h / 2, d["drier_%"], h, color=CHANGE[3][1], label="drier")
    bx.barh(y - h / 2, d["wetter_%"], h, left=d["drier_%"], color=CHANGE[4][1], label="wetter")
    bx.scatter(d["changed_%"], y, marker="|", s=160, color=F.TXT, zorder=3, label="any zone change")
    for yy, v in zip(y, d["changed_%"]):
        bx.text(v + 0.4, yy, f"{v:.1f}", va="center", fontsize=7, color=F.TXT2)
    bx.set_yticks(y, d.COUNTRY)
    bx.legend(loc="lower right", frameon=False, fontsize=7.5)
    bx.set_xlabel("% of land area that changed zone")
    bx.spines[["top", "right"]].set_visible(False)
    bx.tick_params(axis="y", labelsize=8)
    bx.set_title("Change by country and kind (p05)", fontsize=9)
    _save(fig, "r02_change_1961_1990_to_1991_2020")


def transitions():
    """Largest zone transitions 1961–1990 → 1991–2020 (all countries summed)."""
    if not R.exists("p05_transitions_latam.csv"):
        return
    t = R.read_csv("p05_transitions_latam.csv")
    g = t.groupby(["from", "to"]).area.sum().sort_values(ascending=False).head(25)[::-1]
    first = t.groupby(["from", "to"])[["z0", "z1"]].first().loc[g.index]
    cols = [CHANGE[k][1] for k in _change_class(first.z0.to_numpy(), first.z1.to_numpy()).filled(5)]
    fig, ax = plt.subplots(figsize=(10, 8))
    ax.barh([f"{a}  →  {b}" for a, b in g.index], g.values / 1e3, color=cols, height=0.7)
    ax.set_xlabel("area (thousand km²)")
    ax.tick_params(axis="y", labelsize=7.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(handles=[Patch(color=c, label=n) for n, c in CHANGE[1:]],
              loc="lower right", frameon=False, fontsize=8)
    ax.set_title("25 largest life-zone transitions 1961–1990 → 1991–2020")
    _save(fig, "r03_transitions")


def sensitivity_maps():
    """Where each V8 variant differs from the main map."""
    b = zones(MAIN)
    av = [(v, zones(f"holdridge_latam_1991_2020{v}.tif")) for v in VARIANTS]
    av = [(v, z) for v, z in av if z is not None]
    if b is None or not av:
        return
    n = len(av)
    cols = 4
    rows = int(np.ceil(n / cols))
    fig, axs = plt.subplots(rows, cols, figsize=(4.4 * cols, 4.6 * rows), squeeze=False)
    for ax, (v, (z, ext)) in zip(axs.flat, av):
        _change_map(ax, b[0], z, ext, VARIANTS[v])
        ax.set_xticks([])
        ax.set_yticks([])
    for ax in axs.flat[n:]:
        ax.axis("off")
    fig.legend(handles=[Patch(color=c, label=f"{n_} vs main") for n_, c in CHANGE], loc="lower center",
               ncol=6, frameon=False, fontsize=9)
    fig.suptitle("V8 sensitivity: zone of each variant against the main 1991–2020 map", color=F.TXT, fontsize=11)
    fig.subplots_adjust(wspace=0.04, hspace=0.18, bottom=0.05, top=0.93)
    _save(fig, "r04_sensitivity_maps")


def sensitivity_bars():
    """% of area that changed zone per variant, LatAm and by country (v02d tables)."""
    rows = []
    for v, lab in VARIANTS.items():
        n = f"v02d_frost_change_latam{v}.csv"
        if R.exists(n):
            d = R.read_csv(n)
            rows.append(d.assign(variant=lab)[["GID_0", "variant", "zone_changed_%"]])
    if not rows:
        return
    d = pd.concat(rows)
    tab = d.pivot_table(index="variant", columns="GID_0", values="zone_changed_%")
    order = tab["ALL"].sort_values().index
    tab = tab.loc[order]
    big = [c for c in ["ALL", "BRA", "ARG", "MEX", "PER", "COL", "BOL", "VEN", "CHL", "PRY", "ECU", "URY"]
           if c in tab.columns]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(16, 6), gridspec_kw=dict(width_ratios=[1, 1.6]))
    a1.barh(tab.index, tab["ALL"], color="#257de0", height=0.65)
    for y, v in enumerate(tab["ALL"]):
        a1.text(v + 0.2, y, f"{v:.1f}%", va="center", fontsize=8, color=F.TXT2)
    a1.set_xlabel("% of Latin America that changes zone")
    a1.spines[["top", "right"]].set_visible(False)
    a1.set_title("V8: zone changed vs main map")
    im = a2.imshow(tab[big].values, cmap=F.ORANGE, vmin=0, vmax=max(20, np.nanpercentile(tab[big].values, 95)),
                   aspect="auto")
    for (i, j), x in np.ndenumerate(tab[big].values):
        if np.isfinite(x):
            a2.text(j, i, f"{x:.0f}", ha="center", va="center", fontsize=7.5, color="white" if x > 12 else F.TXT)
    a2.set_xticks(range(len(big)), big)
    a2.set_yticks(range(len(tab)), tab.index, fontsize=8)
    plt.colorbar(im, ax=a2, shrink=0.8).set_label("% of country area")
    a2.set_title("by country")
    fig.tight_layout()
    _save(fig, "r05_sensitivity_area_changed")


def v05_agreement():
    """Agreement with the published national maps (%), main map vs 1961–90 vs each variant."""
    sets = {"main 1991–2020": "", "1961–1990": "_1961_1990", **{lab: v for v, lab in VARIANTS.items()}}
    rows = []
    for lab, v in sets.items():
        n = f"v05_literature_agreement{v}.csv"
        if R.exists(n):
            d = R.read_csv(n).dropna(subset=["agreement_pct"])
            rows.append(d.assign(set=lab, key=d.iso3 + " · " + d.axis))
    if not rows:
        return
    d = pd.concat(rows)
    tab = d.pivot_table(index="set", columns="key", values="agreement_pct")
    tab = tab.loc[[s for s in sets if s in tab.index]]
    diff = tab - tab.loc["main 1991–2020"]
    fig, ax = plt.subplots(figsize=(15, 6.5))
    im = ax.imshow(diff.values, cmap=F.DIVERG, vmin=-10, vmax=10, aspect="auto")
    for (i, j), x in np.ndenumerate(tab.values):
        if np.isfinite(x):
            ax.text(j, i, f"{x:.0f}", ha="center", va="center", fontsize=7,
                    color="white" if abs(diff.values[i, j]) > 7 else F.TXT)
    ax.set_xticks(range(tab.shape[1]), tab.columns, rotation=45, ha="right", fontsize=7.5)
    ax.set_yticks(range(tab.shape[0]), tab.index, fontsize=8)
    cb = plt.colorbar(im, ax=ax, shrink=0.8, extend="both")
    cb.set_label("points vs main map (blue = closer to the national map)")
    ax.set_title("V5: agreement with national maps (%, numbers); colour = change vs the main map")
    _save(fig, "r06_v05_agreement_variants")


def v09_uncertainty():
    """V9 Monte Carlo: per-cell probability of keeping the zone and entropy (map, 1/4), class areas with 95% CI."""
    name = "v09_map_prob_latam.tif"
    if not R.exists(name) or not R.exists("v09_areas.csv"):
        return
    prob, ext = F.read_reduced(name, 1, 1)
    ent, _ = F.read_reduced(name, 2, 1)
    fig = plt.figure(figsize=(17, 8))
    a1 = fig.add_axes([0.0, 0.05, 0.33, 0.88])
    a2 = fig.add_axes([0.33, 0.05, 0.33, 0.88])
    F._map(a1, prob, ext, F.BLUE, label="probability of keeping the zone")
    a1.set_title("V9: P(same zone) under input errors (100 realisations)")
    F._map(a2, ent, ext, F.ORANGE, label="entropy of the zone (bits)")
    a2.set_title("V9: entropy of the simulated zone")
    for a in (a1, a2):
        a.set_xticks([])
        a.set_yticks([])
    a = R.read_csv("v09_areas.csv")
    names = {"termica": {7: "T7", 6: "T6", 5: "T5", 4: "T4", 3: "T3", 2: "T2", 1: "T1"},
             "umidade": dict(enumerate(PROV))}
    b3 = fig.add_axes([0.72, 0.55, 0.26, 0.36])
    b4 = fig.add_axes([0.72, 0.08, 0.26, 0.36])
    for ax, k, t in ((b3, "termica", "thermal class"), (b4, "umidade", "humidity province")):
        d = a[(a.axis == k) & a.cls.isin(names[k]) & a.area_ref_km2.notna()].copy()
        d["lab"] = d.cls.map(names[k])
        y = np.arange(len(d))
        ax.barh(y, d.area_ref_km2 / 1e6, color="#cfcfcf", height=0.6, label="map")
        ax.errorbar(d["mean"] / 1e6, y, xerr=[(d["mean"] - d.q025) / 1e6, (d.q975 - d["mean"]) / 1e6], fmt="o",
                    color="#257de0", ms=4, capsize=3, label="Monte Carlo mean, 95% CI")
        ax.set_yticks(y, d.lab, fontsize=8)
        ax.set_xlabel("area (million km²)")
        ax.set_title(f"Area by {t}", fontsize=9)
        ax.spines[["top", "right"]].set_visible(False)
    b3.legend(frameon=False, fontsize=7.5, loc="lower right")
    _save(fig, "r07_v09_monte_carlo")


def v10_stability():
    """V10: % of the years 1991–2020 in the normal zone (points) and the share of area in another zone per year."""
    if not R.exists("v10_stability_points.csv") or not R.exists("v10_stability_year.csv"):
        return
    st = R.read_csv("v10_stability_points.csv")
    yr = R.read_csv("v10_stability_year.csv")
    fig = plt.figure(figsize=(17, 8))
    a1 = fig.add_axes([0.0, 0.05, 0.42, 0.88])
    sc = a1.scatter(st.lon, st.lat, c=st.pct_zona, s=3, cmap=F.BLUE, vmin=0, vmax=100)
    F.borders("latam", a1)
    a1.set_aspect("equal")
    a1.set_xticks([])
    a1.set_yticks([])
    plt.colorbar(sc, ax=a1, shrink=0.8).set_label("% of years in the normal zone")
    a1.set_title("V10: stability of the zone, years 1991–2020 (10 000 points)")
    a2 = fig.add_axes([0.5, 0.55, 0.47, 0.36])
    a2.bar(yr.year, yr.other_zone_pct, color="#6f6f6f", width=0.7)
    a2.set_ylabel("% of area in another zone")
    a2.set_title("Area outside its normal zone, per year", fontsize=9)
    a2.spines[["top", "right"]].set_visible(False)
    a3 = fig.add_axes([0.5, 0.08, 0.47, 0.36])
    a3.bar(yr.year - 0.2, yr.wetter_pct, 0.4, color=CHANGE[4][1], label="wetter province")
    a3.bar(yr.year + 0.2, -yr.drier_pct, 0.4, color=CHANGE[3][1], label="drier province")
    a3.plot(yr.year, yr.warmer_pct, "o-", color=CHANGE[1][1], ms=3, label="warmer thermal class")
    a3.plot(yr.year, -yr.colder_pct, "o-", color=CHANGE[2][1], ms=3, label="colder thermal class")
    a3.axhline(0, color="#b5b5b5", lw=0.8)
    a3.set_ylabel("% of area (drier/colder below 0)")
    a3.legend(frameon=False, fontsize=7.5, ncol=2)
    a3.spines[["top", "right"]].set_visible(False)
    _save(fig, "r08_v10_stability")


def trends():
    """§3.4 B: Sen slope per decade 1981–2024 (TerraClimate 0.1°), hatched where not FDR-significant."""
    name = "p09_trends_latam_1981_2024.tif"
    if not R.exists(name):
        return
    spec = [(0, "thermal biotemperature", "°C per decade", 0.6), (2, "log₂ annual P", "log₂ units per decade", 0.15),
            (3, "log₂ PET ratio", "log₂ units per decade", 0.15)]
    fig, axs = plt.subplots(1, 3, figsize=(18, 7.2), layout="constrained")
    for ax, (j, title, unit, lim) in zip(axs, spec):
        sl, ext = F.read_reduced(name, 3 * j + 1, 1)
        sig, _ = F.read_reduced(name, 3 * j + 3, 1)
        cmap = F.DIVERG.reversed() if j == 0 else (F.DIVERG if j == 2 else F.DIVERG.reversed())
        F._map(ax, sl, ext, cmap, F.TwoSlopeNorm(0, -lim, lim), label=unit)
        ns = np.ma.masked_where(sig.filled(1) > 0.5, np.ones(sig.shape))
        ax.contourf(np.linspace(ext[0], ext[1], sig.shape[1]), np.linspace(ext[3], ext[2], sig.shape[0]), ns,
                    levels=[0.5, 1.5], colors="none", hatches=["////"])
        pct = 100 * np.nanmean(sig.filled(np.nan))
        ax.set_title(f"{title}: Sen slope 1981–2024\n{pct:.0f}% of cells FDR-significant (q 0.10; hatched = not)")
        ax.set_xticks([])
        ax.set_yticks([])
    _save(fig, "r09_trends_1981_2024")


def ascent_velocity():
    """§3.4 D: climate velocity map and the median elevation of each montane belt along the Andes, both periods."""
    if not R.exists("p09c_velocity_latam.tif") or not R.exists("p09c_ascent_latam.csv"):
        return
    v, ext = F.read_reduced("p09c_velocity_latam.tif", 1, 1)
    d = R.read_csv("p09c_ascent_latam.csv")
    fig = plt.figure(figsize=(18, 8.5))
    a1 = fig.add_axes([0.0, 0.05, 0.3, 0.88])
    F._map(a1, np.ma.masked_invalid(np.abs(v.filled(np.nan))), ext, F.ORANGE, F.LogNorm(0.1, 100),
           label="|velocity| (km per decade, log)")
    a1.set_xticks([])
    a1.set_yticks([])
    a1.set_title("Climate velocity of thermal biotemperature\n(trend 1981–2024 / spatial gradient)")
    cols = {6: "#9dc8f7", 5: "#6aabf1", 4: "#2370cd", 3: "#0e3d7e", 2: "#5a3e8e", 1: "#191919"}
    for k, (sy, xl) in enumerate([("Andes", (-56, 12)), ("Mexico & Central America", (7, 33))]):
        ax = fig.add_axes([0.36 + 0.33 * k, 0.4, 0.29, 0.53])
        bx = fig.add_axes([0.36 + 0.33 * k, 0.07, 0.29, 0.25], sharex=ax)
        g = d[d.system == sy]
        for b, gb in g.groupby("belt"):
            gb = gb.set_index("lat_band").reindex(range(int(gb.lat_band.min()), int(gb.lat_band.max()) + 1))
            gb = gb.assign(belt_name=gb.belt_name.ffill()).reset_index(names="lat_band")
            ax.plot(gb.lat_band + 0.5, gb.median_elev_1961, "--", color=cols[b], lw=1)
            ax.plot(gb.lat_band + 0.5, gb.median_elev_1991, "-", color=cols[b], lw=1.6, label=gb.belt_name.iloc[0])
            bx.errorbar(gb.lat_band + 0.5 + (b - 3.5) * 0.08, gb.shift_m_per_decade,
                        yerr=[(gb.shift_m - gb.ci_low) / 3, (gb.ci_high - gb.shift_m) / 3], fmt="o", ms=2.5,
                        color=cols[b], elinewidth=0.6)
        ax.set_xlim(*xl)
        ax.set_ylabel("median elevation (m)")
        ax.set_title(f"{sy}: belts, 1961–90 (dashed) and 1991–2020", fontsize=9)
        ax.legend(frameon=False, fontsize=7, ncol=3)
        ax.spines[["top", "right"]].set_visible(False)
        bx.axhline(0, color="#b5b5b5", lw=0.8)
        bx.set_ylim(-120, 160)
        bx.set_ylabel("shift (m per decade)")
        bx.set_xlabel("latitude (°)")
        bx.spines[["top", "right"]].set_visible(False)
    _save(fig, "r10_velocity_belt_ascent")


def holdridge_space():
    """§3.4 C: rose of the 1961–90 → 1991–2020 movement in (log2 P, log2 BTt) and years to the next zone limit."""
    if not R.exists("p09e_vectors_points.csv"):
        return
    v = R.read_csv("p09e_vectors_points.csv")
    fig = plt.figure(figsize=(18, 6.5))
    a1 = fig.add_axes([0.02, 0.1, 0.25, 0.8], projection="polar")
    sec = (v.direction_deg // 22.5).astype(int)
    for grp, m, col in (("basal", v.belt == 0, "#f47230"), ("montane belts", v.belt > 0, "#257de0")):
        sh = [100 * v.w[m & (sec == k)].sum() / v.w[m].sum() for k in range(16)]
        a1.bar(np.radians(np.arange(16) * 22.5 + 11.25), sh, width=np.radians(22.5), alpha=0.55, color=col, label=grp,
               edgecolor="white")
    a1.set_theta_zero_location("E")
    a1.set_xticks(np.radians([0, 90, 180, 270]), ["wetter", "warmer", "drier", "colder"])
    a1.set_title("Direction of the change 1961–90 → 1991–2020\nin (log₂ P, log₂ BTt), % of area", fontsize=9)
    a1.legend(frameon=False, fontsize=7.5, loc="lower left", bbox_to_anchor=(-0.15, -0.12))
    a2 = fig.add_axes([0.35, 0.12, 0.28, 0.76])
    sm = v.sample(min(2500, len(v)), random_state=1)
    a2.axhline(0, color="#b5b5b5", lw=0.8)
    a2.axvline(0, color="#b5b5b5", lw=0.8)
    a2.scatter(sm.dlog2_p, sm.dlog2_btt, s=3, c=np.where(sm.belt > 0, "#257de0", "#f47230"), alpha=0.5)
    a2.set_xlabel("Δ log₂ annual P (1 = doubling)")
    a2.set_ylabel("Δ log₂ thermal biotemperature")
    a2.set_xlim(-0.6, 0.6)
    a2.set_ylim(-0.02, 0.12)
    a2.set_title("Vectors at 2 500 points (orange basal, blue montane)", fontsize=9)
    a2.spines[["top", "right"]].set_visible(False)
    a3 = fig.add_axes([0.7, 0.12, 0.28, 0.76])
    yrs = np.arange(0, 151)
    for g, col in (("ALL", "#191919"), ("ARG", "#f47230"), ("BRA", "#2a9d8f"), ("MEX", "#d6452b"), ("PER", "#5a3e8e"),
                   ("COL", "#257de0"), ("CHL", "#b5762a")):
        m = v if g == "ALL" else v[v.GID_0 == g]
        f = m.years_to_limit.to_numpy()
        a3.plot(yrs, [100 * m.w[f <= y].sum() / m.w.sum() for y in yrs], color=col, lw=2 if g == "ALL" else 1.2,
                label=g)
    a3.set_xlabel("years after 1991–2020 (linear trend 1981–2024 continued)")
    a3.set_ylabel("% of area that has reached another zone")
    a3.set_title("Time to the next zone limit (points; edges over-represented)", fontsize=9)
    a3.legend(frameon=False, fontsize=7.5)
    a3.spines[["top", "right"]].set_visible(False)
    _save(fig, "r11_holdridge_space_time_to_limit")


def moving_normals():
    """§3.4 F: share of area in another zone than 1961–90 per 30-year window, and the time of emergence."""
    if not R.exists("p09f_windows_latam.csv"):
        return
    w = R.read_csv("p09f_windows_latam.csv")
    pt = R.read_csv("p09f_windows_points.csv")
    fig = plt.figure(figsize=(18, 7.5))
    a1 = fig.add_axes([0.05, 0.12, 0.5, 0.78])
    a1.fill_between(w.end_year, w.ci_low, w.ci_high, color="#cfcfcf", label="95% bootstrap band")
    a1.plot(w.end_year, w.changed_vs_1961_1990_pct, color="#191919", lw=2, label="any zone change vs 1961–90")
    a1.plot(w.end_year, w.warmer_pct, color=CHANGE[1][1], lw=1.4, label="warmer thermal class")
    a1.plot(w.end_year, w.drier_pct, color=CHANGE[3][1], lw=1.4, label="drier province")
    a1.plot(w.end_year, w.wetter_pct, color=CHANGE[4][1], lw=1.4, label="wetter province")
    a1.axvline(1990, color="#b5b5b5", lw=0.8, ls="--")
    a1.axvline(1957.5, color="#b5b5b5", lw=0.8, ls=":")
    a1.text(1957.5, a1.get_ylim()[1] * 0.97, " CRU | TerraClimate", fontsize=7.5, color=F.TXT2, va="top")
    ax2 = a1.twinx()
    ax2.plot(w.end_year, w.mean_dT_vs_1991_2020, color="#257de0", lw=1, ls="--")
    ax2.set_ylabel("mean ΔT of the window vs 1991–2020 (°C, dashed)", color="#257de0")
    a1.set_xlabel("last year of the 30-year window")
    a1.set_ylabel("% of area")
    a1.set_title("Moving 30-year normals: area in another zone than the 1961–1990 normal (10 000 points)")
    a1.legend(frameon=False, fontsize=8, loc="upper center")
    a1.spines[["top"]].set_visible(False)
    a3 = fig.add_axes([0.62, 0.08, 0.36, 0.84])
    e = pt[pt.emergence.notna()]
    a3.scatter(pt.lon, pt.lat, s=2, color="#e3e3e3")
    sc = a3.scatter(e.lon, e.lat, s=5, c=e.emergence, cmap=F.ORANGE.reversed(), vmin=1991, vmax=2024)
    F.borders("latam", a3)
    a3.set_aspect("equal")
    a3.set_xticks([])
    a3.set_yticks([])
    plt.colorbar(sc, ax=a3, shrink=0.7).set_label("year of emergence (window end)")
    a3.set_title(f"Time of emergence: zone outside its 1960–1990 envelope for good\n"
                 f"({100 * e.w.sum() / pt.w.sum():.0f}% of the area by 2024; grey = not emerged)", fontsize=9)
    _save(fig, "r12_moving_normals_emergence")


FIGURES = {"maps_periods": maps_periods, "change": change_1961_1991, "transitions": transitions,
           "sensitivity_maps": sensitivity_maps, "sensitivity_bars": sensitivity_bars, "v05": v05_agreement,
           "v09": v09_uncertainty, "v10": v10_stability,
           "trends": trends, "ascent": ascent_velocity,
           "space": holdridge_space, "moving": moving_normals}

if __name__ == "__main__":
    for name in sys.argv[1:] or FIGURES:
        print(name, flush=True)
        FIGURES[name]()
