# -*- coding: utf-8 -*-
"""Manuscript figures revised after review round 1 (artigo/review_round1/carta_ao_autor.md).

  fig8_attribution_consistency  (item 14, R9) a: attribution of the 1961–1990 → 1991–2020 change per country
                                (design-weighted shares, n points shown, countries < 100 points hatched);
                                b: share of the TerraClimate change reproduced by each other product and pair
                                (p09h); c: changed share per product.
  fig7_moving_normals           (items 5–6, R2/R3) single-product moving normals with bootstrap CI, the
                                CRU–TerraClimate noise floor and the CRU 30-year window variability (p09g).
  fig3_validation               (item 18, S2) a: quantity agreement with the national maps against null
                                references (v05b); b: cross-validated R² of vegetation by partition (v06b);
                                c: Monte Carlo probability of keeping the zone (v09).

  fig1_zones                    (item 16) zones 1991–2020, savanna and grassland biomes hatched
  fig4_change                   (items 15, 17, 21) exclusive change with the region ↔ belt exchange, consistent points
  fig5_belts                    (item 8) rise of each belt limit per block, expected rise per product, velocity
  fig6_trends                   (item 30) Sen slopes in TerraClimate and ERA5-Land
  figS_mc_limits                (item 22) low-probability lines of the Monte Carlo follow class limits

Output: figuras/manuscript/*.png
Usage: .venv/bin/python figuras/f04_manuscript.py [name ...]   (no name = every figure whose inputs exist)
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

import f01_exploratory as F  # noqa: E402  (style)
import f02_results as G  # noqa: E402  (zone maps, palette, change classes)
import mapstyle as M  # noqa: E402  (polyconic projection, graticule, north arrow, scale bar)
import release as R  # noqa: E402

OUT = Path(__file__).resolve().parent / "manuscript"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update(F.plt.rcParams)
# manuscript style: all text black, about 1.5 pt larger than the exploratory figures; panels titled "(a) Title"
INK = MUTED = "#000000"
GRID = "#dddddd"
FS = 1.5
plt.rcParams.update({"font.size": 10.5, "axes.titlesize": 11, "axes.labelsize": 10, "legend.fontsize": 9,
                     "xtick.labelsize": 9.5, "ytick.labelsize": 9.5, "text.color": INK, "axes.labelcolor": INK,
                     "axes.titlecolor": INK, "xtick.color": INK, "ytick.color": INK, "axes.edgecolor": "#444444",
                     "legend.labelcolor": INK})
ATTR = [("share_thermal_only_%", "temperature only", "#d6452b"),
        ("share_hydric_only_%", "precipitation only", "#2a8fa0"),
        ("share_both_%", "both", "#8a5a9e"),
        ("share_neither_%", "only the combination", "#a8a8a8")]
PRODUCTS = {"terraclimate": "TerraClimate", "cru": "CRU TS", "era5land": "ERA5-Land", "gpcc": "GPCC P, CRU T"}
MIN_PTS = 100


def _ink(fig, min_size=8.0):
    """All text black (grey text left by shared helpers, e.g. the atlas matrix legend) and at least min_size pt."""
    from matplotlib.colors import to_rgb
    from matplotlib.text import Text
    for tx in fig.findobj(Text):
        r, g, b = to_rgb(tx.get_color())
        if abs(r - g) < 0.02 and abs(g - b) < 0.02 and r < 0.9:
            tx.set_color(INK)
        if tx.get_text() and tx.get_fontsize() < min_size:
            tx.set_fontsize(min_size)


def _save(fig, name):
    _ink(fig)
    fig.savefig(OUT / f"{name}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"  → figuras/manuscript/{name}.png", flush=True)


def _clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=INK, labelsize=9.5)


def fig8_attribution_consistency():
    a = R.read_csv("p09b_attribution_latam.csv")
    a = pd.concat([a[a.GID_0 == "ALL"], a[a.GID_0 != "ALL"].sort_values("full_changed_%")])
    pw = R.read_csv("p09h_pairwise_latam.csv")
    pr = R.read_csv("p09h_products_latam.csv")
    fig = plt.figure(figsize=(7.2, 4.6))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1], height_ratios=[1.6, 1], wspace=0.95, hspace=0.6)
    ax = fig.add_subplot(gs[:, 0])
    y = np.arange(len(a))
    left = np.zeros(len(a))
    for col, lab, c in ATTR:
        v = a[col].to_numpy()
        ax.barh(y, v, left=left, color=c, edgecolor="white", linewidth=1, height=0.72, label=lab)
        left += v
    small = (a.points < MIN_PTS).to_numpy()
    ax.barh(y[small], 100, color="none", edgecolor="white", hatch="////", linewidth=0, height=0.72)
    ax.set_yticks(y, [f"{g}  (n={n:,}; {c:.1f}%)" if g != "ALL" else f"All  (n={n:,}; {c:.1f}%)"
                      for g, n, c in zip(a.GID_0, a.points, a["full_changed_%"])], fontsize=8.5)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of the changed area (%)", fontsize=9.5)
    ax.set_title("(a) Attribution of the change", loc="left", fontsize=10.5, color=INK)
    ax.legend(fontsize=8.5, frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.1), ncol=2)
    _clean(ax)
    # b: share of the TerraClimate change reproduced
    ax = fig.add_subplot(gs[0, 1])
    rows = pw.dropna(subset=["of_terraclimate_change_pct"]).copy()
    lab = {"cru × terraclimate": "CRU TS*", "era5land × terraclimate": "ERA5-Land",
           "terraclimate × gpcc": "GPCC", "terraclimate × era5land × gpcc": "ERA5-L. + GPCC",
           "all four": "CRU + ERA5-L. + GPCC"}
    rows = rows[rows.pair.isin(lab)].set_index("pair").loc[list(lab)]
    yy = np.arange(len(rows))[::-1]
    cols = ["#9e9e9e"] + ["#2a6f97"] * (len(rows) - 1)
    ax.barh(yy, rows.of_terraclimate_change_pct, color=cols, height=0.62)
    for yi, v in zip(yy, rows.of_terraclimate_change_pct):
        ax.text(v + 1.5, yi, f"{v:.0f}", va="center", fontsize=8.5, color=INK)
    ax.set_yticks(yy, [lab[p] for p in rows.index], fontsize=8.5)
    ax.set_xlim(0, 100)
    ax.set_xlabel("TerraClimate change reproduced (%)", fontsize=9.5)
    ax.set_title("(b) Consistency with other products", loc="left", fontsize=10.5, color=INK)
    _clean(ax)
    # c: changed share per product
    ax = fig.add_subplot(gs[1, 1])
    pr = pr.set_index("product").loc[list(PRODUCTS)]
    yy = np.arange(len(pr))[::-1]
    ax.barh(yy, pr.changed_pct, color="#7f7f7f", height=0.6)
    for yi, v in zip(yy, pr.changed_pct):
        ax.text(v + 0.3, yi, f"{v:.1f}", va="center", fontsize=8.5, color=INK)
    ax.set_yticks(yy, [PRODUCTS[p] for p in pr.index], fontsize=8.5)
    ax.set_xlim(0, 18)
    ax.set_xlabel("Area that changed zone (%)", fontsize=9.5)
    ax.set_title("(c) Change by product", loc="left", fontsize=10.5, color=INK)
    _clean(ax)
    _save(fig, "fig8_attribution_consistency")


# ======================================================================================================
SAVANNA = (7, 8, 9, 10)                       # RESOLVE tropical/temperate grasslands, savannas, shrublands; flooded
EXCL = [("warmer", "#d6452b"), ("colder", "#2b6fd6"), ("drier", "#c08a2d"), ("wetter", "#2a9d8f"),
        ("region ↔ belt label", "#6f6f6f")]


def _bare(ax, bounds, **kw):
    """Map panel in the style of mudanca_climatica_br: polyconic, graticule, north arrow and scale bar."""
    M.frame(ax, bounds, **kw)


LATAM_BOX = None


def _latam_box():
    """Common bounding box of the Latin American maps (projected), from the 1991–2020 zone map."""
    global LATAM_BOX
    if LATAM_BOX is None:
        z, ext = G.zones(G.MAIN)
        LATAM_BOX = M.data_box(*M.warp(z > 0, ext))
    return LATAM_BOX


def _savanna_mask(shape, ext):
    eco, ext2 = F.read_reduced("resolve_ecoregions_latam.tif", 1, G.RED)
    biome = R.read_csv("resolve_ecoregions_latam.csv").set_index("ECO_ID").BIOME_NUM
    lut = np.zeros(int(biome.index.max()) + 1, "uint8")
    lut[biome.index.to_numpy()] = biome.to_numpy()
    e = eco.filled(0).astype(int)
    b = np.where((e > 0) & (e < len(lut)), lut[np.clip(e, 0, len(lut) - 1)], 0)
    assert b.shape == shape and np.allclose(ext, ext2, atol=0.05), (b.shape, shape, ext, ext2)
    return np.isin(b, SAVANNA)


def fig1_zones():
    """Item 16 (R15): zones 1991–2020 with the savanna and grassland biomes hatched."""
    import f03_atlas as A
    z, ext = G.zones(G.MAIN)
    sav = _savanna_mask(z.shape, ext) & (z > 0)
    s = R.read_csv("v07b_savanna_summary.csv").set_index("item").pct
    fig = plt.figure(figsize=(7.2, 6.4))
    ax = fig.add_axes([0.0, 0.0, 0.68, 1.0])
    zp, pext = M.warp(z, ext)
    sav, _ = M.warp(sav, ext)
    ax.imshow(G.zone_rgb(zp), extent=pext, interpolation="nearest")
    xs, ys = M.grid(zp, pext)
    plt.rcParams["hatch.linewidth"] = 0.35
    ax.contourf(xs, ys, np.ma.masked_where(~sav, np.ones(zp.shape)), levels=[0.5, 1.5], colors="none",
                hatches=["/////"])
    ax.contour(xs, ys, sav.astype(float), levels=[0.5], colors="#3a3a3a", linewidths=0.3)
    _bare(ax, _latam_box())
    A._matrix_legend(fig, [0.74, 0.5, 0.17, 0.36], "en")
    print(f"  savanna biomes: {s.iloc[0]:.1f}% of the area; {s.iloc[1]:.1f}% is a zone named forest inside them")
    _save(fig, "fig1_zones")


def fig2_holdridge():
    """The classification: (a) Holdridge diagram (hexagons as the intersection of the bands of log2 P, log2 R and
    log2 BT, coloured as the map) with the 10 000 points of the domain; (b) the steps from the monthly normals to
    the zone code."""
    from matplotlib.patches import FancyBboxPatch, Polygon
    import classif as K
    from agrometeorologiapy.en.climate_classification import (_HOLDRIDGE_HEXAGONS as HX,
                                                                _HOLDRIDGE_REGION_OF_ZONE as RZ,
                                                                HOLDRIDGE_CRITICAL_LINE, HOLDRIDGE_PET_FACTOR)
    L2 = np.log2
    PF = HOLDRIDGE_PET_FACTOR
    S3 = np.sqrt(3) / 2

    def xy(u, v):
        return 0.5 * (np.asarray(u) - np.asarray(v)), -S3 * (np.asarray(u) + np.asarray(v))

    fig = plt.figure(figsize=(7.2, 6.8))
    ax = fig.add_axes([0.0, 0.35, 1.0, 0.62])
    comp = pd.read_csv(Path(__file__).resolve().parent.parent / "dados" / "composicao_latam_1991_2020.csv")
    comp = comp[comp.codigo > 0]
    share = 100 * comp.groupby(comp.codigo // 100).area_km2.sum() / comp.area_km2.sum()
    s_cl = L2(HOLDRIDGE_CRITICAL_LINE * PF)
    y_cl = -S3 * s_cl
    hexv = [(0.5, 0), (0.5, -0.5), (0, -0.5), (-0.5, 0), (-0.5, 0.5), (0, 0.5)]
    from matplotlib.patches import Rectangle
    box = dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.75)
    for i, (name, bt, pl, rl) in HX.items():
        uc, vc = L2(pl) + 0.5, L2(rl) + 0.5
        col = G.zone_rgb(np.array([[i * 100 + RZ[i] * 10]]))[0, 0]
        poly = Polygon([xy(uc + du, vc + dv) for du, dv in hexv], closed=True, facecolor=col, edgecolor="white",
                       lw=1.0, zorder=2 if 24 <= i <= 30 else 1)
        ax.add_patch(poly)
        x0, y0 = xy(uc, vc)
        if 24 <= i <= 30:                       # subtropical: lower half of the warm temperate hexagon
            clip = Rectangle((-20, -40), 40, 40 + y_cl, transform=ax.transData)
            poly.set_clip_path(clip)
            y0 -= 0.22
        elif 17 <= i <= 23:
            y0 += 0.22
        v = share.get(i, 0.0)
        if v >= 0.05:
            ax.text(x0, y0, f"{v:.1f}", ha="center", va="center", fontsize=8, color=INK, bbox=box, zorder=5)
    # biotemperature: row limits on the left edge, row names
    for bt in (1.5, 3, 6, 12, 24, 48):
        sb = L2(bt * PF)
        x0, y0 = xy(L2(62.5), sb - L2(62.5))
        ax.plot([x0 - 0.5, x0 - 0.1], [y0, y0], color=INK, lw=0.6)
        ax.text(x0 - 0.55, y0, f"{bt:g} °C", ha="right", va="center", fontsize=8)
    for bt, lab in [(1.5, "Subpolar / alpine"), (3, "Boreal / subalpine"), (6, "Cool temperate / montane"),
                    (24, "Tropical / basal")]:
        sc = L2(bt * np.sqrt(2) * PF)
        x0, y0 = xy(L2(62.5), sc - L2(62.5))
        ax.text(x0 - 1.7, y0, lab, ha="right", va="center", fontsize=8.5)
    xl, _ = xy(L2(62.5), s_cl - L2(62.5))
    xr, _ = xy(L2(8000), s_cl - L2(8000))
    ax.plot([xl - 0.1, xr + 0.05], [y_cl, y_cl], color=INK, lw=0.9, ls="--", zorder=4)
    ax.text(xl - 1.7, y_cl + 0.24, "Warm temperate / lower montane", ha="right", va="center", fontsize=8.5)
    ax.text(xl - 1.7, y_cl - 0.24, "Subtropical / premontane", ha="right", va="center", fontsize=8.5)
    ax.plot([xr + 1.15, xr + 1.55], [y_cl, y_cl], color=INK, lw=0.9, ls="--")
    ax.text(xr + 1.62, y_cl, f"frost or\n{HOLDRIDGE_CRITICAL_LINE:.0f} °C line", ha="left", va="center", fontsize=8)
    # P on the right edge: limits of the bands of the rain hexagons
    for pv in (1000, 2000, 4000, 8000, 16000):
        x0, y0 = xy(L2(pv), L2(0.125))
        ax.text(x0 + 0.12, y0, f"{pv:,}", fontsize=8, ha="left", va="center")
    x0, y0 = xy(L2(1000), L2(0.125))
    ax.text(x0 + 0.12, y0 + 0.55, "P (mm)", fontsize=8.5, ha="left", va="center")
    # humidity provinces under the tropical row, along the bands of R
    bottom = L2(48 * PF)
    for k, rv in enumerate([16, 8, 4, 2, 1, 0.5, 0.25, 0.125]):
        vc = L2(rv) + 0.5
        x0, y0 = xy(bottom - vc, vc)
        ax.text(x0 + 0.1, y0 - 0.15, f"{G.PROV[k]} ({rv:g})", fontsize=8, ha="right", va="top", rotation=40,
                rotation_mode="anchor")
    x0, y0 = xy(bottom - L2(16) - 0.5, L2(16) + 0.5)
    ax.text(x0 - 1.0, y0 - 0.5, "Humidity province\n(lower limit of R)", fontsize=8.5, ha="right", va="top")
    ax.set_aspect("equal")
    ax.set_xlim(-6.4, 10.4)
    ax.set_ylim(-11.9, -5.0)
    ax.axis("off")
    ax.set_title("(a) Holdridge diagram (% of the area in each hexagon)", loc="left", fontsize=10.5, color=INK)
    # b  steps of the classification, in two rows
    bx = fig.add_axes([0.0, 0.0, 1.0, 0.3])
    bx.axis("off")
    bx.set_xlim(0, 4)
    bx.set_ylim(0, 2)
    bx.set_title("(b) Classification of a pixel", loc="left", fontsize=10.5, color=INK)
    steps = ["Monthly T and P,\nelevation, frost days",
             "BT (eq. 1), PET = 58.93 BT,\nR = PET / P (eq. 2, 3)",
             "Hexagon: bands of\nlog₂ P, log₂ R, log₂ BT",
             "Humidity province:\nband of R",
             "Sea-level BT (6 °C km⁻¹)\n→ latitudinal region",
             "Site and sea-level BT\n→ altitudinal belt",
             "Frost ≥ 0.5 d per year:\nwarm temperate, lower\nmontane; else subtropical,\npremontane",
             "Zone code =\n100 hexagon\n+ 10 region + belt"]
    pos = [(0.5, 1.5), (1.5, 1.5), (2.5, 1.5), (3.5, 1.5), (0.5, 0.5), (1.5, 0.5), (2.5, 0.5), (3.5, 0.5)]
    w, h = 0.86, 0.78
    for k, ((x, y), tx) in enumerate(zip(pos, steps)):
        bx.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.01,rounding_size=0.05",
                                    facecolor="#e3ecf7" if k == len(steps) - 1 else "#f3f3f3",
                                    edgecolor="#444444", lw=0.7))
        bx.text(x, y, tx, ha="center", va="center", fontsize=8)
    arrow = dict(arrowstyle="-|>", color=INK, lw=0.8, shrinkA=0, shrinkB=0)
    for a, b in [(0, 1), (1, 2), (2, 3), (4, 5), (5, 6), (6, 7)]:
        bx.annotate("", xy=(pos[b][0] - w / 2, pos[b][1]), xytext=(pos[a][0] + w / 2, pos[a][1]), arrowprops=arrow)
    bx.annotate("", xy=(pos[4][0], pos[4][1] + h / 2), xytext=(pos[1][0] - 0.1, pos[1][1] - h / 2),
                arrowprops=dict(arrow, connectionstyle="arc3,rad=0"))
    _save(fig, "fig2_holdridge")


def fig2_axes():
    """The axes of the classification (manuscript version of atlas fig_ejes): latitudinal region, altitudinal belt,
    thermal class and humidity province, 2 × 2, with the share of the area of each class."""
    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Patch
    import f03_atlas as A
    z, ext = G.zones(G.MAIN)
    code = z.astype(int)
    reg, belt = code // 10 % 10, code % 10
    T, H = G.axes_of(code)
    ok = code > 0
    w = np.cos(np.deg2rad(np.linspace(ext[3], ext[2], z.shape[0])))[:, None] * np.ones(z.shape)
    L = A.LEG
    spec = [("(a) Latitudinal region", reg, range(7, 0, -1),
             ["#191919", "#3b3b6b", "#0e3d7e", "#2370cd", "#6aabf1", "#f2c14e", "#d6452b"],
             lambda k: L["region"]["en"][str(k)], 1),
            ("(b) Altitudinal belt", belt, [0, 6, 5, 4, 3, 2, 1],
             ["#e8e0c8", "#191919", "#5a3e8e", "#0e3d7e", "#2370cd", "#6aabf1", "#cce3fd"],
             lambda k: L["belt"]["en"][str(k)], 0),
            ("(c) Thermal class", T, range(7, 0, -1),
             ["#191919", "#5a3e8e", "#0e3d7e", "#2370cd", "#6aabf1", "#f2c14e", "#d6452b"],
             lambda k: L["thermalNames"]["en"][str(k)], 1),
            ("(d) Humidity province", H, range(7, -1, -1), ["#" + c for c in L["provinceColors"]],
             lambda k: L["provinces"]["en"][k], 0)]
    fig, axs = plt.subplots(2, 2, figsize=(7.2, 10.6))
    tot = w[ok].sum()
    for ax, (title, x, ks, cols, nm, off) in zip(axs.ravel(), spec):
        img, pext = M.warp(np.ma.masked_where(~ok | (x < 0), x - off), ext)
        ax.imshow(img, extent=pext, cmap=ListedColormap(cols), vmin=-0.5, vmax=len(cols) - 0.5,
                  interpolation="nearest")
        _bare(ax, _latam_box(), fs=7)
        ax.set_title(title, loc="left", fontsize=10.5, color=INK)
        hs = []
        for k in ks:
            p = 100 * w[ok & (x == k)].sum() / tot
            if p > 0.05:
                hs.append(Patch(color=cols[k - off], label=f"{nm(k)} ({p:.1f}%)"))
        ax.legend(handles=hs, loc="upper left", bbox_to_anchor=(0, -0.06), fontsize=8.5, frameon=False,
                  handlelength=1.2, borderaxespad=0, ncol=1)
    fig.subplots_adjust(left=0.07, right=0.99, wspace=0.18, hspace=0.5, top=0.97, bottom=0.17)
    _save(fig, "fig2_axes")


def fig3_validation():
    """Item 18 (S2), 10, 12, 32: a quantity agreement vs null maps; b partition benchmark; c Monte Carlo map."""
    n = R.read_csv("v05b_null_agreement.csv")
    bm = R.read_csv("v06b_benchmark.csv")
    p, ext = F.read_reduced("v09_map_prob_latam.tif", 1, 1)
    fig = plt.figure(figsize=(7.2, 6.4))
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.05], hspace=0.55, wspace=0.12)
    # a
    ax = fig.add_subplot(gs[0, 0])
    rows = [("COL", "zone (T × humidity)"), ("CRI", "zone (T × humidity)"), ("BRA", "zone (T × humidity)"),
            ("GTM", "zone (T × humidity)"), ("ARG", "belt"), ("ARG", "region"), ("ARG", "humidity")]
    y = np.arange(len(rows))[::-1]
    for yi, (c, axis) in zip(y, rows):
        g = n[(n.iso3 == c) & (n.axis == axis)].set_index("reference").agreement_pct
        nulls = g.drop("ours", errors="ignore")
        ax.plot([nulls.min(), nulls.max()], [yi, yi], color=GRID, lw=4, solid_capstyle="round", zorder=1)
        ax.scatter(nulls, [yi] * len(nulls), s=14, color="#9e9e9e", zorder=2)
        ax.scatter(g.get("ours"), yi, s=30, color="#1b64be", zorder=3)
    lab = [f"{c} {('zone' if a.startswith('zone') else a)}" for c, a in rows]
    ax.set_yticks(y, lab, fontsize=8.5)
    ax.set_xlim(20, 100)
    ax.set_xlabel("Quantity agreement (%)", fontsize=9.5)
    ax.scatter([], [], s=30, color="#1b64be", label="this map")
    ax.scatter([], [], s=14, color="#9e9e9e", label="null maps")
    ax.legend(fontsize=7.5, frameon=False, loc="upper left", bbox_to_anchor=(0.0, -0.22), ncol=2)
    ax.set_title("(a) National life-zone maps", loc="left", fontsize=10.5, color=INK)
    _clean(ax)
    # b
    ax = fig.add_subplot(gs[1, 0])
    parts = [("zone", "Holdridge zone", "#1b64be"), ("bt_p_bins", "BT × P quantiles", "#7fb2e5"),
             ("hexagon", "hexagon only", "#a8a8a8"), ("ecoregion", "ecoregion", "#2a9d8f"),
             ("biome", "biome", "#8fcfc6"), ("koppen", "Köppen-Geiger", "#c08a2d")]
    vars_ = [("treecover", "tree cover"), ("height", "canopy height"), ("npp", "NPP"),
             ("agb_cci", "biomass CCI"), ("agbd_gedi", "biomass GEDI")]
    yv = np.arange(len(vars_))[::-1]
    h = 0.13
    for k, (pid, plab, col) in enumerate(parts):
        g = bm[bm.partition == pid].set_index("var")
        ax.barh(yv + (2.5 - k) * h, [g.loc[v, "r2_cv"] for v, _ in vars_], h, color=col, label=plab)
    ax.set_yticks(yv, [l for _, l in vars_], fontsize=8.5)
    ax.set_xlim(0, 0.85)
    ax.set_xlabel("Cross-validated R² (ranks)", fontsize=9.5)
    ax.legend(fontsize=7, frameon=False, loc="upper left", bbox_to_anchor=(0.0, -0.22), ncol=3)
    ax.set_title("(b) Vegetation structure", loc="left", fontsize=10.5, color=INK)
    _clean(ax)
    # c
    ax = fig.add_subplot(gs[:, 1])
    pp, pext = M.warp(p, ext)
    im = ax.imshow(pp, extent=pext, cmap=F.BLUE, vmin=0, vmax=1, interpolation="nearest")
    _bare(ax, _latam_box())
    cb = plt.colorbar(im, ax=ax, shrink=0.5, pad=0.07, orientation="horizontal")
    cb.set_label("Probability of keeping the zone", fontsize=8.5)
    cb.outline.set_visible(False)
    lat = np.linspace(ext[3], ext[2], p.shape[0])[:, None] * np.ones(p.shape)
    wa = np.cos(np.deg2rad(lat))[~np.ma.getmaskarray(p)]
    pv = p.compressed()
    ax.set_title(f"(c) Station error: mean {np.average(pv, weights=wa):.2f};\n"
                 f"{100 * np.average(pv < 0.5, weights=wa):.1f}% of the area below 0.5", loc="left", fontsize=10.5,
                 color=INK)
    _save(fig, "fig3_validation")


def _consistent_points():
    """Points whose change (TerraClimate) is reproduced in the same direction by CRU TS and ERA5-Land."""
    d = R.read_csv("p09d_robust_points.csv")
    T1, H1 = G.axes_of(d.z1991.to_numpy())
    sgn = {}
    for p in ("terraclimate", "cru", "era5land"):
        T0, H0 = G.axes_of(d[f"z_{p}"].to_numpy())
        sgn[p] = (np.sign(T1 - T0), np.sign(H1 - H0), d[f"z_{p}"].to_numpy() != d.z1991.to_numpy())
    ok = sgn["terraclimate"][2].copy()
    for p in ("cru", "era5land"):
        ok &= sgn[p][2] & (sgn[p][0] == sgn["terraclimate"][0]) & (sgn[p][1] == sgn["terraclimate"][1])
    return d.assign(consistent=ok, changed=sgn["terraclimate"][2])


def fig4_change():
    """Items 15, 17, 21: exclusive kind of change (with the region ↔ belt exchange) and points of consistent change;
    exclusive categories per country with the consistent share."""
    (z0, ext), (z1, _) = G.zones(G.REF), G.zones(G.MAIN)
    c = G._change_class(z0, z1)
    pts = _consistent_points()
    t = R.read_csv("p05_transitions_latam.csv")
    t = t[t.z0 != t.z1]
    T0, H0 = G.axes_of(t.z0.to_numpy())
    T1, H1 = G.axes_of(t.z1.to_numpy())
    t["cat"] = np.select([T1 > T0, T1 < T0, H1 < H0, H1 > H0], [0, 1, 2, 3], 4)
    area = pd.read_csv(Path(__file__).resolve().parent.parent / "dados" / "atlas_paises.csv")
    area = area[area.GID_0 != "LATAM"].set_index("GID_0")
    area = area[area.area_km2 > 5000]
    tab = t.groupby(["GID_0", "cat"]).area.sum().unstack(fill_value=0).reindex(area.index, fill_value=0)
    tab = 100 * tab.div(area.area_km2, axis=0)
    tab = tab.assign(tot=tab.sum(1)).sort_values("tot")
    # consistent share per country (points ≥ MIN_PTS), as % of the country's area: map change × point fraction
    att = R.read_csv("p09b_attribution_points.csv")[["pid", "GID_0"]]
    pts = pts.merge(att, on="pid", how="left")
    cons = {}
    for gid, gp in pts.groupby("GID_0"):
        if len(gp) >= MIN_PTS and gp.changed.any():
            cons[gid] = (gp.w * gp.consistent).sum() / (gp.w * gp.changed).sum()
    fig = plt.figure(figsize=(7.2, 5.4))
    ax = fig.add_axes([0.0, 0.02, 0.56, 0.93])
    cols = ["#ececec"] + [col for _, col in EXCL]
    cc = np.ma.masked_where(np.ma.getmaskarray(c), np.where(c == 5, 5, c))
    from matplotlib.colors import ListedColormap
    ccp, pext = M.warp(cc, ext)
    ax.imshow(ccp, extent=pext, cmap=ListedColormap(cols), vmin=-0.5, vmax=5.5, interpolation="nearest")
    k = pts[pts.consistent]
    ax.scatter(*M.xy(k.lon, k.lat), s=0.6, color="#111111", lw=0, zorder=3)
    _bare(ax, _latam_box())
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    hd = [Patch(color=col, label=l) for l, col in EXCL]
    hd.append(Line2D([], [], marker="o", ls="", ms=2, color="#111111", label="consistent in 3 products"))
    ax.legend(handles=hd, loc="lower left", bbox_to_anchor=(0.0, 0.2), fontsize=8, frameon=False)
    lat = np.linspace(ext[3], ext[2], c.shape[0])[:, None] * np.ones(c.shape)
    wa = np.cos(np.deg2rad(lat))[~np.ma.getmaskarray(c)]
    pct = 100 * np.average(c.compressed() > 0, weights=wa)
    ax.set_title(f"(a) Change 1961–1990 → 1991–2020 ({pct:.1f}% of the area)", loc="left", fontsize=10.5, color=INK)
    bx = fig.add_axes([0.76, 0.08, 0.23, 0.86])
    y = np.arange(len(tab))
    left = np.zeros(len(tab))
    for j, (l, col) in enumerate(EXCL):
        v = tab.get(j, pd.Series(0, index=tab.index)).to_numpy()
        bx.barh(y, v, left=left, color=col, height=0.72)
        left += v
    for yi, gid in zip(y, tab.index):
        if gid in cons:
            bx.scatter(tab.tot[gid] * cons[gid], yi, marker="|", s=60, color="#111111", zorder=3)
    bx.set_yticks(y, area.loc[tab.index, "COUNTRY"], fontsize=8.5)
    bx.set_xlabel("Area that changed (%)", fontsize=9.5)
    bx.set_title("(b) By country", loc="left", fontsize=10.5, color=INK)
    _clean(bx)
    _save(fig, "fig4_change")


def fig5_belts():
    """Item 8 (R5): rise of each belt limit per 0.5° block, with the expected rise per product; climate velocity."""
    b = R.read_csv("p09c_limits_blocks_latam.csv")
    s = R.read_csv("p09c_limits_summary_latam.csv")
    e = R.read_csv("p09c_expected_shift_latam.csv")
    v, ext = F.read_reduced("p09c_velocity_latam.tif", 1, 1)
    order = ["basal|premontane", "premontane|lower montane", "lower montane|montane", "montane|subalpine",
             "subalpine|alpine", "alpine|nival"]
    fig = plt.figure(figsize=(7.2, 5.6))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1], height_ratios=[1, 1], wspace=0.15, hspace=0.4)
    pal = {"cru": "#c08a2d", "terraclimate": "#2a6f97", "era5land": "#8a5a9e"}
    for r, (sy, lab) in enumerate([("Andes", "Andes"), ("Mexico & Central America", "Mexico & Central America")]):
        ax = fig.add_subplot(gs[r, 0])
        ss = s[s.system == sy].set_index("limit")
        lims = [l for l in order if l in ss.index and ss.loc[l, "blocks"] >= 10]
        for i, l in enumerate(lims):
            g = b[(b.system == sy) & (b.limit == l)]
            jit = np.random.default_rng(i).uniform(-0.25, 0.25, len(g))
            ax.scatter(i + jit, g.shift_m, s=2, color="#b9b9b9", lw=0)
            ax.plot([i - 0.32, i + 0.32], [ss.loc[l, "median_shift_m"]] * 2, color=INK, lw=1.6)
            ax.plot([i, i], [ss.loc[l, "p25"], ss.loc[l, "p75"]], color=INK, lw=0.8)
            ax.text(i, -240, f"n={int(ss.loc[l, 'blocks'])}", ha="center", fontsize=7, color=MUTED)
        ee = e[e.system == sy]
        for _, rr in ee.iterrows():
            ax.axhline(rr.expected_shift_m, color=pal.get(rr["product"], MUTED), lw=0.8, ls="--")
        ax.axhline(0, color=GRID, lw=0.8)
        ab = {"basal": "B", "premontane": "P", "lower montane": "LM", "montane": "M", "subalpine": "SA",
              "alpine": "A", "nival": "N"}
        ax.set_xticks(range(len(lims)), ["|".join(ab[x] for x in l.split("|")) for l in lims], fontsize=8.5)
        ax.set_ylim(-250, 350)
        ax.set_ylabel("Rise of the limit (m)", fontsize=9.5)
        ax.set_title(f"({'ab'[r]}) {lab}", loc="left", fontsize=10.5, color=INK)
        _clean(ax)
    ax = fig.add_subplot(gs[:, 1])
    from matplotlib.colors import LogNorm
    vp, pext = M.warp(np.ma.masked_invalid(np.abs(v.filled(np.nan))), ext)
    im = ax.imshow(vp, extent=pext, cmap=F.ORANGE, norm=LogNorm(0.1, 100), interpolation="nearest")
    _bare(ax, _latam_box(), fs=7)
    cb = plt.colorbar(im, ax=ax, shrink=0.8, pad=0.08, orientation="horizontal", ticks=[0.1, 1, 10, 100])
    cb.ax.set_xticklabels(["0.1", "1", "10", "100"], fontsize=8.5)
    cb.set_label("Climate velocity of thermal BT (km per decade)", fontsize=8.5)
    cb.outline.set_visible(False)
    ax.set_title("(c) Climate velocity", loc="left", fontsize=10.5, color=INK)
    from matplotlib.lines import Line2D
    fig.legend(handles=[Line2D([], [], color=pal[p], ls="--", lw=1.0, label=f"expected, {PRODUCTS[p]}")
                        for p in ("cru", "terraclimate", "era5land")],
               fontsize=8.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=3)
    _save(fig, "fig5_belts")


def fig6_trends():
    """Item 30 (S14): Sen slopes 1981–2024 of thermal BT and log₂ P in TerraClimate and ERA5-Land."""
    from matplotlib.colors import TwoSlopeNorm
    fig, axs = plt.subplots(2, 2, figsize=(7.2, 7.4), layout="constrained")
    for c, (name, prod) in enumerate([("p09_trends_latam_1981_2024.tif", "TerraClimate"),
                                      ("p09_trends_latam_1981_2024_era5land.tif", "ERA5-Land")]):
        for r, (j, title, unit, lim, cmap) in enumerate([
                (0, "thermal biotemperature", "°C per decade", 0.6, F.DIVERG.reversed()),
                (2, "annual precipitation", "log₂ P per decade", 0.15, F.DIVERG)]):
            ax = axs[r, c]
            sl, ext = F.read_reduced(name, 3 * j + 1, 1)
            sig, _ = F.read_reduced(name, 3 * j + 3, 1)
            slp, pext = M.warp(sl, ext)
            im = ax.imshow(slp, extent=pext, cmap=cmap, norm=TwoSlopeNorm(0, -lim, lim), interpolation="nearest")
            nsig, _ = M.warp(sig.filled(1) <= 0.5, ext)
            ax.contourf(*M.grid(nsig, pext), np.ma.masked_where(~nsig, np.ones(nsig.shape)),
                        levels=[0.5, 1.5], colors="none", hatches=["////"])
            _bare(ax, _latam_box(), fs=7)
            ax.set_title(f"({'abcd'[2 * r + c]}) {prod}: {title}", loc="left", fontsize=10, color=INK)
            if c == 1:
                cb = plt.colorbar(im, ax=axs[r, :], shrink=0.7, pad=0.02)
                cb.set_label(unit, fontsize=9.5)
                cb.outline.set_visible(False)
    _save(fig, "fig6_trends")


def fig7_moving_normals():
    """Items 5–6 (R2/R3): single-product moving normals, product noise floor and 30-year CRU variability."""
    s = R.read_csv("p09g_series_latam.csv")
    nz = R.read_csv("p09g_noise_latam.csv")
    v = R.read_csv("p09g_variability_latam.csv")
    fig = plt.figure(figsize=(7.2, 5.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.2, 1], hspace=0.5, wspace=0.3)
    ax = fig.add_subplot(gs[0, :])
    for p, col in (("cru", "#c08a2d"), ("terraclimate", "#2a6f97")):
        g = s[s["product"] == p]
        ax.fill_between(g.end_year, g.ci_low, g.ci_high, color=col, alpha=0.18, lw=0)
        ax.plot(g.end_year, g.changed_pct, color=col, lw=1.6, label=f"{PRODUCTS[p]}: any change")
        ax.plot(g.end_year, g.warmer_pct, color=col, lw=1, ls="--", label=f"{PRODUCTS[p]}: warmer")
    g = s[s["product"] == "splice"]
    ax.plot(g.end_year, g.changed_pct, color=MUTED, lw=0.8, ls=":", label="CRU TS ≤1957 + TerraClimate (splice)")
    ax.axvline(1990, color=GRID, lw=0.8)
    ax.set_xlabel("Last year of the 30-year window", fontsize=9.5)
    ax.set_ylabel("Area in another class than\nthe product's 1961–1990 (%)", fontsize=9.5)
    ax.legend(fontsize=8, frameon=False, ncol=2, loc="upper center")
    ax.set_ylim(0, 20.5)
    ax.set_title("(a) Moving normals, each product against its own 1961–1990", loc="left", fontsize=10.5, color=INK)
    _clean(ax)
    ax = fig.add_subplot(gs[1, 0])
    ax.plot(nz.end_year, nz.differ_pct, color=INK, lw=1.4, label="any")
    ax.plot(nz.end_year, nz.thermal_differ_pct, color="#d6452b", lw=1, label="thermal")
    ax.plot(nz.end_year, nz.humidity_differ_pct, color="#2a9d8f", lw=1, label="humidity")
    ax.set_xlabel("Last year of the window", fontsize=9.5)
    ax.set_ylabel("CRU TS ≠ TerraClimate (%)", fontsize=9.5)
    ax.legend(fontsize=7.5, frameon=False)
    ax.set_title("(b) Difference between products", loc="left", fontsize=10.5, color=INK)
    _clean(ax)
    ax = fig.add_subplot(gs[1, 1])
    cats = [("changed_pct", "any", INK), ("warmer_pct", "warmer", "#d6452b"), ("drier_pct", "drier", "#c08a2d"),
            ("wetter_pct", "wetter", "#2a9d8f")]
    early = v[v.end_year_1 <= 1990]
    last = v[v.end_year_1 == 2020].iloc[0]
    for i, (col, lab, c) in enumerate(cats):
        ax.plot([i, i], [early[col].min(), early[col].max()], color=c, lw=5, alpha=0.35, solid_capstyle="butt")
        ax.scatter(i, last[col], color=c, s=26, zorder=3)
    ax.set_xticks(range(len(cats)), [l for _, l, _ in cats], fontsize=8.5)
    ax.set_ylabel("Change between windows\n30 years apart (%)", fontsize=9.5)
    ax.set_title("(c) CRU TS: before 1990 vs 1990→2020", loc="left", fontsize=10.5, color=INK)
    ax.set_ylim(0, 15)
    _clean(ax)
    _save(fig, "fig7_moving_normals")


def figS_mc_limits():
    """Item 22 (S6): over the Chaco and southern Brazil the low probability of the Monte Carlo map sits on the class
    limits of the zone map itself (humidity province and thermal class), not on artefacts of the random-field
    generator. a: probability with the limits drawn on top; b: zones with the same limits; c: probability against
    the distance to the nearest humidity or thermal limit."""
    import rasterio
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.lines import Line2D
    from rasterio.windows import from_bounds
    from scipy.ndimage import distance_transform_edt, median_filter
    from scipy.stats import spearmanr
    b = (-66, -32, -48, -12)                         # left, bottom, right, top

    def rd(name, band=1, f=1):
        with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(name)) as src:
            w = from_bounds(*b, src.transform)
            a = src.read(band, window=w, out_shape=(int(round(w.height / f)), int(round(w.width / f))))
            a = a.astype("float32")
            sc = float(src.tags().get(R.SCALE_TAG, 1))
            nd = src.nodata
            if nd is not None and not np.isnan(nd):
                a[a == nd] = np.nan
            return a * sc
    p = rd("v09_map_prob_latam.tif")                 # MC map at 1/4 (0.033°, ~3.7 km), read whole
    z = np.nan_to_num(rd("holdridge_latam_1991_2020.tif", 1, 4)).astype(int)   # zones on the same grid
    assert z.shape == p.shape, (z.shape, p.shape)
    T, H = G.axes_of(z)
    ext = (b[0], b[2], b[1], b[3])
    km = (111.32 * 0.0333, 111.32 * 0.0333 * np.cos(np.deg2rad(22)))           # pixel size (rows, cols)

    def dist(X):                                     # km to the nearest change of class (0 on the limit)
        e = np.zeros(X.shape, bool)
        dy, dx = X[:-1] != X[1:], X[:, :-1] != X[:, 1:]
        e[:-1] |= dy
        e[1:] |= dy
        e[:, :-1] |= dx
        e[:, 1:] |= dx
        return distance_transform_edt(~e, sampling=km)
    DH, DT = dist(H), dist(T)
    ok = np.isfinite(p) & (z > 0)
    rho = spearmanr(p[ok], np.minimum(DH, DT)[ok]).statistic

    bounds = M.inner_box(ext)
    pp, pext = M.warp(np.ma.masked_invalid(p), ext)
    zp, _ = M.warp(z, ext)
    Tp, Hp = G.axes_of(zp)
    land = zp > 0
    xs, ys = M.grid(zp, pext)
    # class limits for display: median-filtered class fields (removes single-pixel speckle), half-integer contours
    Hs = np.ma.masked_where(~land, median_filter(Hp, 3).astype(float))
    Ts = np.ma.masked_where(~land, median_filter(Tp, 3).astype(float))
    HUM, THE = "#111111", "#7b2cbf"

    def limits(ax):
        ax.contour(xs, ys, Hs, levels=np.arange(-0.5, 8), colors=HUM, linewidths=0.45)
        ax.contour(xs, ys, Ts, levels=np.arange(0.5, 8), colors=THE, linewidths=1.1)
    cmap = LinearSegmentedColormap.from_list("prob", ["#67000d", "#d6452b", "#f6b4b4", "#f4f4f4", "#9dc8f7",
                                                      "#1b64be"])
    fig = plt.figure(figsize=(7.2, 6.9))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.5, 1], hspace=0.2, wspace=0.3)
    ax = fig.add_subplot(gs[0, 0])
    im = ax.imshow(pp, extent=pext, cmap=cmap, vmin=0, vmax=1, interpolation="nearest")
    limits(ax)
    M.frame(ax, bounds, fs=7.5, border_lw=0.7, border_color="#6f6f6f", border_ls=(0, (4, 2)))
    ax.set_title("(a) Probability of keeping the zone", loc="left", fontsize=10, color=INK)
    ax = fig.add_subplot(gs[0, 1])
    ax.imshow(G.zone_rgb(zp), extent=pext, interpolation="nearest")
    limits(ax)
    M.frame(ax, bounds, fs=7.5, border_lw=0.7, ylabels=False, border_color="#6f6f6f",
                border_ls=(0, (4, 2)))
    ax.set_title("(b) Zones 1991–2020", loc="left", fontsize=10, color=INK)
    # legend and colour bar under the maps
    lg = fig.add_subplot(gs[1, 0])
    lg.axis("off")
    cax = lg.inset_axes([0.04, 0.72, 0.8, 0.07])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=[0, 0.25, 0.5, 0.75, 1])
    cb.ax.set_xticklabels(["0", "0.25", "0.5", "0.75", "1"])
    cb.ax.tick_params(labelsize=8.5)
    cb.set_label("Probability of keeping the zone (a)", fontsize=9)
    cb.outline.set_visible(False)
    lg.legend(handles=[Line2D([], [], color=HUM, lw=0.8, label="humidity-province limit"),
                       Line2D([], [], color=THE, lw=1.4, label="thermal-class limit"),
                       Line2D([], [], color="#6f6f6f", lw=0.7, ls=(0, (4, 2)), label="country border")],
              loc="upper left", bbox_to_anchor=(0.02, 0.4), fontsize=8.5, frameon=False, title="Lines in (a) and (b)",
              title_fontsize=8.5, alignment="left")
    # c: probability against the distance to the nearest limit
    ax = fig.add_subplot(gs[1, 1])
    edges = np.arange(0, 44, 4.0)
    mid = (edges[:-1] + edges[1:]) / 2
    lat = np.linspace(b[3], b[1], p.shape[0])[:, None] * np.ones(p.shape)
    wa = np.cos(np.deg2rad(lat))
    out = {}
    for lab, D, col in (("humidity limit", DH, HUM), ("thermal limit", DT, THE),
                        ("either limit", np.minimum(DH, DT), "#d6452b")):
        m = [ok & (D >= a) & (D < c) for a, c in zip(edges[:-1], edges[1:])]
        y = [np.average(p[k], weights=wa[k]) if k.sum() > 50 else np.nan for k in m]
        ax.plot(mid, y, color=col, lw=1.6 if lab == "either limit" else 1.1, marker="o", ms=3, label=lab)
        out[lab] = y
    near = ok & (np.minimum(DH, DT) < 4)
    far = ok & (np.minimum(DH, DT) >= 20)
    s_near = 100 * np.average(p[near] < 0.5, weights=wa[near])
    s_far = 100 * np.average(p[far] < 0.5, weights=wa[far])
    ax.set_xlim(0, 40)
    ax.set_ylim(0.4, 0.9)
    ax.set_xlabel("Distance to the nearest class limit (km)", fontsize=9)
    ax.set_ylabel("Mean probability", fontsize=9)
    ax.tick_params(labelsize=8.5)
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    ax.text(0.02, 0.97, f"area below 0.5: {s_near:.0f}% within 4 km\nof a limit, {s_far:.0f}% beyond 20 km\n"
                        f"Spearman ρ = {rho:.2f}", transform=ax.transAxes, fontsize=8, va="top", color=INK)
    ax.set_title("(c) Probability rises away from the limits", loc="left", fontsize=10, color=INK)
    _clean(ax)
    print(f"  ρ(p, distance to either limit) = {rho:.2f}; p<0.5: {s_near:.1f}% (<4 km) vs {s_far:.1f}% (≥20 km)")
    _save(fig, "figS_mc_limits")


THERMAL, HYDRIC = "#d6452b", "#2a8fa0"


def _window_curve(ax, a, iso, axis, mode, rule, color, label, ls="-", dy=0.0):
    s = a[(a.iso3 == iso) & (a.axis == axis) & (a["mode"] == mode) & (a.rule == rule)].sort_values("end_year")
    ax.fill_between(s.end_year, s.ci_low, s.ci_high, color=color, alpha=0.15, lw=0)
    ax.plot(s.end_year, s.agreement, color=color, lw=1.5, ls=ls)
    y = s.agreement.iloc[-1]
    ax.text(s.end_year.iloc[-1] + 1.5, y + dy, label, fontsize=8, color=INK, va="center")


def _offset_curve(ax, off, an, iso, axis, rule, color, years):
    """Agreement that a uniform temperature offset equal to each window's mean anomaly gives (v05d)."""
    o = off[(off.iso3 == iso) & (off.axis == axis) & (off.rule == rule)].sort_values("offset")
    x = an[an.iso3 == iso].set_index("end_year").dT.reindex(years)
    ax.plot(years, np.interp(x, o.offset, o.agreement), color=color, lw=1.0, ls=":", alpha=0.9)


def fig9_map_age():
    """Q3: agreement with the national maps along the moving windows (v05c) and change of the FAO level I and
    IPCC climate zones (p05c, p05d)."""
    a = R.read_csv("v05c_window_agreement.csv")
    a = a[a["product"] == "cru"]
    fao = R.read_csv("p05c_fao_levels_latam.csv").set_index("GID_0")
    ipcc = R.read_csv("p05d_ipcc_change.csv")
    ipcc = ipcc[(ipcc.pet == "pm") & (ipcc.n_points >= MIN_PTS)].set_index("GID_0")
    off = R.read_csv("v05d_offset_agreement.csv")
    an = R.read_csv("v05d_window_anomaly.csv")
    an = an[an["product"] == "cru"]
    cons = R.read_csv("p05e_ipcc_consistency.csv").set_index("GID_0")
    yrs = np.arange(1930, 2024)
    fig = plt.figure(figsize=(7.2, 6.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.15], hspace=0.45, wspace=0.42)
    # a  Brazil
    ax = fig.add_subplot(gs[0, 0])
    ax.axvspan(1950, 1990, color=GRID, alpha=0.6, lw=0)
    ax.text(1970, 92.5, "map data\n1950–1990", fontsize=7.5, color=MUTED, ha="center", va="top")
    _window_curve(ax, a, "BRA", "humidity", "P", "frost", HYDRIC, "humidity\n(P only)")
    _window_curve(ax, a, "BRA", "thermal", "both", "frost", THERMAL, "thermal", dy=1.2)
    _window_curve(ax, a, "BRA", "zone", "both", "frost", INK, "zone", ls="--", dy=-1.2)
    _offset_curve(ax, off, an, "BRA", "thermal", "frost", THERMAL, yrs)
    ax.set_ylim(70, 93)
    ax.set_xlim(1928, 2040)
    ax.set_xticks([1930, 1960, 1990, 2020])
    ax.set_ylabel("Quantity agreement with\nthe national map (%)", fontsize=9.5)
    ax.set_xlabel("Last year of the 30-year window", fontsize=9.5)
    ax.set_title("(a) Brazil (Tres et al., 2020)", loc="left", fontsize=10.5, color=INK)
    _clean(ax)
    # b  Argentina
    ax = fig.add_subplot(gs[0, 1])
    ax.axvspan(1921, 1961, color=HYDRIC, alpha=0.10, lw=0)
    ax.axvspan(1986, 2000, color=THERMAL, alpha=0.10, lw=0)
    ax.text(1941, 100.6, "map P 1921–1961", fontsize=8, color=MUTED, ha="center", va="top")
    ax.text(1993, 100.6, "map T 1986–2000", fontsize=8, color=MUTED, ha="center", va="top")
    _window_curve(ax, a, "ARG", "belt", "T", "critline", THERMAL, "belt\n(T only)")
    _window_curve(ax, a, "ARG", "humidity", "P", "frost", HYDRIC, "humidity\n(P only)")
    _window_curve(ax, a, "ARG", "region", "T", "critline", THERMAL, "region\n(T only)", ls="--")
    _offset_curve(ax, off, an, "ARG", "belt", "critline", THERMAL, yrs)
    _offset_curve(ax, off, an, "ARG", "region", "critline", THERMAL, yrs)
    ax.set_ylim(70, 101)
    ax.set_xlim(1918, 2040)
    ax.set_xticks([1930, 1960, 1990, 2020])
    ax.set_xlabel("Last year of the 30-year window", fontsize=9.5)
    ax.set_title("(b) Argentina (Derguy et al., 2019)", loc="left", fontsize=10.5, color=INK)
    _clean(ax)
    # c  FAO level I and IPCC climate zones
    ax = fig.add_subplot(gs[1, :])
    order = ["LATAM"] + [g for g in ipcc.drop("LATAM").sort_values("changed_pct").index[::-1]]
    names = pd.read_csv(Path(__file__).resolve().parent.parent / "dados" / "atlas_paises.csv").set_index("GID_0")
    x = np.arange(len(order))
    wdt = 0.38
    for k, g in enumerate(order):
        f = fao.loc[g]
        ax.bar(k - wdt / 2, f.level1_thermal_pct, wdt, color=THERMAL)
        ax.bar(k - wdt / 2, f.level1_pct - f.level1_thermal_pct, wdt, bottom=f.level1_thermal_pct, color=HYDRIC)
        i = ipcc.loc[g]
        ax.bar(k + wdt / 2, i.thermal_pct, wdt, color=THERMAL, hatch="////", edgecolor="white", lw=0)
        ax.bar(k + wdt / 2, i.hydric_pct, wdt, bottom=i.thermal_pct, color=HYDRIC, hatch="////",
               edgecolor="white", lw=0)
        ax.plot([k + wdt / 2] * 2, [i.ci_low, i.ci_high], color=INK, lw=0.8)
        if g in cons.index:
            ax.plot(k + wdt / 2, cons.loc[g, "trio_area_pct"], marker="D", ms=3.5, color=INK, mec="white", mew=0.6)
    ax.set_xticks(x, ["Latin America" if g == "LATAM" else names.loc[g, "COUNTRY"] for g in order],
                  fontsize=8.5, rotation=30, ha="right")
    ax.set_ylabel("Area that changed class,\n1961–1990 → 1991–2020 (%)", fontsize=9.5)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=THERMAL, label="thermal (temperature class)"),
                       Patch(color=HYDRIC, label="hydric (same temperature class)"),
                       Patch(facecolor="#bbbbbb", label="left: FAO level I (whole map)"),
                       Patch(facecolor="#bbbbbb", hatch="////", edgecolor="white",
                             label="right: IPCC climate zone (points, 95% CI)"),
                       plt.Line2D([], [], marker="D", ms=3.5, color=INK, mec="white", lw=0,
                                  label="IPCC change reproduced by 3 products")],
              fontsize=8, frameon=False, ncol=2, loc="upper right")
    ax.set_ylim(0, 38)
    ax.set_title("(c) Ecological zones used for greenhouse-gas inventories", loc="left", fontsize=10.5, color=INK)
    _clean(ax)
    _save(fig, "fig9_map_age")


def _level1_lut():
    import p05c_fao_levels as P
    from agrometeorologiapy.en.climate_classification import _HOLDRIDGE_HEXAGONS
    rows = ["Tropical", "Subtropical", "Warm temperate", "Cool temperate", "Boreal", "Subpolar", "Polar"]
    groups = ["rain/wet", "moist", "dry", "shrubland", "desert"]
    tcode = dict(zip(rows, [7, 6, 5, 4, 3, 2, 1]))

    def place(name):
        row = next(r for r in rows if name.startswith(r))
        rest = name[len(row):]
        g = (0 if "rain/wet" in rest else 1 if "moist" in rest else
             4 if "desert" in rest or row == "Polar" else 3 if "shrubland" in rest else 2)
        return rows.index(row), g, tcode[row]
    lut_cls = np.zeros(40, int)                    # hexagon → level I index (row * 5 + group), -1 none
    rep = {}
    for i in [1] + list(_HOLDRIDGE_HEXAGONS):
        r, g, t = place(P.level1(i))
        lut_cls[i] = r * 5 + g
        rep.setdefault(r * 5 + g, i * 100 + t * 10)  # representative zone code for the colour
    return lut_cls, rep, rows, groups


def figS_fao_ipcc_maps():
    """FAO level I (Audebert et al. 2024) in 1991–2020, its change since 1961–1990 (thermal / hydric), and the
    change of the IPCC climate zone at the points."""
    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Patch
    (z0, ext), (z1, _) = G.zones(G.REF), G.zones(G.MAIN)
    lut, rep, rows, groups = _level1_lut()
    ok = (z0 > 0) & (z1 > 0)
    c0, c1 = lut[np.clip(z0 // 100, 0, 39)], lut[np.clip(z1 // 100, 0, 39)]
    fig = plt.figure(figsize=(7.2, 5.0))
    # a level I map
    ax = fig.add_axes([0.0, 0.22, 0.33, 0.72])
    codes = np.zeros(z1.shape, int)
    for k, code in rep.items():
        codes[(c1 == k) & (z1 > 0)] = code
    codes[z1 == 0] = 0
    cp, pext = M.warp(codes, ext)
    ax.imshow(G.zone_rgb(cp), extent=pext, interpolation="nearest")
    _bare(ax, _latam_box(), fs=7)
    ax.set_title("(a) FAO level I, 1991–2020", loc="left", fontsize=10.5, color=INK)
    lg = fig.add_axes([0.05, 0.03, 0.2, 0.17])
    grid = np.zeros((7, 5), int)
    for r in range(7):
        for g in range(5):
            grid[r, g] = rep.get(r * 5 + g, 0)
    gr = G.zone_rgb(grid)
    gr[grid == 0] = 1
    lg.imshow(gr, aspect="auto")
    lg.set_xticks(range(5), groups, fontsize=7, rotation=40, ha="right")
    lg.set_yticks(range(7), rows, fontsize=7)
    lg.yaxis.tick_right()
    for s in lg.spines.values():
        s.set_visible(False)
    # b level I change
    ax = fig.add_axes([0.335, 0.22, 0.33, 0.72])
    ch = np.where(~ok, -1, np.where(c0 == c1, 0, np.where(c0 // 5 != c1 // 5, 1, 2)))
    chp, pext = M.warp(np.ma.masked_less(ch, 0), ext)
    ax.imshow(chp, extent=pext, cmap=ListedColormap(["#ececec", THERMAL, HYDRIC]),
              vmin=-0.5, vmax=2.5, interpolation="nearest")
    _bare(ax, _latam_box(), fs=7, ylabels=False)
    f = R.read_csv("p05c_fao_levels_latam.csv").set_index("GID_0").loc["LATAM"]
    ax.set_title(f"(b) FAO level I changed ({f.level1_pct:.1f}%)", loc="left", fontsize=10.5, color=INK)
    ax.legend(handles=[Patch(color=THERMAL, label=f"temperature class ({f.level1_thermal_pct:.1f}%)"),
                       Patch(color=HYDRIC, label=f"same temperature class ({f.level1_pct - f.level1_thermal_pct:.1f}%)")],
              loc="upper center", bbox_to_anchor=(0.5, -0.07), fontsize=8, frameon=False)
    # c IPCC climate zones at the points
    ax = fig.add_axes([0.67, 0.22, 0.33, 0.72])
    p = R.read_csv("p05d_ipcc_points.csv")
    grp = np.array([0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4])
    z0p, z1p = p.z1961_pm.to_numpy(), p.z1991_pm.to_numpy()
    th = (z0p != z1p) & (grp[z0p] != grp[z1p])
    hy = (z0p != z1p) & ~th
    ax.scatter(*M.xy(p.lon[~(th | hy)], p.lat[~(th | hy)]), s=0.4, color="#cfcfcf", lw=0)
    ax.scatter(*M.xy(p.lon[hy], p.lat[hy]), s=2.5, color=HYDRIC, lw=0)
    ax.scatter(*M.xy(p.lon[th], p.lat[th]), s=2.5, color=THERMAL, lw=0)
    _bare(ax, _latam_box(), fs=7, ylabels=False)
    c = R.read_csv("p05d_ipcc_change.csv")
    c = c[(c.pet == "pm") & (c.GID_0 == "LATAM")].iloc[0]
    ax.set_title(f"(c) IPCC climate zone changed ({c.changed_pct:.1f}%)", loc="left", fontsize=10.5, color=INK)
    ax.legend(handles=[Patch(color=THERMAL, label=f"temperature group ({c.thermal_pct:.1f}%)"),
                       Patch(color=HYDRIC, label=f"moisture class ({c.hydric_pct:.1f}%)"),
                       Patch(color="#cfcfcf", label="unchanged (10 000 weighted points)")],
              loc="upper center", bbox_to_anchor=(0.5, -0.07), fontsize=8, frameon=False)
    _save(fig, "figS_fao_ipcc_maps")


FIGS = {"fig9_map_age": fig9_map_age, "figS_fao_ipcc_maps": figS_fao_ipcc_maps,
        "fig1_zones": fig1_zones, "fig2_holdridge": fig2_holdridge, "fig2_axes": fig2_axes, "fig3_validation": fig3_validation, "fig4_change": fig4_change,
        "fig5_belts": fig5_belts, "fig6_trends": fig6_trends, "fig7_moving_normals": fig7_moving_normals,
        "fig8_attribution_consistency": fig8_attribution_consistency, "figS_mc_limits": figS_mc_limits}

if __name__ == "__main__":
    names = sys.argv[1:] or list(FIGS)
    for n in names:
        FIGS[n]()
