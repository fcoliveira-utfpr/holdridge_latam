# -*- coding: utf-8 -*-
"""Limites (GADM 4.1, níveis 0 e 1) e elevação (Copernicus GLO-90) na grade nativa do CHELSA.

Tudo lido remotamente (/vsicurl/); nada pesado fica na máquina:
  Release: limites_<dom>.tif  (banda 1 = índice do país, banda 2 = índice da unidade de 1º nível; 0 = fora)
           dem_<dom>.tif      (elevação média do GLO-90 em cada pixel CHELSA, m)
  Git:     dados/unidades_<dom>.csv (índices → GID/nomes) e dados/adm1_<dom>.geojson (simplificado, para mapas)

Ilhas oceânicas ficam fora (D1): partes de polígono com centroide em config.ILHAS_EXCLUIR são removidas.
Rasterização com all_touched=True (padrão da série).
"""
import math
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


def sem_ilhas(gdf):
    """Remove partes de polígono cujo centroide cai numa caixa de C.ILHAS_EXCLUIR ou fora do bbox."""
    caixas = [box(*b) for b in C.ILHAS_EXCLUIR.values()]
    dominio = box(C.OESTE, C.SUL, C.LESTE, C.NORTE)
    partes = gdf.explode(index_parts=False)
    cent = partes.geometry.representative_point()
    manter = cent.within(dominio) & ~np.any([cent.within(b) for b in caixas], axis=0)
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
    p = {**perfil, "count": 2, "dtype": "uint16", "nodata": 0, "predictor": 2}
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


def _tile(lat, lon, perfil):
    url = DEM_URL.format(ns="N" if lat >= 0 else "S", lat=abs(lat), ew="E" if lon >= 0 else "W", lon=abs(lon))
    dst = np.full((perfil["height"], perfil["width"]), np.nan, "float32")
    try:
        with rasterio.Env(**R.GDAL_ENV), rasterio.open("/vsicurl/" + url) as src:
            reproject(rasterio.band(src, 1), dst, dst_transform=perfil["transform"], dst_crs=perfil["crs"],
                      dst_nodata=np.nan, resampling=Resampling.average)
    except rasterio.errors.RasterioIOError:
        return None                     # tile inexistente (oceano)
    return dst if np.isfinite(dst).any() else None


def dem(perfil):
    nome = f"dem_{DOM}.tif"
    lats = range(math.floor(C.SUL), math.ceil(C.NORTE))
    lons = range(math.floor(C.OESTE), math.ceil(C.LESTE))
    tiles = [(la, lo) for la in lats for lo in lons]
    print(f"DEM GLO-90: {len(tiles)} tiles candidatos...", flush=True)
    soma = np.zeros((perfil["height"], perfil["width"]), "float64")
    n = np.zeros(soma.shape, "uint8")
    with ThreadPoolExecutor(8) as ex:
        for d in ex.map(lambda t: _tile(*t, perfil), tiles):
            if d is None:
                continue
            ok = np.isfinite(d)
            soma[ok] += d[ok]
            n[ok] += 1
    elev = np.where(n > 0, soma / np.maximum(n, 1), np.nan).astype("float32")
    destino = R.temporario(nome)
    with rasterio.open(destino, "w", **{**perfil, "count": 1}) as dst:
        dst.write(elev, 1)
        dst.set_band_description(1, "elev_m")
        dst.update_tags(fonte="Copernicus GLO-90 (média por pixel CHELSA)")
    R.publicar(destino)
    print(f"  elevação: {np.nanmin(elev):.0f} a {np.nanmax(elev):.0f} m", flush=True)


def main():
    _, perfil = janela_e_perfil()
    if not R.existe(f"limites_{DOM}.tif"):
        limites(perfil)
    if not R.existe(f"dem_{DOM}.tif"):
        dem(perfil)


if __name__ == "__main__":
    main()
