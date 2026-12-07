# -*- coding: utf-8 -*-
"""Exploratory figures: a first look at the data we already have (not the paper figures).

Everything is read from the GitHub Release via /vsicurl/ at reduced resolution (the COG overviews, 1/8 =
~7 km), so memory use is small. The reduced LatAm layers are read once and cached in
dados_brutos/_cache_figures/ (~40 MB, not in git); delete the cache to rebuild it.
Each figure is drawn only if its input data exist; re-running overwrites the PNGs.

Output: figuras/exploratory/*.png

Usage: .venv/bin/python figuras/f01_exploratory.py [name ...]   (no name = every available figure)
"""
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault("HOLDRIDGE_DOMINIO", "LATAM")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "processamento"))

import geopandas as gpd  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import rasterio  # noqa: E402
from matplotlib.colors import (BoundaryNorm, LinearSegmentedColormap, ListedColormap, LogNorm,  # noqa: E402
                               TwoSlopeNorm)

import config as C  # noqa: E402
import release as R  # noqa: E402

OUT = Path(__file__).resolve().parent / "exploratory"
OUT.mkdir(parents=True, exist_ok=True)
CACHE = C.BRUTOS / "_cache_figures"
DATA = C.RAIZ / "dados"
REDUCTION = 8                 # read the 1/8 overview of the LatAm layers (~7 km)

# --- colours (sequential = one hue light→dark; diverging = two poles + grey midpoint) -----------------
BLUE = LinearSegmentedColormap.from_list("blue", ["#eef5fd", "#9dc8f7", "#338ced", "#1b64be", "#0e3d7e"])
ORANGE = LinearSegmentedColormap.from_list("orange", ["#fdf0e8", "#f9c4a5", "#f47230", "#b8461a", "#6e2810"])
GREY = LinearSegmentedColormap.from_list("grey", ["#f4f4f4", "#b5b5b5", "#6f6f6f", "#2e2e2e"])
DIVERG = LinearSegmentedColormap.from_list("red_blue", ["#a8282a", "#ec4647", "#f6b4b4", "#efefef",
                                                        "#9dc8f7", "#257de0", "#0e3d7e"])
TXT, TXT2 = "#191919", "#666666"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#b5b5b5", "axes.labelcolor": TXT2,
                     "xtick.color": TXT2, "ytick.color": TXT2, "axes.titlesize": 10,
                     "axes.titlecolor": TXT, "figure.dpi": 110, "savefig.dpi": 160,
                     "savefig.bbox": "tight"})

MONTHS = list("JFMAMJJASOND")
# altitudinal belts in elevation order (library code → name)
BELTS = [(0, "basal"), (6, "premontane"), (5, "lower montane"), (4, "montane"), (3, "subalpine"),
         (2, "alpine"), (1, "nival")]


def _save(fig, name):
    fig.savefig(OUT / f"{name}.png")
    plt.close(fig)
    print(f"  → figuras/exploratory/{name}.png", flush=True)


def _available(*names):
    missing = [n for n in names if not R.existe(n)]
    if missing:
        print(f"  (skipped: missing {', '.join(missing[:3])}{'…' if len(missing) > 3 else ''})")
    return not missing


def _monthly(var):
    return [C.nome_normal(var).replace(".tif", f"_m{m:02d}.tif") for m in range(1, 13)]


def read_reduced(name, band=1, f=REDUCTION):
    """Read one band of a Release asset at 1/f resolution (from the overviews), masked. Returns (array, extent)."""
    for attempt in range(4):
        try:
            with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(name)) as s:
                d = s.read(band, out_shape=(s.height // f, s.width // f), masked=True)
                scale = float(s.tags().get("escala", 1))
                b = s.bounds
            break
        except rasterio.errors.RasterioIOError:
            time.sleep(5 * (attempt + 1))
    else:
        raise RuntimeError(f"could not read {name}")
    d = d.astype("float32") * scale if scale != 1 else d
    return d, (b.left, b.right, b.bottom, b.top)


def latam_base():
    """Reduced LatAm layers (cached): land mask, elevation, annual T and P, monthly zonal means (1° lat)."""
    cache = CACHE / f"latam_base_f{REDUCTION}.npz"
    if cache.exists():
        z = np.load(cache)
        return {k: z[k] for k in z.files}
    CACHE.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    names = ["limites_latam.tif", "dem_latam.tif", *_monthly("tas"), *_monthly("pr")]
    bands = {"limites_latam.tif": 2}
    with ThreadPoolExecutor(3) as ex:
        layers = dict(zip(names, ex.map(lambda n: read_reduced(n, bands.get(n, 1)), names)))
    print(f"  read {len(names)} reduced layers in {time.time() - t0:.0f} s", flush=True)
    land_m, ext = layers["limites_latam.tif"]
    land = land_m.filled(0) > 0

    def arr(name):
        a = layers[name][0]
        return np.where(land & ~np.ma.getmaskarray(a), a.filled(np.nan), np.nan).astype("float32")

    T = np.stack([arr(n) for n in _monthly("tas")])
    P = np.stack([arr(n) for n in _monthly("pr")])
    lat = np.linspace(ext[3], ext[2], land.shape[0], endpoint=False) - (ext[3] - ext[2]) / land.shape[0] / 2
    bins = np.floor(lat).astype(int)
    lat_bins = np.arange(bins.max(), bins.min() - 1, -1)
    zonal = {}
    for k, X in (("T", T), ("P", P)):
        Z = np.full((len(lat_bins), 12), np.nan, "float32")
        for i, b in enumerate(lat_bins):
            sel = X[:, bins == b, :]
            if np.isfinite(sel).any():
                Z[i] = np.nanmean(sel.reshape(12, -1), 1)
        zonal[k] = Z
    out = dict(land=land, ext=np.array(ext), lat=lat.astype("float32"), dem=arr("dem_latam.tif"),
               T=np.nanmean(T, 0), P=np.sum(P, 0), T_zonal=zonal["T"], P_zonal=zonal["P"], lat_bins=lat_bins,
               id_adm1=land_m.filled(0).astype("uint16"))
    np.savez_compressed(cache, **out)
    return out


def borders(dom, ax, level="country", colour="#4a4a4a", lw=None):
    lw = lw or (0.4 if dom == "cri" else 0.2)
    g = gpd.read_file(DATA / f"adm1_{dom}.geojson")
    if level == "country":
        g = g.dissolve("GID_0")
    g.boundary.plot(ax=ax, color=colour, lw=lw)


def _map(ax, d, ext, cmap, norm=None, label="", dom="latam", level="country", **kw):
    im = ax.imshow(d, extent=ext, cmap=cmap, norm=norm, interpolation="nearest", **kw)
    borders(dom, ax, level)
    ax.set_xlim(ext[0], ext[1])
    ax.set_ylim(ext[2], ext[3])
    ax.set_aspect(1 / np.cos(np.deg2rad((ext[2] + ext[3]) / 2)) if dom == "cri" else "equal")
    ax.tick_params(labelsize=7)
    ax.set_xlabel("")
    ax.set_ylabel("")
    cb = plt.colorbar(im, ax=ax, shrink=0.8, pad=0.03)
    cb.set_label(label, color=TXT2)
    cb.outline.set_visible(False)
    return im


# ======================================================================================================
# Latin America: input data
# ======================================================================================================
LATAM_INPUTS = ("dem_latam.tif", "limites_latam.tif", *_monthly("tas"), *_monthly("pr"))


def latam_inputs():
    """Elevation, mean annual temperature and annual precipitation (1991–2020 normal)."""
    if not _available(*LATAM_INPUTS):
        return
    b = latam_base()
    ext = tuple(b["ext"])
    fig, axs = plt.subplots(1, 3, figsize=(17, 6.2), layout="constrained")
    _map(axs[0], b["dem"], ext, GREY, label="elevation (m)", vmin=0, vmax=5000)
    axs[0].set_title("Elevation (Copernicus GLO-90, pixel mean)")
    _map(axs[1], b["T"], ext, ORANGE, label="°C", vmin=-5, vmax=30)
    axs[1].set_title("Mean annual temperature, 1991–2020")
    _map(axs[2], b["P"], ext, BLUE, norm=LogNorm(50, 8000), label="mm/yr (log scale)")
    axs[2].set_title("Annual precipitation, 1991–2020")
    fig.suptitle(f"CHELSA V2.1 · continental Latin America · reduced read (1/{REDUCTION}, ~7 km)",
                 color=TXT2, fontsize=10)
    _save(fig, "latam_inputs")


def latam_heatmaps():
    """Latitude × month heatmaps: temperature, precipitation and its seasonality (% of the annual total)."""
    if not _available(*LATAM_INPUTS):
        return
    b = latam_base()
    T, P, lb = b["T_zonal"], b["P_zonal"], b["lat_bins"]
    Ppct = 100 * P / np.nansum(P, 1, keepdims=True)
    fig, axs = plt.subplots(1, 3, figsize=(15, 8), sharey=True, layout="constrained")
    kw = dict(aspect="auto", interpolation="nearest", extent=(0.5, 12.5, lb[-1], lb[0] + 1))
    top = float(b["ext"][3])
    im = axs[0].imshow(T, cmap=ORANGE, vmin=-5, vmax=30, **kw)
    plt.colorbar(im, ax=axs[0], shrink=0.6).set_label("°C")
    axs[0].set_title("Mean temperature over land")
    im = axs[1].imshow(P, cmap=BLUE, norm=LogNorm(5, 400), **kw)
    plt.colorbar(im, ax=axs[1], shrink=0.6).set_label("mm/month (log)")
    axs[1].set_title("Mean precipitation over land")
    im = axs[2].imshow(Ppct, cmap=DIVERG, norm=TwoSlopeNorm(100 / 12, 0, 25), **kw)
    plt.colorbar(im, ax=axs[2], shrink=0.6).set_label("% of annual total (grey = 8.3% = uniform)")
    axs[2].set_title("Rainfall seasonality")
    for ax in axs:
        ax.set_xticks(range(1, 13), MONTHS)
        ax.axhline(0, color="#4a4a4a", lw=0.5, ls=":")
        for tr in (23.44, -23.44):
            ax.axhline(tr, color="#4a4a4a", lw=0.5, ls="--")
        ax.set_ylim(lb[-1], top)
    axs[0].set_ylabel("latitude (°, 1° bands)  ·  dashed = tropics")
    _save(fig, "latam_heatmap_lat_month")


def latam_lapse_rate():
    """Mean annual temperature vs elevation (hexbin) by latitude band: checks the vertical gradient."""
    if not _available(*LATAM_INPUTS):
        return
    b = latam_base()
    lat = np.broadcast_to(b["lat"][:, None], b["land"].shape)
    ok = np.isfinite(b["dem"]) & np.isfinite(b["T"])
    bands = [(15, 34, "15°N to 33°N"), (-15, 15, "15°S to 15°N"), (-35, -15, "35°S to 15°S"),
             (-57, -35, "57°S to 35°S")]
    fig, axs = plt.subplots(1, 4, figsize=(16, 4.5), sharey=True, sharex=True, layout="constrained")
    for ax, (s, n, title) in zip(axs, bands):
        sel = ok & (lat >= s) & (lat < n)
        x, y = b["dem"][sel], b["T"][sel]
        ax.hexbin(x, y, gridsize=60, cmap=BLUE, bins="log", mincnt=1, extent=(-100, 6000, -15, 32))
        hi = x > 500
        if hi.sum() > 100:
            a, c = np.polyfit(x[hi], y[hi], 1)
            xs = np.array([500, x.max()])
            ax.plot(xs, a * xs + c, color="#ec4647", lw=1.5)
            title += f"\nslope above 500 m: {1000 * a:.2f} °C/km"
        ax.set_title(title, fontsize=9)
        ax.set_xlabel("elevation (m)")
        ax.grid(color="#e6e6e6", lw=0.5)
    axs[0].set_ylabel("mean annual temperature (°C)")
    fig.suptitle(f"Temperature vs elevation · project lapse rate: −{C.LAPSE_RATE:.0f} °C/km "
                 "(red line = least-squares fit)", color=TXT2, fontsize=10)
    _save(fig, "latam_temperature_elevation")


def latam_mask():
    """Land area per country and number of first-level units (what the land mask kept)."""
    if not _available("limites_latam.tif"):
        return
    units = pd.read_csv(DATA / "unidades_latam.csv")
    lim, ext = read_reduced("limites_latam.tif", 2)
    lim = lim.filled(0)
    nr, nc = lim.shape
    edges = np.linspace(ext[3], ext[2], nr + 1)
    dlon = np.deg2rad((ext[1] - ext[0]) / nc)
    row_area = 6371.0 ** 2 * dlon * np.abs(np.diff(np.sin(np.deg2rad(edges))))
    area = np.bincount(lim.ravel(), weights=np.broadcast_to(row_area[:, None], lim.shape).ravel(),
                       minlength=units.id_adm1.max() + 1)
    units["area_km2"] = area[units.id_adm1]
    by_country = (units.groupby("COUNTRY").agg(area=("area_km2", "sum"), n=("id_adm1", "size"))
                  .sort_values("area"))
    fig, ax = plt.subplots(figsize=(8, 7))
    ax.barh(by_country.index, by_country.area / 1e6, color="#257de0", height=0.7)
    for i, (a, n) in enumerate(zip(by_country.area / 1e6, by_country.n)):
        ax.text(a + 0.05, i, f"{a:.2f} M km² · {n} units", va="center", fontsize=7, color=TXT2)
    ax.set_xlabel("land area in the mask (million km²; from the 1/8 overview)")
    ax.set_title(f"Land mask: {len(by_country)} countries, {len(units)} first-level units, "
                 f"{by_country.area.sum() / 1e6:.1f} M km²")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0, by_country.area.max() / 1e6 * 1.35)
    _save(fig, "latam_mask_countries")


# ======================================================================================================
# Costa Rica (proof of concept): life zones
# ======================================================================================================
def cri_zones():
    """Altitudinal belts, humidity (PET ratio), biotemperature, composition per province, Holdridge space."""
    if not _available("holdridge_cri_1991_2020.tif", R.mosaico_ou_tif("holdridge_vars_cri_1991_2020.tif")):
        return
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi("holdridge_cri_1991_2020.tif")) as s:
        belt = s.read(5)
        ext = (s.bounds.left, s.bounds.right, s.bounds.bottom, s.bounds.top)
        land = s.read(1) > 0
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(R.mosaico_ou_tif("holdridge_vars_cri_1991_2020.tif"))) as s:
        v = {d: s.read(i + 1) for i, d in enumerate(s.descriptions)}

    # 1) altitudinal belt (ordinal: basal → nival)
    order = {code: i for i, (code, _) in enumerate(BELTS)}
    present = sorted({order[f] for f in np.unique(belt[land])})
    rank = np.ma.masked_array(np.vectorize(order.get)(np.where(land, belt, 0)), ~land)
    ramp = LinearSegmentedColormap.from_list("b", ["#cce3fd", "#6aabf1", "#2370cd", "#0e3d7e", "#191919"])
    cm = ListedColormap([ramp(i / (len(BELTS) - 1)) for i in range(len(BELTS))])
    norm = BoundaryNorm(np.arange(-0.5, len(BELTS)), cm.N)

    # 2) humidity: log2(PET/P); 0 = PET equals rainfall; negative = wetter
    hum = np.ma.masked_invalid(np.log2(v["razao_ETP"]))
    hum.mask |= ~land
    bt = np.ma.masked_invalid(v["biotemperatura_termica"])
    bt.mask |= ~land

    fig, axs = plt.subplots(1, 3, figsize=(18, 5), layout="constrained")
    im = _map(axs[0], rank, ext, cm, norm, dom="cri", level="adm1")
    im.colorbar.set_ticks(range(len(BELTS)), labels=[n for _, n in BELTS])
    axs[0].set_title("Altitudinal belt (from thermal BT)")
    _map(axs[1], hum, ext, DIVERG.reversed(), TwoSlopeNorm(0, -4, 1), dom="cri", level="adm1",
         label="log₂(PET/P)  ·  0 = PET equals rainfall")
    axs[1].set_title("Potential evapotranspiration ratio")
    _map(axs[2], bt, ext, ORANGE, dom="cri", level="adm1", label="°C", vmin=0, vmax=30)
    axs[2].set_title("Thermal biotemperature")
    fig.suptitle("Costa Rica · Holdridge 1991–2020 · belts present: "
                 f"{', '.join(BELTS[i][1] for i in present)}", color=TXT2, fontsize=10)
    _save(fig, "cri_belts_humidity_bt")

    # 3) heatmap province × life zone (% of province area)
    comp = pd.read_csv(DATA / "composicao_cri_1991_2020.csv")
    tab = comp.pivot_table(index="NAME_1", columns="classe_en", values="pct", fill_value=0)
    leg = pd.read_csv(DATA / "legenda_zonas_cri.csv").set_index("classe_en")
    tab = tab[sorted(tab.columns, key=lambda c: (order[leg.loc[c, "faixa"]], leg.loc[c, "id38"]))]
    fig, ax = plt.subplots(figsize=(11, 4.5))
    im = ax.imshow(tab.values, cmap=BLUE, vmin=0, vmax=max(60, tab.values.max()), aspect="auto")
    for (i, j), x in np.ndenumerate(tab.values):
        if x >= 1:
            ax.text(j, i, f"{x:.0f}", ha="center", va="center", fontsize=7, color="white" if x > 35 else TXT)
    ax.set_xticks(range(tab.shape[1]), [c.replace("Tropical ", "") for c in tab.columns],
                  rotation=40, ha="right", fontsize=8)
    ax.set_yticks(range(tab.shape[0]), tab.index)
    plt.colorbar(im, ax=ax, shrink=0.8).set_label("% of province area")
    ax.set_title("Costa Rica: life-zone composition by province (columns ordered basal → subalpine)")
    _save(fig, "cri_heatmap_province_zone")

    # 4) empirical Holdridge space: annual P × biotemperature (pixel density), log P axis
    ok = land & np.isfinite(v["P_anual"]) & np.isfinite(v["biotemperatura"])
    fig, ax = plt.subplots(figsize=(7, 5.5))
    hb = ax.hexbin(v["P_anual"][ok], v["biotemperatura"][ok], xscale="log", gridsize=50, cmap=BLUE,
                   bins="log", mincnt=1)
    for p in (1000, 2000, 4000, 8000):
        ax.axvline(p, color="#b5b5b5", lw=0.5)
    for t in (12, 16.97, 24):
        ax.axhline(t, color="#b5b5b5", lw=0.5)
    ax.text(ax.get_xlim()[0] * 1.05, 17.2, "critical line 16.97 °C", fontsize=7, color=TXT2)
    ax.set_xlabel("annual precipitation (mm, log)")
    ax.set_ylabel("biotemperature (°C, latitude-corrected)")
    plt.colorbar(hb, ax=ax).set_label("pixels (log)")
    ax.set_title("Costa Rica: where pixels fall in Holdridge space")
    _save(fig, "cri_holdridge_space")


# ======================================================================================================
# Latin America: life zones (1991–2020)
# ======================================================================================================
REGIONS = {1: "polar", 2: "subpolar", 3: "boreal", 4: "cool temperate", 5: "warm temperate", 6: "subtropical",
           7: "tropical"}


def latam_zones():
    """Latitudinal regions, altitudinal belts, humidity (PET ratio); country × life-zone heatmap."""
    if not _available("holdridge_latam_1991_2020.tif", R.mosaico_ou_tif("holdridge_vars_latam_1991_2020.tif")):
        return
    region, ext = read_reduced("holdridge_latam_1991_2020.tif", 4)
    belt, _ = read_reduced("holdridge_latam_1991_2020.tif", 5)
    ratio, _ = read_reduced(R.mosaico_ou_tif("holdridge_vars_latam_1991_2020.tif"), 6)
    land = region.filled(0) > 0

    reg_present = [k for k in REGIONS if (region.filled(0) == k).any()]
    rcm = ListedColormap([LinearSegmentedColormap.from_list("r", ["#cce3fd", "#2370cd", "#0e3d7e"])(
        i / max(1, len(reg_present) - 1)) for i in range(len(reg_present))][::-1])
    ridx = np.ma.masked_array(np.searchsorted(reg_present, region.filled(reg_present[0])), ~land)
    order = {code: i for i, (code, _) in enumerate(BELTS)}
    bidx = np.ma.masked_array(np.vectorize(order.get)(np.where(land, belt.filled(0), 0)), ~land)
    ramp = LinearSegmentedColormap.from_list("b", ["#cce3fd", "#6aabf1", "#2370cd", "#0e3d7e", "#191919"])
    bcm = ListedColormap([ramp(i / (len(BELTS) - 1)) for i in range(len(BELTS))])
    hum = np.ma.masked_invalid(np.log2(ratio.filled(np.nan)))
    hum.mask |= ~land

    fig, axs = plt.subplots(1, 3, figsize=(17, 6.2), layout="constrained")
    im = _map(axs[0], ridx, ext, rcm, BoundaryNorm(np.arange(-0.5, len(reg_present)), rcm.N))
    im.colorbar.set_ticks(range(len(reg_present)), labels=[REGIONS[k] for k in reg_present])
    axs[0].set_title("Latitudinal region (from thermal BT0)")
    im = _map(axs[1], bidx, ext, bcm, BoundaryNorm(np.arange(-0.5, len(BELTS)), bcm.N))
    im.colorbar.set_ticks(range(len(BELTS)), labels=[n for _, n in BELTS])
    axs[1].set_title("Altitudinal belt")
    _map(axs[2], hum, ext, DIVERG.reversed(), TwoSlopeNorm(0, -4, 5), label="log₂(PET/P)  ·  0 = PET equals rainfall")
    axs[2].set_title("Potential evapotranspiration ratio")
    fig.suptitle(f"Holdridge life zones · continental Latin America 1991–2020 · reduced read (1/{REDUCTION})",
                 color=TXT2, fontsize=10)
    _save(fig, "latam_regions_belts_humidity")

    # country × life zone (% of country land), top zones by total area
    comp = pd.read_csv(DATA / "composicao_latam_1991_2020.csv")
    units = pd.read_csv(DATA / "unidades_latam.csv")[["GID_0", "COUNTRY"]].drop_duplicates()
    comp = comp.merge(units, on="GID_0")
    top = comp.groupby("classe_en").area_km2.sum().sort_values(ascending=False).head(25).index
    tab = comp.pivot_table(index="COUNTRY", columns="classe_en", values="area_km2", aggfunc="sum", fill_value=0)
    tab = 100 * tab.div(tab.sum(1), axis=0)
    tab = tab[top].loc[comp.groupby("COUNTRY").area_km2.sum().sort_values(ascending=False).index]
    fig, ax = plt.subplots(figsize=(14, 8))
    im = ax.imshow(tab.values, cmap=BLUE, vmin=0, vmax=60, aspect="auto")
    for (i, j), x in np.ndenumerate(tab.values):
        if x >= 1:
            ax.text(j, i, f"{x:.0f}", ha="center", va="center", fontsize=6.5, color="white" if x > 35 else TXT)
    ax.set_xticks(range(tab.shape[1]), tab.columns, rotation=50, ha="right", fontsize=7.5)
    ax.set_yticks(range(tab.shape[0]), tab.index, fontsize=8)
    plt.colorbar(im, ax=ax, shrink=0.7, extend="max").set_label("% of country land area")
    ax.set_title("Share of each country in the 25 largest life zones (columns by total area; rows by country area)")
    _save(fig, "latam_heatmap_country_zone")

    # area by zone (all 107), coloured by region
    tot = comp.groupby(["codigo", "classe_en"]).area_km2.sum().reset_index().sort_values("area_km2")
    fig, ax = plt.subplots(figsize=(8, 15))
    ax.barh(tot.classe_en, tot.area_km2 / 1e3, color="#257de0", height=0.7)
    ax.set_xscale("log")
    ax.set_xlabel("area (thousand km², log)")
    ax.tick_params(axis="y", labelsize=5.5)
    ax.set_title(f"All {len(tot)} life zones by area", fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    ax.margins(y=0.005)
    _save(fig, "latam_zone_areas")


FIGURES = {"latam_inputs": latam_inputs, "latam_heatmaps": latam_heatmaps,
           "latam_lapse_rate": latam_lapse_rate, "latam_mask": latam_mask, "cri_zones": cri_zones,
           "latam_zones": latam_zones}

if __name__ == "__main__":
    for name in sys.argv[1:] or FIGURES:
        print(name, flush=True)
        FIGURES[name]()
