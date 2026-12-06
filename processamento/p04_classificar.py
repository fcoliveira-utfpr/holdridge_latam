# -*- coding: utf-8 -*-
"""Zonas de vida de Holdridge (classificação completa) na normal CHELSA 1991–2020.

Entradas (Release, lidas por /vsicurl/): normais tas/pr, dem_<dom>.tif, limites_<dom>.tif.
ETP de Holdridge (58,93 × BT; ETP Penman-Monteith fica para a sensibilidade, V8). Geada: por ora a linha
crítica de temperatura (geada=None); a máscara de dias de geada (p04b) entra quando existir.

Hexágono pelo método "faixas" (D9); região/faixa pela BT térmica (D10, D11); agrometeorologiapy ≥ 1.4.0.

Saídas:
  Release: holdridge_<dom>_<a0>_<a1>.tif  bandas uint16: zona (código id38*100+região*10+faixa, bruto),
           zona_moda3x3 (mapas), id38, regiao, faixa
           holdridge_vars_<dom>_<a0>_<a1>.tif  float32: biotemperatura, BT0, P_anual, ETP_anual, razao_ETP
  Git:     dados/legenda_zonas_<dom>.csv e dados/composicao_<dom>_<a0>_<a1>.csv (área por unidade × zona)
"""
import sys

import numpy as np
import pandas as pd
import rasterio

import agrometeorologiapy as amp

import classif as K
import config as C
import release as R

DOM = C.DOMINIO.lower()


def ler(nome, bandas=None):
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(nome)) as src:
        return src.read(bandas), src.profile


def main(periodo="atual"):
    a0, a1 = C.PERIODOS[periodo]
    saida = f"holdridge_{DOM}_{a0}_{a1}.tif"
    saida_vars = f"holdridge_vars_{DOM}_{a0}_{a1}.tif"
    if R.existe(saida) and R.existe(saida_vars):
        print(f"{saida}: já no release, pulando")
        return

    T, perfil = ler(C.nome_normal("tas", periodo))
    P, _ = ler(C.nome_normal("pr", periodo))
    elev, _ = ler(f"dem_{DOM}.tif", 1)
    lim, _ = ler(f"limites_{DOM}.tif")
    forma = elev.shape
    terra = (lim[1] > 0) & np.all(np.isfinite(T), 0) & np.all(np.isfinite(P), 0) & np.isfinite(elev)
    print(f"{int(terra.sum()):,} pixels de terra", flush=True)

    lat = K.latitudes(perfil["transform"], forma)
    r, nomes = K.holdridge(T[:, terra], P[:, terra], lat[terra], elev[terra])

    def grade(v, dtype, fill):
        g = np.full(forma, fill, dtype)
        g[terra] = v
        return g

    zona = grade(r["zona"], "uint16", 0)
    zona_moda = np.where(terra, K.filtro_moda(zona), 0).astype("uint16")
    bandas_int = {"zona": zona, "zona_moda3x3": zona_moda, "id38": grade(r["id"], "uint16", 0),
                  "regiao": grade(r["regiao"], "uint16", 0), "faixa": grade(r["faixa"], "uint16", 0)}
    base = {k: perfil[k] for k in ("width", "height", "crs", "transform")}

    destino = R.temporario(saida)
    with rasterio.open(destino, "w", **base, **{**R.PERFIL_COG, "predictor": 2},
                       count=len(bandas_int), dtype="uint16", nodata=0) as dst:
        for i, (k, v) in enumerate(bandas_int.items(), 1):
            dst.write(v, i)
            dst.set_band_description(i, k)
        dst.update_tags(periodo=f"{a0}-{a1}", etp="Holdridge 58.93*BT", geada="linha critica (16.97 C)",
                        fuzzy=str(C.FUZZY), metodo_hexagono=C.METODO_HEXAGONO,
                        biblioteca=amp.__version__, lapse_rate=str(C.LAPSE_RATE), codigo="id38*100+regiao*10+faixa")
    R.publicar(destino)

    destino = R.temporario(saida_vars)
    with rasterio.open(destino, "w", **base, **{**R.PERFIL_COG, "predictor": 3},
                       count=len(K.HD_FLOAT), dtype="float32", nodata=np.nan) as dst:
        for i, k in enumerate(K.HD_FLOAT, 1):
            dst.write(grade(r[k], "float32", np.nan), i)
            dst.set_band_description(i, k)
    R.publicar(destino)

    # legenda e composição (área exata, classificação bruta, sem filtro)
    leg = pd.DataFrame([(c, c // 100, (c // 10) % 10, c % 10, pt, en) for c, (pt, en) in sorted(nomes.items())],
                       columns=["codigo", "id38", "regiao", "faixa", "classe_pt", "classe_en"])
    leg.to_csv(C.RAIZ / "dados" / f"legenda_zonas_{DOM}.csv", index=False)

    area = K.area_km2(perfil["transform"], forma)
    unid = pd.read_csv(C.RAIZ / "dados" / f"unidades_{DOM}.csv")
    df = pd.DataFrame({"id_adm1": lim[1][terra], "codigo": zona[terra], "area_km2": area[terra]})
    comp = df.groupby(["id_adm1", "codigo"], as_index=False).area_km2.sum()
    comp["pct"] = 100 * comp.area_km2 / comp.groupby("id_adm1").area_km2.transform("sum")
    comp = comp.merge(unid[["id_adm1", "GID_0", "GID_1", "NAME_1"]], on="id_adm1").merge(
        leg[["codigo", "classe_pt", "classe_en"]], on="codigo")
    comp.to_csv(C.RAIZ / "dados" / f"composicao_{DOM}_{a0}_{a1}.csv", index=False, float_format="%.3f")

    tot = df.groupby("codigo").area_km2.sum().sort_values(ascending=False)
    print(f"{len(tot)} zonas completas ({len(np.unique(r['id']))} id38); área total {tot.sum():,.0f} km²")
    for c, a in tot.items():
        print(f"  {c:5d} {nomes[c][0]:<55s} {a:9,.0f} km² {100 * a / tot.sum():5.1f}%")


if __name__ == "__main__":
    main(*sys.argv[1:])
