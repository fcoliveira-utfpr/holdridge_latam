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
import release as R  # noqa: E402

OUT = Path(__file__).resolve().parent / "manuscript"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update(F.plt.rcParams)
INK, MUTED, GRID = "#222222", "#6b6b6b", "#dddddd"
ATTR = [("share_thermal_only_%", "temperature only", "#d6452b"),
        ("share_hydric_only_%", "precipitation only", "#2a8fa0"),
        ("share_both_%", "both", "#8a5a9e"),
        ("share_neither_%", "only the combination", "#a8a8a8")]
PRODUCTS = {"terraclimate": "TerraClimate", "cru": "CRU TS", "era5land": "ERA5-Land", "gpcc": "GPCC P, CRU T"}
MIN_PTS = 100


def _save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"  → figuras/manuscript/{name}.png", flush=True)


def _clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=INK, labelsize=8)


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
                      for g, n, c in zip(a.GID_0, a.points, a["full_changed_%"])], fontsize=7)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of the changed area (%)", fontsize=8)
    ax.set_title("a  Attribution of the change", loc="left", fontsize=9, color=INK)
    ax.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.1), ncol=2)
    _clean(ax)
    ax.text(0, -0.24, f"Hatched: fewer than {MIN_PTS} points. In brackets: points and changed share.",
            transform=ax.transAxes, fontsize=6.5, color=MUTED, va="top")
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
        ax.text(v + 1.5, yi, f"{v:.0f}", va="center", fontsize=7, color=INK)
    ax.set_yticks(yy, [lab[p] for p in rows.index], fontsize=7)
    ax.set_xlim(0, 100)
    ax.set_xlabel("TerraClimate change reproduced (%)", fontsize=8)
    ax.set_title("b  Consistency with other products", loc="left", fontsize=9, color=INK)
    _clean(ax)
    # c: changed share per product
    ax = fig.add_subplot(gs[1, 1])
    pr = pr.set_index("product").loc[list(PRODUCTS)]
    yy = np.arange(len(pr))[::-1]
    ax.barh(yy, pr.changed_pct, color="#7f7f7f", height=0.6)
    for yi, v in zip(yy, pr.changed_pct):
        ax.text(v + 0.3, yi, f"{v:.1f}", va="center", fontsize=7, color=INK)
    ax.set_yticks(yy, [PRODUCTS[p] for p in pr.index], fontsize=7)
    ax.set_xlim(0, 18)
    ax.set_xlabel("Area that changed zone (%)", fontsize=8)
    ax.set_title("c  Change by product", loc="left", fontsize=9, color=INK)
    _clean(ax)
    _save(fig, "fig8_attribution_consistency")


# ======================================================================================================
SAVANNA = (7, 8, 9, 10)                       # RESOLVE tropical/temperate grasslands, savannas, shrublands; flooded
EXCL = [("warmer", "#d6452b"), ("colder", "#2b6fd6"), ("drier", "#c08a2d"), ("wetter", "#2a9d8f"),
        ("region ↔ belt label", "#6f6f6f")]


def _bare(ax, ext):
    G._frame(ax, ext)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("")
    ax.set_ylabel("")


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
    ax.imshow(G.zone_rgb(z), extent=ext, interpolation="nearest")
    xs = np.linspace(ext[0], ext[1], z.shape[1])
    ys = np.linspace(ext[3], ext[2], z.shape[0])
    plt.rcParams["hatch.linewidth"] = 0.35
    ax.contourf(xs, ys, np.ma.masked_where(~sav, np.ones(z.shape)), levels=[0.5, 1.5], colors="none",
                hatches=["/////"])
    ax.contour(xs, ys, sav.astype(float), levels=[0.5], colors="#3a3a3a", linewidths=0.3)
    _bare(ax, ext)
    A._matrix_legend(fig, [0.74, 0.5, 0.17, 0.36], "en")
    fig.text(0.70, 0.36, f"Hatched: savanna, grassland and\nshrubland biomes (RESOLVE 7–10),\n"
             f"{s.iloc[0]:.1f}% of the area; {s.iloc[1]:.1f}% is a\nzone named forest inside them.",
             fontsize=7, color=MUTED, va="top")
    _save(fig, "fig1_zones")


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
    ax.set_yticks(y, lab, fontsize=7)
    ax.set_xlim(20, 100)
    ax.set_xlabel("Quantity agreement (%)", fontsize=8)
    ax.scatter([], [], s=30, color="#1b64be", label="this map")
    ax.scatter([], [], s=14, color="#9e9e9e", label="null maps")
    ax.legend(fontsize=6, frameon=False, loc="upper left", bbox_to_anchor=(0.0, -0.22), ncol=2)
    ax.set_title("a  National life-zone maps", loc="left", fontsize=9, color=INK)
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
    ax.set_yticks(yv, [l for _, l in vars_], fontsize=7)
    ax.set_xlim(0, 0.85)
    ax.set_xlabel("Cross-validated R² (ranks)", fontsize=8)
    ax.legend(fontsize=5.5, frameon=False, loc="upper left", bbox_to_anchor=(0.0, -0.22), ncol=3)
    ax.set_title("b  Vegetation structure", loc="left", fontsize=9, color=INK)
    _clean(ax)
    # c
    ax = fig.add_subplot(gs[:, 1])
    im = ax.imshow(p, extent=ext, cmap=F.BLUE, vmin=0, vmax=1, interpolation="nearest")
    _bare(ax, ext)
    cb = plt.colorbar(im, ax=ax, shrink=0.5, pad=0.02, orientation="horizontal")
    cb.set_label("Probability of keeping the zone", fontsize=7)
    cb.outline.set_visible(False)
    lat = np.linspace(ext[3], ext[2], p.shape[0])[:, None] * np.ones(p.shape)
    wa = np.cos(np.deg2rad(lat))[~np.ma.getmaskarray(p)]
    pv = p.compressed()
    ax.set_title(f"c  Station error: mean {np.average(pv, weights=wa):.2f};\n"
                 f"{100 * np.average(pv < 0.5, weights=wa):.1f}% of the area below 0.5", loc="left", fontsize=9,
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
    ax.imshow(cc, extent=ext, cmap=ListedColormap(cols), vmin=-0.5, vmax=5.5, interpolation="nearest")
    k = pts[pts.consistent]
    ax.scatter(k.lon, k.lat, s=0.6, color="#111111", lw=0, zorder=3)
    _bare(ax, ext)
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    hd = [Patch(color=col, label=l) for l, col in EXCL]
    hd.append(Line2D([], [], marker="o", ls="", ms=2, color="#111111", label="consistent in 3 products"))
    ax.legend(handles=hd, loc="lower left", fontsize=6.5, frameon=False)
    lat = np.linspace(ext[3], ext[2], c.shape[0])[:, None] * np.ones(c.shape)
    wa = np.cos(np.deg2rad(lat))[~np.ma.getmaskarray(c)]
    pct = 100 * np.average(c.compressed() > 0, weights=wa)
    ax.set_title(f"a  Change 1961–1990 → 1991–2020 ({pct:.1f}% of the area)", loc="left", fontsize=9, color=INK)
    bx = fig.add_axes([0.7, 0.08, 0.28, 0.86])
    y = np.arange(len(tab))
    left = np.zeros(len(tab))
    for j, (l, col) in enumerate(EXCL):
        v = tab.get(j, pd.Series(0, index=tab.index)).to_numpy()
        bx.barh(y, v, left=left, color=col, height=0.72)
        left += v
    for yi, gid in zip(y, tab.index):
        if gid in cons:
            bx.scatter(tab.tot[gid] * cons[gid], yi, marker="|", s=60, color="#111111", zorder=3)
    bx.set_yticks(y, area.loc[tab.index, "COUNTRY"], fontsize=6.5)
    bx.set_xlabel("Area that changed (%)", fontsize=8)
    bx.set_title("b  By country", loc="left", fontsize=9, color=INK)
    _clean(bx)
    bx.text(0, -0.1, "| consistent share (countries ≥ 100 points)", transform=bx.transAxes, fontsize=6,
            color=MUTED, va="top")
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
            ax.text(i, -240, f"n={int(ss.loc[l, 'blocks'])}", ha="center", fontsize=5.5, color=MUTED)
        ee = e[e.system == sy]
        for _, rr in ee.iterrows():
            ax.axhline(rr.expected_shift_m, color=pal.get(rr["product"], MUTED), lw=0.8, ls="--")
        ax.axhline(0, color=GRID, lw=0.8)
        ab = {"basal": "B", "premontane": "P", "lower montane": "LM", "montane": "M", "subalpine": "SA",
              "alpine": "A", "nival": "N"}
        ax.set_xticks(range(len(lims)), ["|".join(ab[x] for x in l.split("|")) for l in lims], fontsize=7)
        ax.set_ylim(-250, 350)
        ax.set_ylabel("Rise of the limit (m)", fontsize=8)
        ax.set_title(f"{'ab'[r]}  {lab}", loc="left", fontsize=9, color=INK)
        _clean(ax)
        if r == 0:
            from matplotlib.lines import Line2D
            ax.legend(handles=[Line2D([], [], color=pal[p], ls="--", lw=0.8, label=f"expected, {PRODUCTS[p]}")
                               for p in ("cru", "terraclimate", "era5land")],
                      fontsize=5.5, frameon=False, loc="lower right", ncol=1)
    ax = fig.add_subplot(gs[:, 1])
    from matplotlib.colors import LogNorm
    im = ax.imshow(np.ma.masked_invalid(np.abs(v.filled(np.nan))), extent=ext, cmap=F.ORANGE,
                   norm=LogNorm(0.1, 100), interpolation="nearest")
    _bare(ax, ext)
    cb = plt.colorbar(im, ax=ax, shrink=0.8, pad=0.02, orientation="horizontal", ticks=[0.1, 1, 10, 100])
    cb.ax.set_xticklabels(["0.1", "1", "10", "100"], fontsize=7)
    cb.set_label("Climate velocity of thermal BT (km per decade)", fontsize=7)
    cb.outline.set_visible(False)
    ax.set_title("c  Climate velocity", loc="left", fontsize=9, color=INK)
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
            im = ax.imshow(sl, extent=ext, cmap=cmap, norm=TwoSlopeNorm(0, -lim, lim), interpolation="nearest")
            ns = np.ma.masked_where(sig.filled(1) > 0.5, np.ones(sig.shape))
            ax.contourf(np.linspace(ext[0], ext[1], sig.shape[1]), np.linspace(ext[3], ext[2], sig.shape[0]), ns,
                        levels=[0.5, 1.5], colors="none", hatches=["////"])
            _bare(ax, ext)
            ax.set_title(f"{'abcd'[2 * r + c]}  {prod}: {title}", loc="left", fontsize=8.5, color=INK)
            if c == 1:
                cb = plt.colorbar(im, ax=axs[r, :], shrink=0.7, pad=0.02)
                cb.set_label(unit, fontsize=8)
                cb.outline.set_visible(False)
    fig.text(0.5, -0.01, "Sen slope 1981–2024 at 0.1°; hatched: not significant (Mann-Kendall with Hamed-Rao "
             "correction, Benjamini-Hochberg q = 0.10).", ha="center", fontsize=6.5, color=MUTED)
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
    ax.set_xlabel("Last year of the 30-year window", fontsize=8)
    ax.set_ylabel("Area in another class than\nthe product's 1961–1990 (%)", fontsize=8)
    ax.legend(fontsize=6, frameon=False, ncol=2, loc="upper center")
    ax.set_ylim(0, 18)
    ax.set_title("a  Moving normals, each product against its own 1961–1990", loc="left", fontsize=9, color=INK)
    _clean(ax)
    ax = fig.add_subplot(gs[1, 0])
    ax.plot(nz.end_year, nz.differ_pct, color=INK, lw=1.4, label="any")
    ax.plot(nz.end_year, nz.thermal_differ_pct, color="#d6452b", lw=1, label="thermal")
    ax.plot(nz.end_year, nz.humidity_differ_pct, color="#2a9d8f", lw=1, label="humidity")
    ax.set_xlabel("Last year of the window", fontsize=8)
    ax.set_ylabel("CRU TS ≠ TerraClimate (%)", fontsize=8)
    ax.legend(fontsize=6, frameon=False)
    ax.set_title("b  Difference between products", loc="left", fontsize=9, color=INK)
    _clean(ax)
    ax = fig.add_subplot(gs[1, 1])
    cats = [("changed_pct", "any", INK), ("warmer_pct", "warmer", "#d6452b"), ("drier_pct", "drier", "#c08a2d"),
            ("wetter_pct", "wetter", "#2a9d8f")]
    early = v[v.end_year_1 <= 1990]
    last = v[v.end_year_1 == 2020].iloc[0]
    for i, (col, lab, c) in enumerate(cats):
        ax.plot([i, i], [early[col].min(), early[col].max()], color=c, lw=5, alpha=0.35, solid_capstyle="butt")
        ax.scatter(i, last[col], color=c, s=26, zorder=3)
    ax.set_xticks(range(len(cats)), [l for _, l, _ in cats], fontsize=7)
    ax.set_ylabel("Change between windows\n30 years apart (%)", fontsize=8)
    ax.set_title("c  CRU TS: before 1990 vs 1990→2020", loc="left", fontsize=9, color=INK)
    ax.set_ylim(0, 15)
    ax.text(0.98, 0.98, "bars: all pairs ending ≤ 1990\ndots: 1961–1990 → 1991–2020", transform=ax.transAxes,
            fontsize=6, color=MUTED, va="top", ha="right")
    _clean(ax)
    _save(fig, "fig7_moving_normals")


def figS_mc_limits():
    """Item 22 (S6): the low-probability lines over the Chaco follow class limits, not the random-field generator."""
    import rasterio
    from rasterio.windows import from_bounds
    from p02_normals import monthly_normal_name
    b = (-66, -32, -48, -12)

    def rd(name, band=1, f=8):
        with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(name)) as src:
            w = from_bounds(*b, src.transform)
            a = src.read(band, window=w, out_shape=(int(w.height // f), int(w.width // f))).astype("float32")
            sc = float(src.tags().get(R.SCALE_TAG, 1))
            nd = src.nodata
            if nd is not None and not np.isnan(nd):
                a[a == nd] = np.nan
            return a * sc
    p = rd("v09_map_prob_latam.tif", 1, 2)       # the MC map is already at 1/4
    P = sum(rd(monthly_normal_name("pr", k)) for k in range(1, 13))
    bt = np.mean([np.clip(rd(monthly_normal_name("tas", k)), 0, 30) for k in range(1, 13)], 0)
    lr = np.log2(58.93 * bt / P)
    d = np.abs(lr - np.round(lr))                    # distance of log₂ R to the nearest province limit
    z = rd("holdridge_latam_1991_2020.tif", 1, 8)
    ext = (b[0], b[2], b[1], b[3])
    from scipy.ndimage import zoom
    dz = zoom(d, (p.shape[0] / d.shape[0], p.shape[1] / d.shape[1]), order=1)
    ok = np.isfinite(p) & np.isfinite(dz)
    from scipy.stats import spearmanr
    rho = spearmanr(p[ok], dz[ok]).statistic
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 3.2), layout="constrained")
    for ax, a, cm, t in zip(axs, [p, d, None], [F.BLUE, "magma_r", None],
                            ["a  Probability of keeping\nthe zone",
                             f"b  Distance of log₂ R to a humidity\nlimit (light = near; ρ with a = {rho:.2f})",
                             "c  Zones 1991–2020"]):
        if cm is None:
            ax.imshow(G.zone_rgb(np.nan_to_num(z).astype(int)), extent=ext, interpolation="nearest")
        else:
            ax.imshow(a, extent=ext, cmap=cm, interpolation="nearest")
        G._frame(ax, ext)
        ax.set_title(t, loc="left", fontsize=8, color=INK)
    _save(fig, "figS_mc_limits")


THERMAL, HYDRIC = "#d6452b", "#2a8fa0"


def _window_curve(ax, a, iso, axis, mode, rule, color, label, ls="-", dy=0.0):
    s = a[(a.iso3 == iso) & (a.axis == axis) & (a["mode"] == mode) & (a.rule == rule)].sort_values("end_year")
    ax.fill_between(s.end_year, s.ci_low, s.ci_high, color=color, alpha=0.15, lw=0)
    ax.plot(s.end_year, s.agreement, color=color, lw=1.5, ls=ls)
    y = s.agreement.iloc[-1]
    ax.text(s.end_year.iloc[-1] + 1.5, y + dy, label, fontsize=6.5, color=INK, va="center")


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
    ax.text(1970, 92.5, "map data\n1950–1990", fontsize=6, color=MUTED, ha="center", va="top")
    _window_curve(ax, a, "BRA", "humidity", "P", "frost", HYDRIC, "humidity\n(P only)")
    _window_curve(ax, a, "BRA", "thermal", "both", "frost", THERMAL, "thermal", dy=1.2)
    _window_curve(ax, a, "BRA", "zone", "both", "frost", INK, "zone", ls="--", dy=-1.2)
    _offset_curve(ax, off, an, "BRA", "thermal", "frost", THERMAL, yrs)
    ax.text(1932, 71, "dotted: present map shifted uniformly\nby the window's mean temperature anomaly",
            fontsize=5.8, color=MUTED, va="bottom")
    ax.set_ylim(70, 93)
    ax.set_xlim(1928, 2040)
    ax.set_xticks([1930, 1960, 1990, 2020])
    ax.set_ylabel("Quantity agreement with\nthe national map (%)", fontsize=8)
    ax.set_xlabel("Last year of the 30-year window", fontsize=8)
    ax.set_title("a  Brazil (Tres et al., 2020)", loc="left", fontsize=9, color=INK)
    _clean(ax)
    # b  Argentina
    ax = fig.add_subplot(gs[0, 1])
    ax.axvspan(1921, 1961, color=HYDRIC, alpha=0.10, lw=0)
    ax.axvspan(1986, 2000, color=THERMAL, alpha=0.10, lw=0)
    ax.text(1941, 98.5, "map P\n1921–1961", fontsize=6, color=MUTED, ha="center", va="top")
    ax.text(1993, 98.5, "map T\n1986–2000", fontsize=6, color=MUTED, ha="center", va="top")
    _window_curve(ax, a, "ARG", "belt", "T", "critline", THERMAL, "belt\n(T only)")
    _window_curve(ax, a, "ARG", "humidity", "P", "frost", HYDRIC, "humidity\n(P only)")
    _window_curve(ax, a, "ARG", "region", "T", "critline", THERMAL, "region\n(T only)", ls="--")
    _offset_curve(ax, off, an, "ARG", "belt", "critline", THERMAL, yrs)
    _offset_curve(ax, off, an, "ARG", "region", "critline", THERMAL, yrs)
    ax.set_ylim(70, 99)
    ax.set_xlim(1918, 2040)
    ax.set_xticks([1930, 1960, 1990, 2020])
    ax.set_xlabel("Last year of the 30-year window", fontsize=8)
    ax.set_title("b  Argentina (Derguy et al., 2019)", loc="left", fontsize=9, color=INK)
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
                  fontsize=7, rotation=30, ha="right")
    ax.set_ylabel("Area that changed class,\n1961–1990 → 1991–2020 (%)", fontsize=8)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=THERMAL, label="thermal (temperature class)"),
                       Patch(color=HYDRIC, label="hydric (same temperature class)"),
                       Patch(facecolor="#bbbbbb", label="left: FAO level I (whole map)"),
                       Patch(facecolor="#bbbbbb", hatch="////", edgecolor="white",
                             label="right: IPCC climate zone (points, 95% CI)"),
                       plt.Line2D([], [], marker="D", ms=3.5, color=INK, mec="white", lw=0,
                                  label="IPCC change reproduced by 3 products")],
              fontsize=6.5, frameon=False, ncol=2, loc="upper right")
    ax.set_title("c  Ecological zones used for greenhouse-gas inventories", loc="left", fontsize=9, color=INK)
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
    rgb = G.zone_rgb(codes)
    rgb[z1 == 0] = 1
    ax.imshow(rgb, extent=ext, interpolation="nearest")
    _bare(ax, ext)
    ax.set_title("a  FAO level I, 1991–2020", loc="left", fontsize=9, color=INK)
    lg = fig.add_axes([0.05, 0.03, 0.2, 0.17])
    grid = np.zeros((7, 5), int)
    for r in range(7):
        for g in range(5):
            grid[r, g] = rep.get(r * 5 + g, 0)
    gr = G.zone_rgb(grid)
    gr[grid == 0] = 1
    lg.imshow(gr, aspect="auto")
    lg.set_xticks(range(5), groups, fontsize=5.5, rotation=40, ha="right")
    lg.set_yticks(range(7), rows, fontsize=5.5)
    lg.yaxis.tick_right()
    for s in lg.spines.values():
        s.set_visible(False)
    # b level I change
    ax = fig.add_axes([0.335, 0.22, 0.33, 0.72])
    ch = np.where(~ok, -1, np.where(c0 == c1, 0, np.where(c0 // 5 != c1 // 5, 1, 2)))
    ax.imshow(np.ma.masked_less(ch, 0), extent=ext, cmap=ListedColormap(["#ececec", THERMAL, HYDRIC]),
              vmin=-0.5, vmax=2.5, interpolation="nearest")
    _bare(ax, ext)
    f = R.read_csv("p05c_fao_levels_latam.csv").set_index("GID_0").loc["LATAM"]
    ax.set_title(f"b  FAO level I changed ({f.level1_pct:.1f}%)", loc="left", fontsize=9, color=INK)
    ax.legend(handles=[Patch(color=THERMAL, label=f"temperature class ({f.level1_thermal_pct:.1f}%)"),
                       Patch(color=HYDRIC, label=f"same temperature class ({f.level1_pct - f.level1_thermal_pct:.1f}%)")],
              loc="upper center", bbox_to_anchor=(0.5, -0.01), fontsize=6.5, frameon=False)
    # c IPCC climate zones at the points
    ax = fig.add_axes([0.67, 0.22, 0.33, 0.72])
    p = R.read_csv("p05d_ipcc_points.csv")
    grp = np.array([0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4])
    z0p, z1p = p.z1961_pm.to_numpy(), p.z1991_pm.to_numpy()
    th = (z0p != z1p) & (grp[z0p] != grp[z1p])
    hy = (z0p != z1p) & ~th
    ax.scatter(p.lon[~(th | hy)], p.lat[~(th | hy)], s=0.4, color="#cfcfcf", lw=0)
    ax.scatter(p.lon[hy], p.lat[hy], s=2.5, color=HYDRIC, lw=0)
    ax.scatter(p.lon[th], p.lat[th], s=2.5, color=THERMAL, lw=0)
    _bare(ax, ext)
    c = R.read_csv("p05d_ipcc_change.csv")
    c = c[(c.pet == "pm") & (c.GID_0 == "LATAM")].iloc[0]
    ax.set_title(f"c  IPCC climate zone changed ({c.changed_pct:.1f}%)", loc="left", fontsize=9, color=INK)
    ax.legend(handles=[Patch(color=THERMAL, label=f"temperature group ({c.thermal_pct:.1f}%)"),
                       Patch(color=HYDRIC, label=f"moisture class ({c.hydric_pct:.1f}%)"),
                       Patch(color="#cfcfcf", label="unchanged (10 000 weighted points)")],
              loc="upper center", bbox_to_anchor=(0.5, -0.01), fontsize=6.5, frameon=False)
    _save(fig, "figS_fao_ipcc_maps")


FIGS = {"fig9_map_age": fig9_map_age, "figS_fao_ipcc_maps": figS_fao_ipcc_maps,
        "fig1_zones": fig1_zones, "fig3_validation": fig3_validation, "fig4_change": fig4_change,
        "fig5_belts": fig5_belts, "fig6_trends": fig6_trends, "fig7_moving_normals": fig7_moving_normals,
        "fig8_attribution_consistency": fig8_attribution_consistency, "figS_mc_limits": figS_mc_limits}

if __name__ == "__main__":
    names = sys.argv[1:] or list(FIGS)
    for n in names:
        FIGS[n]()
