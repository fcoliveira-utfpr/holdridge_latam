# -*- coding: utf-8 -*-
"""Map style of the manuscript figures, after github.com/fcoliveira-utfpr/mudanca_climatica_br (fig01, fig10):
polyconic projection on SIRGAS 2000, curved 10° graticule with degree labels on the left and bottom of a black frame,
north arrow (geometry of its detalhes/north.svg) above an alternating black/white scale bar in the lower-left corner.

  warp(a, ext)          geographic array (extent l, r, b, t) → array on the polyconic grid, projected extent
  xy(lon, lat)          points → map coordinates
  frame(ax, ext)        borders, graticule, labels, north arrow and scale bar; limits to the data bounding box
"""
from functools import lru_cache

import geopandas as gpd
import numpy as np
from matplotlib.patches import Polygon, Rectangle
from pyproj import Transformer
from shapely.geometry import LineString, box

import f01_exploratory as F

# Polyconic on the GRS80 ellipsoid (SIRGAS 2000), central meridian through the middle of Latin America
CRS_MAP = "+proj=poly +lat_0=0 +lon_0=-76 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs"
_TR = Transformer.from_crs("EPSG:4326", CRS_MAP, always_xy=True)
GRATICULE = "#9a9a9a"


def xy(lon, lat):
    return _TR.transform(np.asarray(lon, float), np.asarray(lat, float))


def warp(a, ext, res=None):
    """Nearest-neighbour reprojection of a 2-D (masked) array with geographic extent ext to the map grid.
    Masked cells / NaN stay masked; integer arrays keep 0 as no data. Returns (array, projected extent)."""
    import rasterio.warp as W
    from rasterio.crs import CRS
    from rasterio.transform import from_bounds
    a = np.asarray(a) if not np.ma.isMaskedArray(a) else a
    h, w = a.shape
    src_t = from_bounds(ext[0], ext[2], ext[1], ext[3], w, h)
    masked = np.ma.isMaskedArray(a) or a.dtype.kind == "f"
    if a.dtype == bool:
        src, nd = a.astype("uint8"), 0
    elif masked:
        src, nd = np.ma.filled(np.ma.asarray(a).astype("float32"), np.nan), np.nan
    else:
        src, nd = a, 0
    res = res or (ext[1] - ext[0]) / w * 111_320
    dst_t, dw, dh = W.calculate_default_transform("EPSG:4326", CRS.from_proj4(CRS_MAP), w, h,
                                                  *(ext[0], ext[2], ext[1], ext[3]), resolution=res)
    dst = np.full((dh, dw), nd, src.dtype)
    W.reproject(src, dst, src_transform=src_t, src_crs="EPSG:4326", dst_transform=dst_t,
                dst_crs=CRS.from_proj4(CRS_MAP), resampling=W.Resampling.nearest, src_nodata=nd, dst_nodata=nd)
    pext = (dst_t.c, dst_t.c + dw * dst_t.a, dst_t.f + dh * dst_t.e, dst_t.f)
    if a.dtype == bool:
        return dst.astype(bool), pext
    if masked:
        return np.ma.masked_invalid(dst), pext
    return dst, pext


def grid(a, pext):
    """Cell-centre coordinates of a warped array (for contour/contourf)."""
    h, w = a.shape
    dx, dy = (pext[1] - pext[0]) / w, (pext[3] - pext[2]) / h
    return np.linspace(pext[0] + dx / 2, pext[1] - dx / 2, w), np.linspace(pext[3] - dy / 2, pext[2] + dy / 2, h)


def data_box(a, pext, pad=0.02, trim=0.0005):
    """Bounding box of the valid cells of a warped array, padded by a fraction of its size."""
    ok = ~np.ma.getmaskarray(a) & (np.ma.filled(a, 0) != 0) if a.dtype != bool else a
    if ok.ndim == 3:
        ok = ok.any(-1)
    rows, cols = np.where(ok)
    xs, ys = grid(ok, pext)
    # trim isolated oceanic islands (Revillagigedo, Trindade…): cut the outer 0.05% of the cells on each side
    c0, c1 = np.quantile(cols, [trim, 1 - trim]).astype(int)
    r0, r1 = np.quantile(rows, [trim, 1 - trim]).astype(int)
    x0, x1, y0, y1 = xs[c0], xs[c1], ys[r1], ys[r0]
    px, py = pad * (x1 - x0), pad * (y1 - y0)
    return x0 - px, x1 + px, y0 - py, y1 + py


def inner_box(ext, n=200):
    """Largest axis-aligned projected rectangle inside a geographic box (no empty corners after warping)."""
    lo, la = np.linspace(ext[0], ext[1], n), np.linspace(ext[2], ext[3], n)
    x_left = xy(np.full(n, ext[0]), la)[0].max()
    x_right = xy(np.full(n, ext[1]), la)[0].min()
    y_bottom = xy(lo, np.full(n, ext[2]))[1].max()
    y_top = xy(lo, np.full(n, ext[3]))[1].min()
    return x_left, x_right, y_bottom, y_top


@lru_cache(None)
def _borders():
    g = gpd.read_file(F.DATA / "adm1_latam.geojson").dissolve("GID_0").to_crs(CRS_MAP)
    return g.boundary.simplify(1500)


def _fmt_lon(lon):
    return "0°" if lon == 0 else f"{abs(lon)}°{'W' if lon < 0 else 'E'}"


def _fmt_lat(lat):
    return "0°" if lat == 0 else f"{abs(lat)}°{'S' if lat < 0 else 'N'}"


def graticule(ax, bounds, step=10, fs=7.5, ylabels=True):
    x0, x1, y0, y1 = bounds
    frame_ = box(x0, y0, x1, y1)
    base, left = LineString([(x0, y0), (x1, y0)]), LineString([(x0, y0), (x0, y1)])
    xt, xl, yt, yl = [], [], [], []
    for lon in range(-180, 181, step):
        la = np.linspace(-80, 80, 400)
        ln = LineString(np.c_[xy(np.full_like(la, lon), la)])
        vis = ln.intersection(frame_)
        for part in getattr(vis, "geoms", [vis]):
            if not part.is_empty and part.geom_type == "LineString":
                ax.plot(*part.xy, color=GRATICULE, lw=0.4, zorder=0.5)
        pt = ln.intersection(base)
        if pt.geom_type == "Point":
            xt.append(pt.x)
            xl.append(_fmt_lon(lon))
    for lat in range(-80, 81, step):
        lo = np.linspace(-180, 0, 720)
        ln = LineString(np.c_[xy(lo, np.full_like(lo, lat))])
        vis = ln.intersection(frame_)
        for part in getattr(vis, "geoms", [vis]):
            if not part.is_empty and part.geom_type == "LineString":
                ax.plot(*part.xy, color=GRATICULE, lw=0.4, zorder=0.5)
        pt = ln.intersection(left)
        if pt.geom_type == "Point":
            yt.append(pt.y)
            yl.append(_fmt_lat(lat))
    # meridians converge at the bottom: label every 2nd (3rd…) one until labels are ≥ 0.5 inch apart
    w_in = ax.get_position().width * ax.figure.get_figwidth()
    k = 1
    while True:
        keep = [i for i, l in enumerate(xl) if int(l.split("°")[0]) % (k * step) == 0]
        if len(keep) < 2 or np.diff(sorted(xt[i] for i in keep)).min() / (x1 - x0) * w_in >= 0.5:
            break
        k += 1
    xt, xl = [xt[i] for i in keep], [xl[i] for i in keep]
    ax.set_xticks(xt, xl, fontsize=fs)
    ax.set_yticks(yt, yl if ylabels else [], fontsize=fs)
    ax.tick_params(length=3, width=0.6, pad=2)
    for sp in ax.spines.values():
        sp.set_visible(True)
        sp.set_linewidth(0.6)
        sp.set_color("black")
    ax.grid(False)


def north_scale(ax, bounds, km=None, fs=7.5, corner="ll"):
    """North arrow above a 4-segment scale bar (0 – km/2 – km), lower-left corner (corner='lr': lower right)."""
    x0, x1, y0, y1 = bounds
    W, H = x1 - x0, y1 - y0
    if km is None:
        km = next(k for k in (2000, 1000, 500, 250, 100, 50) if k * 1e3 <= 0.22 * W)
    seg = km * 1e3 / 4
    h = 0.010 * H
    bx = x0 + 0.05 * W if corner == "ll" else x1 - 0.05 * W - 4 * seg - 0.06 * W
    by = y0 + 0.05 * H
    for k in range(4):
        ax.add_patch(Rectangle((bx + k * seg, by), seg, h, facecolor="black" if k % 2 == 0 else "white",
                               edgecolor="black", lw=0.6, zorder=9))
    # small panels: the bar is too short for three labels, so drop the middle one
    bar_in = 4 * seg / W * ax.get_position().width * ax.figure.get_figwidth()
    ticks = [(0, "0"), (2, f"{km // 2:g}"), (4, f"{km:g}")] if bar_in > 0.75 else [(0, "0"), (4, f"{km:g}")]
    for k, txt in ticks:
        ax.text(bx + k * seg, by + 1.8 * h, txt, fontsize=fs, ha="center", va="bottom", zorder=9)
    ax.text(bx + 4 * seg + 0.012 * W, by + h / 2, "km", fontsize=fs, ha="left", va="center", zorder=9)
    # arrow base just above the bar labels (their height in data units depends on the panel size)
    h_in = ax.get_position().height * ax.figure.get_figheight()
    text_h = fs / 72 * 1.25 / h_in * H
    esc = 0.00022 * H
    nx, ny = bx + 2 * seg, by + 1.8 * h + text_h + 0.012 * H

    def p(x, y):
        return (nx + (x - 250) * esc, ny + (390 - y) * esc)
    ax.add_patch(Polygon([p(250, 190), p(250, 350), p(145, 390)], closed=True, facecolor="white",
                         edgecolor="black", lw=0.9, joinstyle="miter", zorder=9))
    ax.add_patch(Polygon([p(250, 190), p(355, 390), p(250, 350)], closed=True, facecolor="black",
                         edgecolor="black", lw=0.4, zorder=9))
    ax.text(*p(250, 130), "N", fontsize=fs + 1.5, fontweight="bold", ha="center", va="center", zorder=9)


def frame(ax, bounds, step=None, borders=True, km=None, fs=7.5, corner="ll", border_lw=0.25, ylabels=True,
          border_color="#3d3d3d", border_ls="-"):
    """Finish a map panel: country borders, graticule with degree labels, north arrow and scale bar."""
    x0, x1, y0, y1 = bounds
    if borders:
        _borders().clip(box(x0, y0, x1, y1)).plot(ax=ax, color=border_color, lw=border_lw, ls=border_ls, zorder=4)
    if step is None:
        step = 10 if (x1 - x0) > 3e6 else 5
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal")
    graticule(ax, bounds, step, fs, ylabels)
    north_scale(ax, bounds, km, fs, corner)
    ax.set_xlabel("")
    ax.set_ylabel("")
