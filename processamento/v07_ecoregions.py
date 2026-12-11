# -*- coding: utf-8 -*-
"""V7 (ecoregions): life zones × RESOLVE Ecoregions 2017 (Dinerstein et al. 2017), area-weighted, at the 1 km grid.

1. raster   RESOLVE/ECOREGIONS/2017 (Earth Engine, D16) rasterised by ECO_ID straight on the CHELSA grid of the zone
            map, in tiles fetched with computePixels (pixel centre rule). Release: resolve_ecoregions_<dom>.tif (uint16,
            0 = none) and resolve_ecoregions_<dom>.csv (ECO_ID, ECO_NAME, BIOME_NUM, BIOME_NAME, REALM).
2. analyse  Contingency (km²) of the full zone (raw `zona`) and of its axes (id38 hexagon, region, belt) × ecoregion and
            × biome, on land pixels with both maps. Association: Cramér's V, normalised mutual information
            (NMI = I / sqrt(H_a H_b)) and Mapcurves GOF (Hargrove et al. 2006) in both directions
            (GOF of A = Σ_a w_a Σ_b (C_ab/A_a)(C_ab/B_b), w_a the area share). Whole domain and per country (biome).
            Release: v07_ecoregions_{assoc,biome_country,zone_biome}.csv.
Usage: HOLDRIDGE_DOMAIN=LATAM python v07_ecoregions.py [raster|analyse]   (default: both)
"""
import sys

import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import Window

import classif as K
import config as C
import release as R

DOM = C.DOMAIN.lower()
ZONES = f"holdridge_{DOM}_1991_2020.tif"
ECO = f"resolve_ecoregions_{DOM}.tif"
ECO_CSV = f"resolve_ecoregions_{DOM}.csv"
TILE = 2048
STRIPE = 1200


# --- 1. rasterise -------------------------------------------------------------------------------------
def raster():
    import ee
    ee.Initialize(project="mapbiomas-brazil")
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(ZONES)) as s:
        W, H, tr, crs = s.width, s.height, s.transform, s.crs
    fc = ee.FeatureCollection("RESOLVE/ECOREGIONS/2017").filterBounds(
        ee.Geometry.Rectangle([C.WEST, C.SOUTH, C.EAST, C.NORTH]))
    if not R.exists(ECO_CSV):
        cols = ["ECO_ID", "ECO_NAME", "BIOME_NUM", "BIOME_NAME", "REALM"]
        info = fc.reduceColumns(ee.Reducer.toList(len(cols)), cols).get("list").getInfo()
        R.write_csv(pd.DataFrame(info, columns=cols).drop_duplicates("ECO_ID"), ECO_CSV)
    if R.exists(ECO):
        print(f"{ECO}: already in the Release")
        return
    img = fc.reduceToImage(["ECO_ID"], ee.Reducer.first()).unmask(0).toUint16()
    out = np.zeros((H, W), "uint16")
    for r0 in range(0, H, TILE):
        for c0 in range(0, W, TILE):
            h, w = min(TILE, H - r0), min(TILE, W - c0)
            t = rasterio.windows.transform(Window(c0, r0, w, h), tr)
            for k in range(5):
                try:
                    arr = ee.data.computePixels({
                        "expression": img, "fileFormat": "NUMPY_NDARRAY",
                        "grid": {"dimensions": {"width": w, "height": h},
                                 "affineTransform": {"scaleX": t.a, "shearX": 0, "translateX": t.c,
                                                     "shearY": 0, "scaleY": t.e, "translateY": t.f},
                                 "crsCode": "EPSG:4326"}})
                    break
                except ee.EEException as e:
                    print(f"  tile {r0},{c0}: retry {k + 1} ({str(e)[:80]})", flush=True)
                    if k == 4:
                        raise
            out[r0:r0 + h, c0:c0 + w] = arr[arr.dtype.names[0]]
        print(f"  rows {r0}–{r0 + TILE}", flush=True)
    tmp = R.temp_path(ECO.replace(".tif", "_tmp.tif"))
    with rasterio.open(tmp, "w", driver="GTiff", width=W, height=H, count=1, dtype="uint16", nodata=0, crs=crs,
                       transform=tr, tiled=True, blockxsize=512, blockysize=512, compress="deflate", predictor=2) as d:
        d.write(out, 1)
        d.update_tags(source="RESOLVE/ECOREGIONS/2017 (Earth Engine), ECO_ID, pixel-centre rasterisation")
    cog = R.temp_path(ECO)
    from rasterio.shutil import copy as rio_copy
    rio_copy(tmp, cog, driver="COG", compress="DEFLATE", predictor=2, blocksize=512, overviews="AUTO",
             resampling="MODE", BIGTIFF="IF_SAFER")
    tmp.unlink()
    R.publish(cog)


# --- 2. association -----------------------------------------------------------------------------------
def assoc(ct):
    """ct: DataFrame (rows A classes, cols B classes) of areas."""
    n = ct.to_numpy(float)
    N = n.sum()
    ra, cb = n.sum(1), n.sum(0)
    e = np.outer(ra, cb) / N
    chi2 = ((n - e) ** 2 / np.where(e > 0, e, 1)).sum()
    V = np.sqrt(chi2 / N / (min(n.shape) - 1))
    p = n / N
    pa, pb = p.sum(1), p.sum(0)
    with np.errstate(divide="ignore", invalid="ignore"):
        mi = np.nansum(p * np.log(p / np.outer(pa, pb)))
        ha, hb = -np.nansum(pa * np.log(pa)), -np.nansum(pb * np.log(pb))
        gof_a = np.nansum((pa) * ((n / ra[:, None]) * (n / cb[None, :])).sum(1))
        gof_b = np.nansum((pb) * ((n / ra[:, None]) * (n / cb[None, :])).sum(0))
    return dict(classes_a=n.shape[0], classes_b=n.shape[1], cramers_v=V, nmi=mi / np.sqrt(ha * hb),
                mapcurves_gof_a=gof_a, mapcurves_gof_b=gof_b)


def analyse():
    eco = R.read_csv(ECO_CSV).set_index("ECO_ID")
    units = pd.read_csv(C.ROOT / "dados" / f"unidades_{DOM}.csv")
    country = units.drop_duplicates("id_pais").set_index("id_pais").GID_0
    parts = []
    with rasterio.Env(**R.GDAL_ENV):
        src = {k: rasterio.open(R.vsi(v)) for k, v in {"z": ZONES, "e": ECO, "lim": f"limites_{DOM}.tif"}.items()}
        H, W, tr = src["z"].height, src["z"].width, src["z"].transform
        area_row = K.area_km2(tr, (H, 1))[:, 0]
        for r0 in range(0, H, STRIPE):
            h = min(STRIPE, H - r0)
            win = Window(0, r0, W, h)
            z, e, pais = (R.retry(src[k].read, 1, window=win) for k in ("z", "e", "lim"))
            ok = (z > 0) & (e > 0) & (pais > 0)
            if not ok.any():
                continue
            a = np.broadcast_to(area_row[r0:r0 + h, None], (h, W))[ok]
            parts.append(pd.DataFrame({"pais": pais[ok], "zona": z[ok], "eco": e[ok], "area": a})
                         .groupby(["pais", "zona", "eco"]).area.sum())
            print(f"  rows {r0}–{r0 + h}", flush=True)
        for s in src.values():
            s.close()
    t = pd.concat(parts).groupby(level=[0, 1, 2]).sum().reset_index()
    t["biome"] = t.eco.map(eco.BIOME_NAME)
    t["id38"], t["regiao"], t["faixa"] = t.zona // 100, t.zona // 10 % 10, t.zona % 10
    rows = []
    for a in ("zona", "id38", "regiao", "faixa"):
        for b in ("eco", "biome"):
            ct = t.pivot_table(index=a, columns=b, values="area", aggfunc="sum", fill_value=0)
            rows.append(dict(a=a, b=b, **assoc(ct)))
    res = pd.DataFrame(rows)
    bc = []
    for p, g in t.groupby("pais"):
        if g.area.sum() < 5000:
            continue
        ct = g.pivot_table(index="zona", columns="biome", values="area", aggfunc="sum", fill_value=0)
        if min(ct.shape) > 1:
            bc.append(dict(GID_0=country.get(p, p), area_km2=g.area.sum(), **assoc(ct)))
    bc = pd.DataFrame(bc).sort_values("area_km2", ascending=False)
    leg = pd.read_csv(C.ROOT / "dados" / f"legenda_zonas_{DOM}.csv").set_index("codigo").classe_en
    zb = t.pivot_table(index="zona", columns="biome", values="area", aggfunc="sum", fill_value=0)
    zb = (100 * zb.div(zb.sum(1), axis=0)).round(1)
    zb.insert(0, "area_km2", t.groupby("zona").area.sum().round(0))
    zb.insert(0, "zone", zb.index.map(leg))
    R.write_csv(res, "v07_ecoregions_assoc.csv")
    R.write_csv(bc, "v07_ecoregions_biome_country.csv")
    R.write_csv(zb.reset_index(), "v07_ecoregions_zone_biome.csv")
    with pd.option_context("display.width", 220, "display.max_columns", 30, "display.float_format", "{:.3f}".format):
        print(res.to_string(index=False))
        print(bc.to_string(index=False))
        top = zb.sort_values("area_km2", ascending=False).head(15)
        print(top.loc[:, (top != 0).any()].to_string())


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    if step in ("raster", "all"):
        raster()
    if step in ("analyse", "all"):
        analyse()
