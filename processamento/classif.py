# -*- coding: utf-8 -*-
"""Holdridge completo sobre vetores de pixels (12, N), em blocos, com a agrometeorologiapy (≥ 1.3.0:
`altitude`, `geada`, `regra_difusa`; ≥ 1.4.0: `metodo_hexagono`, BT térmica; ≥ 1.5.0: `regiao_por`, BT0c/BTef), filtro de moda e área exata dos pixels."""
import numpy as np
import agrometeorologiapy as amp
from scipy.ndimage import uniform_filter

import config as C

R_TERRA_KM = 6371.0088
HD_INT = ["id", "regiao", "faixa"]
HD_FLOAT = ["biotemperatura", "biotemperatura_termica", "biotemperatura_nivel_mar", "P_anual", "ETP_anual", "razao_ETP",
            "biotemperatura_nivel_mar_corrigida", "biotemperatura_efetiva"]   # last two: library >= 1.5.0


def _blocos(n):
    for i in range(0, n, C.BLOCO):
        yield slice(i, min(i + C.BLOCO, n))


def codigo_zona(id38, regiao, faixa):
    """Código hierárquico da zona completa: id38*100 + região*10 + faixa (0 = sem dado)."""
    return np.where(id38 > 0, id38.astype("uint16") * 100 + regiao * 10 + faixa, 0).astype("uint16")


def holdridge(T, P, lat, elev, geada=None, PET=None, fuzzy=C.FUZZY, metodo=C.METODO_HEXAGONO, regiao_por=C.REGIAO_POR):
    """T, P (12, N); lat, elev (N,). Retorna dict de vetores (N,) + 'zona' (código hierárquico)
    e um dict código -> (classe pt, classe en) com os nomes encontrados."""
    n = T.shape[1]
    out = {k: np.zeros(n, "uint8") for k in HD_INT}
    out.update({k: np.full(n, np.nan, "float32") for k in HD_FLOAT})
    nomes = {}
    for s in _blocos(n):
        r = amp.classificacao_holdridge_grade(
            T[:, s], P[:, s], lat[s], ETP=None if PET is None else PET[:, s],
            geada=None if geada is None else geada[s], altitude=elev[s], regra_difusa=fuzzy,
            metodo_hexagono=metodo, regiao_por=regiao_por)
        for k in out:
            out[k][s] = r[k]
        cod = codigo_zona(r["id"], r["regiao"], r["faixa"])
        for c, i in zip(*np.unique(cod, return_index=True)):
            if c and c not in nomes:
                nomes[int(c)] = (str(r["classe"][i]), str(r["classe_en"][i]))
    out["zona"] = codigo_zona(out["id"], out["regiao"], out["faixa"])
    return out, nomes


def filtro_moda(codigos, raio=1):
    """Moda numa janela (2*raio+1)^2 (= focalMode do GEE); 0 = sem dado, não vota; empate mantém o
    original se ele estiver entre os empatados. Igual ao climate_paraguay."""
    codigos = np.asarray(codigos)
    tam = 2 * raio + 1
    melhor_cont = np.zeros(codigos.shape, "float32")
    melhor_cod = np.zeros(codigos.shape, codigos.dtype)
    for c in np.unique(codigos):
        if c == 0:
            continue
        cont = np.round(uniform_filter((codigos == c).astype("float32"), size=tam, mode="constant") * tam ** 2)
        ganha = (cont > melhor_cont) | ((cont == melhor_cont) & (codigos == c))
        melhor_cont = np.where(ganha, cont, melhor_cont)
        melhor_cod = np.where(ganha, c, melhor_cod)
    return np.where(codigos == 0, 0, melhor_cod).astype(codigos.dtype)


def latitudes(transform, forma):
    lat = transform.f + transform.e * (np.arange(forma[0]) + 0.5)
    return np.broadcast_to(lat[:, None], forma)


def area_km2(transform, forma):
    """Área exata de cada pixel lat/lon na esfera autálica (km²): R² Δλ |sen φ2 − sen φ1|."""
    lat_n = transform.f + transform.e * np.arange(forma[0])
    lat_s = lat_n + transform.e
    a = R_TERRA_KM ** 2 * np.radians(abs(transform.a)) * np.abs(np.sin(np.radians(lat_n)) - np.sin(np.radians(lat_s)))
    return np.broadcast_to(a[:, None].astype("float32"), forma)
