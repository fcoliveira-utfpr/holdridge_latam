# -*- coding: utf-8 -*-
"""Reconstrói as overviews de assets do Release (baixa para _tmp, regrava como COG, sobe com --clobber, apaga).
Uso: python refazer_overviews.py [--cat] nome1.tif nome2.tif ...   (--cat = mapa de categorias: moda)"""
import sys

import requests
import rasterio
from rasterio.shutil import copy as rio_copy

import release as R


def refazer(nome, categorico):
    bruto = R.temporario("orig_" + nome)
    with requests.get(R.url(nome), stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(bruto, "wb") as f:
            for parte in r.iter_content(1 << 22):
                f.write(parte)
    perfil = R.PERFIL_COG_CAT if categorico else R.PERFIL_COG
    with rasterio.open(bruto) as s:
        pred = 3 if s.dtypes[0] == "float32" else 2
    destino = R.temporario(nome)
    rio_copy(bruto, destino, driver="COG", **{**{k: v for k, v in perfil.items() if k != "driver"},
                                             "predictor": pred, "overviews": "IGNORE_EXISTING"})
    bruto.unlink()
    R.publicar(destino)


if __name__ == "__main__":
    cat = "--cat" in sys.argv
    for n in [a for a in sys.argv[1:] if a != "--cat"]:
        refazer(n, cat)
