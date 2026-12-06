# -*- coding: utf-8 -*-
"""Limites (GADM 4.1, níveis 0 e 1) e elevação (Copernicus GLO-90) na grade nativa do CHELSA.

Tudo lido remotamente (/vsicurl/); nada pesado fica na máquina:
  Release: limites_<dom>.tif  (banda 1 = índice do país, banda 2 = índice da unidade de 1º nível; 0 = fora)
           dem_<dom>.tif      (elevação média do GLO-90 em cada pixel CHELSA, m)
  Git:     dados/unidades_<dom>.csv (índices → GID/nomes) e dados/adm1_<dom>.geojson (simplificado, para mapas)

Ilhas oceânicas ficam fora (D1): partes de polígono com centroide em config.ILHAS_EXCLUIR são removidas.
Rasterização com all_touched=True (padrão da série).
"""
from concurrent.futures import ThreadPoolExecutor

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.enums import Resampling
from rasterio.features import rasterize
from rasterio.warp import reproject
from shapely.geometry import box

import config as C
import release as R
from p02_normais import janela_e_perfil

GADM_URL = "https://geodata.ucdavis.edu/gadm/gadm4.1/gpkg/gadm41_{iso}.gpkg"
DEM_URL = ("https://copernicus-dem-90m.s3.amazonaws.com/Copernicus_DSM_COG_30_{ns}{lat:02d}_00_{ew}{lon:03d}_00_DEM/"
           "Copernicus_DSM_COG_30_{ns}{lat:02d}_00_{ew}{lon:03d}_00_DEM.tif")
DOM = C.DOMINIO.lower()


def paises_do_dominio():
    return ["CRI"] if C.DOMINIO == "CRI" else C.PAISES


def ler_gadm(iso, nivel):
    camada = f"ADM_ADM_{nivel}"
    with rasterio.Env(**R.GDAL_ENV):
        return gpd.read_file("/vsicurl/" + GADM_URL.format(iso=iso), layer=camada, engine="pyogrio")


def sem_ilhas(gdf, dist_km=C.DIST_ILHA_KM):
    """Remove ilhas oceânicas (D1). Uma parte de polígono fica se estiver ligada ao continente por uma
    cadeia de terras com saltos de até `dist_km` (buffer de dist_km/2 em projeção igual-área; continente =
    componentes com pedaço contíguo ≥ 10.000 km²). Também saem as unidades de C.ADM1_EXCLUIR, as caixas de
    C.ILHAS_EXCLUIR e o que cai fora do bbox. Ficam Chiloé, os arquipélagos patagônicos, Margarita, Cozumel;
    saem Galápagos, Juan Fernández, Revillagigedo, Guadalupe, Noronha, San Andrés, Dependencias Federales..."""
    from shapely.ops import unary_union
    gdf = gdf[~gdf.NAME_1.isin(C.ADM1_EXCLUIR)]
    caixas = [box(*b) for b in C.ILHAS_EXCLUIR.values()]
    dominio = box(C.OESTE, C.SUL, C.LESTE, C.NORTE)
    partes = gdf.explode(index_parts=False).reset_index(drop=True)
    cent = partes.geometry.representative_point()
    manter = np.array(cent.within(dominio) & ~np.any([cent.within(b) for b in caixas], axis=0), dtype=bool)
    eq = partes.geometry.to_crs(C.CRS_AREA).simplify(500)
    uniao = unary_union(eq[manter].buffer(200).values)
    grandes = [g for g in getattr(uniao, "geoms", [uniao]) if g.area >= 1e10]
    if grandes:
        cadeias = unary_union(eq[manter].buffer(dist_km * 500).values)
        cadeias = [c for c in getattr(cadeias, "geoms", [cadeias]) if any(c.intersects(g) for g in grandes)]
        manter &= eq.intersects(unary_union(cadeias)).values
        fora = partes[~manter & (partes.geometry.to_crs(C.CRS_AREA).area > 1e6).values]
        if len(fora):
            print("  ilhas removidas (> 1 km²):", ", ".join(sorted(set(fora.NAME_1))), flush=True)
    return partes[manter].dissolve(by=[c for c in gdf.columns if c != "geometry"], as_index=False)


def limites(perfil):
    print("GADM...", flush=True)
    adm1 = pd.concat([ler_gadm(iso, 1) for iso in paises_do_dominio()], ignore_index=True)
    adm1 = sem_ilhas(adm1[["GID_0", "COUNTRY", "GID_1", "NAME_1", "geometry"]])
    adm1 = adm1.sort_values("GID_1").reset_index(drop=True)
    adm1["id_adm1"] = np.arange(1, len(adm1) + 1, dtype="uint16")
    paises = sorted(adm1.GID_0.unique())
    adm1["id_pais"] = adm1.GID_0.map({p: i + 1 for i, p in enumerate(paises)}).astype("uint16")

    forma = (perfil["height"], perfil["width"])
    b_adm1 = rasterize(zip(adm1.geometry, adm1.id_adm1), out_shape=forma, transform=perfil["transform"],
                       fill=0, all_touched=True, dtype="uint16")
    lut = np.zeros(adm1.id_adm1.max() + 1, "uint16")
    lut[adm1.id_adm1.values] = adm1.id_pais.values
    b_pais = lut[b_adm1]

    nome = f"limites_{DOM}.tif"
    destino = R.temporario(nome)
    p = {**perfil, **R.PERFIL_COG_CAT, "count": 2, "dtype": "uint16", "nodata": 0, "predictor": 2}
    with rasterio.open(destino, "w", **p) as dst:
        dst.write(b_pais, 1)
        dst.write(b_adm1, 2)
        dst.set_band_description(1, "id_pais")
        dst.set_band_description(2, "id_adm1")
    R.publicar(destino)

    C.RAIZ.joinpath("dados").mkdir(exist_ok=True)
    adm1.drop(columns="geometry").to_csv(C.RAIZ / "dados" / f"unidades_{DOM}.csv", index=False)
    simpl = adm1.copy()
    simpl["geometry"] = simpl.geometry.simplify(0.005 if C.DOMINIO == "CRI" else 0.02, preserve_topology=True)
    simpl.to_file(C.RAIZ / "dados" / f"adm1_{DOM}.geojson", driver="GeoJSON")
    n_pix = int((b_adm1 > 0).sum())
    print(f"  {len(paises)} países, {len(adm1)} unidades de 1º nível, {n_pix:,} pixels de terra", flush=True)


TILE_LIST = "https://copernicus-dem-90m.s3.amazonaws.com/tileList.txt"


def _tiles_existentes():
    """Tiles 1°×1° do GLO-90 que existem e caem no domínio (lat, lon do canto SW)."""
    import requests
    out = []
    for nome in requests.get(TILE_LIST, timeout=60).text.split():
        p = nome.split("_")                       # Copernicus_DSM_COG_30_N09_00_W084_00_DEM
        lat = int(p[4][1:]) * (1 if p[4][0] == "N" else -1)
        lon = int(p[6][1:]) * (1 if p[6][0] == "E" else -1)
        if C.SUL - 1 < lat < C.NORTE and C.OESTE - 1 < lon < C.LESTE:
            out.append((lat, lon))
    return out


def _tile(lat, lon, perfil):
    """Elevação média do tile reamostrada (média) só na sub-janela da grade CHELSA que ele cobre."""
    from rasterio.windows import from_bounds as fb, Window
    url = DEM_URL.format(ns="N" if lat >= 0 else "S", lat=abs(lat), ew="E" if lon >= 0 else "W", lon=abs(lon))
    import math
    w = fb(lon, lat, lon + 1, lat + 1, transform=perfil["transform"])
    c0, r0 = max(0, math.floor(w.col_off)), max(0, math.floor(w.row_off))
    c1 = min(perfil["width"], math.ceil(w.col_off + w.width))
    r1 = min(perfil["height"], math.ceil(w.row_off + w.height))
    if c1 <= c0 or r1 <= r0:
        return None
    jan = Window(c0, r0, c1 - c0, r1 - r0)
    dst = np.full((r1 - r0, c1 - c0), np.nan, "float32")
    for t in range(4):
        try:
            with rasterio.Env(**R.GDAL_ENV), rasterio.open("/vsicurl/" + url) as src:
                reproject(rasterio.band(src, 1), dst, dst_transform=rasterio.windows.transform(jan, perfil["transform"]),
                          dst_crs=perfil["crs"], dst_nodata=np.nan, resampling=Resampling.average)
            return jan, dst
        except rasterio.errors.RasterioIOError:
            import time
            time.sleep(3 * (t + 1))
    raise RuntimeError(f"falha no tile {url}")


def dem(perfil):
    nome = f"dem_{DOM}.tif"
    tiles = _tiles_existentes()
    print(f"DEM GLO-90: {len(tiles)} tiles no domínio...", flush=True)
    forma = (perfil["height"], perfil["width"])
    soma = np.zeros(forma, "float32")
    n = np.zeros(forma, "uint8")
    feitos = 0
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(lambda t: _tile(*t, perfil), tiles):
            feitos += 1
            if feitos % 200 == 0:
                print(f"  {feitos}/{len(tiles)} tiles", flush=True)
            if r is None:
                continue
            jan, d = r
            sl = (slice(jan.row_off, jan.row_off + jan.height), slice(jan.col_off, jan.col_off + jan.width))
            ok = np.isfinite(d)
            soma[sl][ok] += d[ok]
            n[sl][ok] += 1
    with np.errstate(invalid="ignore", divide="ignore"):
        soma /= n
    soma[n == 0] = np.nan
    del n
    destino = R.temporario(nome)
    with rasterio.open(destino, "w", **{**perfil, "count": 1}) as dst:
        dst.write(soma, 1)
        dst.set_band_description(1, "elev_m")
        dst.update_tags(fonte="Copernicus GLO-90 (média por pixel CHELSA)")
    R.publicar(destino)
    print(f"  elevação: {np.nanmin(soma):.0f} a {np.nanmax(soma):.0f} m", flush=True)


def main():
    _, perfil = janela_e_perfil()
    if not R.existe(f"limites_{DOM}.tif"):
        limites(perfil)
    if not R.existe(f"dem_{DOM}.tif"):
        dem(perfil)


if __name__ == "__main__":
    main()
