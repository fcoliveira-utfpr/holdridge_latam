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


FIGURES = {"maps_periods": maps_periods, "change": change_1961_1991, "transitions": transitions,
           "sensitivity_maps": sensitivity_maps, "sensitivity_bars": sensitivity_bars, "v05": v05_agreement}

if __name__ == "__main__":
    for name in sys.argv[1:] or FIGURES:
        print(name, flush=True)
        FIGURES[name]()
