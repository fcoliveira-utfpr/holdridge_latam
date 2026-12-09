# -*- coding: utf-8 -*-
"""Boundaries (GADM 4.1, levels 0 and 1) and elevation (Copernicus GLO-90) on the native CHELSA grid.

Everything read remotely (/vsicurl/); nothing heavy stays on the machine:
  Release: limites_<dom>.tif  (band 1 = country index, band 2 = first-level unit index; 0 = outside)
           dem_<dom>.tif      (mean GLO-90 elevation in each CHELSA pixel, m)
  Git:     dados/unidades_<dom>.csv (indices → GID/names) and dados/adm1_<dom>.geojson (simplified, for maps)

Oceanic islands are left out (D1): see drop_islands(). Rasterization with all_touched=True (series standard).
"""
import math
import time
from concurrent.futures import ThreadPoolExecutor

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import requests
from rasterio.enums import Resampling
from rasterio.features import rasterize
from rasterio.warp import reproject
from rasterio.windows import Window, from_bounds
from shapely.geometry import box
from shapely.ops import unary_union

import config as C
import release as R
from p02_normals import window_and_profile

GADM_URL = "https://geodata.ucdavis.edu/gadm/gadm4.1/gpkg/gadm41_{iso}.gpkg"
DEM_URL = ("https://copernicus-dem-90m.s3.amazonaws.com/Copernicus_DSM_COG_30_{ns}{lat:02d}_00_{ew}{lon:03d}_00_DEM/"
           "Copernicus_DSM_COG_30_{ns}{lat:02d}_00_{ew}{lon:03d}_00_DEM.tif")
TILE_LIST = "https://copernicus-dem-90m.s3.amazonaws.com/tileList.txt"
DOM = C.DOMAIN.lower()


def domain_countries():
    return ["CRI"] if C.DOMAIN == "CRI" else C.COUNTRIES


def read_gadm(iso, level):
    with rasterio.Env(**R.GDAL_ENV):
        return gpd.read_file("/vsicurl/" + GADM_URL.format(iso=iso), layer=f"ADM_ADM_{level}", engine="pyogrio")


def drop_islands(gdf, dist_km=C.ISLAND_DIST_KM):
    """Removes oceanic islands (D1). A polygon part stays if it is linked to the mainland by a chain of land
    with hops of up to `dist_km` (buffer of dist_km/2 in an equal-area projection; mainland = components with a
    contiguous piece ≥ 10,000 km²). The units in C.ADM1_EXCLUDE, the boxes in C.ISLANDS_EXCLUDE and whatever falls
    outside the bbox are also dropped. Chiloé, the Patagonian archipelagos, Margarita and Cozumel stay;
    Galápagos, Juan Fernández, Revillagigedo, Guadalupe, Noronha, San Andrés, Dependencias Federales... go."""
    gdf = gdf[~gdf.NAME_1.isin(C.ADM1_EXCLUDE)]
    boxes = [box(*b) for b in C.ISLANDS_EXCLUDE.values()]
    domain = box(C.WEST, C.SOUTH, C.EAST, C.NORTH)
    parts = gdf.explode(index_parts=False).reset_index(drop=True)
    cent = parts.geometry.representative_point()
    keep = np.array(cent.within(domain) & ~np.any([cent.within(b) for b in boxes], axis=0), dtype=bool)
    eq = parts.geometry.to_crs(C.CRS_AREA).simplify(500)
    union = unary_union(eq[keep].buffer(200).values)
    large = [g for g in getattr(union, "geoms", [union]) if g.area >= 1e10]
    if large:
        chains = unary_union(eq[keep].buffer(dist_km * 500).values)
        chains = [c for c in getattr(chains, "geoms", [chains]) if any(c.intersects(g) for g in large)]
        keep &= eq.intersects(unary_union(chains)).values
        out = parts[~keep & (parts.geometry.to_crs(C.CRS_AREA).area > 1e6).values]
        if len(out):
            print("  islands removed (> 1 km²):", ", ".join(sorted(set(out.NAME_1))), flush=True)
    return parts[keep].dissolve(by=[c for c in gdf.columns if c != "geometry"], as_index=False)


def boundaries(profile):
    print("GADM...", flush=True)
    adm1 = pd.concat([read_gadm(iso, 1) for iso in domain_countries()], ignore_index=True)
    adm1 = drop_islands(adm1[["GID_0", "COUNTRY", "GID_1", "NAME_1", "geometry"]])
    adm1 = adm1.sort_values("GID_1").reset_index(drop=True)
    adm1["id_adm1"] = np.arange(1, len(adm1) + 1, dtype="uint16")
    countries = sorted(adm1.GID_0.unique())
    adm1["id_pais"] = adm1.GID_0.map({p: i + 1 for i, p in enumerate(countries)}).astype("uint16")

    shape = (profile["height"], profile["width"])
    b_adm1 = rasterize(zip(adm1.geometry, adm1.id_adm1), out_shape=shape, transform=profile["transform"],
                       fill=0, all_touched=True, dtype="uint16")
    lut = np.zeros(adm1.id_adm1.max() + 1, "uint16")
    lut[adm1.id_adm1.values] = adm1.id_pais.values
    b_country = lut[b_adm1]

    name = f"limites_{DOM}.tif"
    dest = R.temp_path(name)
    p = {**profile, **R.COG_PROFILE_CAT, "count": 2, "dtype": "uint16", "nodata": 0, "predictor": 2}
    with rasterio.open(dest, "w", **p) as dst:
        dst.write(b_country, 1)
        dst.write(b_adm1, 2)
        dst.set_band_description(1, "id_pais")
        dst.set_band_description(2, "id_adm1")
    R.publish(dest)

    C.ROOT.joinpath("dados").mkdir(exist_ok=True)
    adm1.drop(columns="geometry").to_csv(C.ROOT / "dados" / f"unidades_{DOM}.csv", index=False)
    simpl = adm1.copy()
    simpl["geometry"] = simpl.geometry.simplify(0.005 if C.DOMAIN == "CRI" else 0.02, preserve_topology=True)
    simpl.to_file(C.ROOT / "dados" / f"adm1_{DOM}.geojson", driver="GeoJSON")
    n_pix = int((b_adm1 > 0).sum())
    print(f"  {len(countries)} countries, {len(adm1)} first-level units, {n_pix:,} land pixels", flush=True)


def _existing_tiles():
    """GLO-90 1°×1° tiles that exist and fall in the domain (lat, lon of the SW corner)."""
    out = []
    for name in requests.get(TILE_LIST, timeout=60).text.split():
        p = name.split("_")                       # Copernicus_DSM_COG_30_N09_00_W084_00_DEM
        lat = int(p[4][1:]) * (1 if p[4][0] == "N" else -1)
        lon = int(p[6][1:]) * (1 if p[6][0] == "E" else -1)
        if C.SOUTH - 1 < lat < C.NORTH and C.WEST - 1 < lon < C.EAST:
            out.append((lat, lon))
    return out


def _tile(lat, lon, profile):
    """Mean elevation of the tile, resampled (average) only on the sub-window of the CHELSA grid it covers."""
    url = DEM_URL.format(ns="N" if lat >= 0 else "S", lat=abs(lat), ew="E" if lon >= 0 else "W", lon=abs(lon))
    w = from_bounds(lon, lat, lon + 1, lat + 1, transform=profile["transform"])
    c0, r0 = max(0, math.floor(w.col_off)), max(0, math.floor(w.row_off))
    c1 = min(profile["width"], math.ceil(w.col_off + w.width))
    r1 = min(profile["height"], math.ceil(w.row_off + w.height))
    if c1 <= c0 or r1 <= r0:
        return None
    win = Window(c0, r0, c1 - c0, r1 - r0)
    dst = np.full((r1 - r0, c1 - c0), np.nan, "float32")
    for t in range(4):
        try:
            with rasterio.Env(**R.GDAL_ENV), rasterio.open("/vsicurl/" + url) as src:
                reproject(rasterio.band(src, 1), dst, dst_transform=rasterio.windows.transform(win, profile["transform"]),
                          dst_crs=profile["crs"], dst_nodata=np.nan, resampling=Resampling.average)
            return win, dst
        except rasterio.errors.RasterioIOError:
            time.sleep(3 * (t + 1))
    raise RuntimeError(f"tile failed: {url}")


def dem(profile):
    name = f"dem_{DOM}.tif"
    tiles = _existing_tiles()
    print(f"DEM GLO-90: {len(tiles)} tiles in the domain...", flush=True)
    shape = (profile["height"], profile["width"])
    total = np.zeros(shape, "float32")
    n = np.zeros(shape, "uint8")
    done = 0
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(lambda t: _tile(*t, profile), tiles):
            done += 1
            if done % 200 == 0:
                print(f"  {done}/{len(tiles)} tiles", flush=True)
            if r is None:
                continue
            win, d = r
            sl = (slice(win.row_off, win.row_off + win.height), slice(win.col_off, win.col_off + win.width))
            ok = np.isfinite(d)
            total[sl][ok] += d[ok]
            n[sl][ok] += 1
    with np.errstate(invalid="ignore", divide="ignore"):
        total /= n
    total[n == 0] = np.nan
    del n
    dest = R.temp_path(name)
    with rasterio.open(dest, "w", **{**profile, "count": 1}) as dst:
        dst.write(total, 1)
        dst.set_band_description(1, "elev_m")
        dst.update_tags(fonte="Copernicus GLO-90 (média por pixel CHELSA)")
    R.publish(dest)
    print(f"  elevation: {np.nanmin(total):.0f} to {np.nanmax(total):.0f} m", flush=True)


def main():
    _, profile = window_and_profile()
    if not R.exists(f"limites_{DOM}.tif"):
        boundaries(profile)
    if not R.exists(f"dem_{DOM}.tif"):
        dem(profile)


if __name__ == "__main__":
    main()
