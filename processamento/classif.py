# -*- coding: utf-8 -*-
"""Full Holdridge classification on pixel vectors (12, N), in blocks, with agrometeorologiapy (≥ 1.3.0:
`altitude`, `geada`, `regra_difusa`; ≥ 1.4.0: `metodo_hexagono`, thermal BT; ≥ 1.5.0: `regiao_por`, BT0c/BTef),
plus a mode filter and the exact pixel area.

The library API and its output keys are in Portuguese (id, regiao, faixa, classe...); they are kept as is."""
import numpy as np
import agrometeorologiapy as amp
from scipy.ndimage import uniform_filter

import config as C

EARTH_R_KM = 6371.0088
HD_INT = ["id", "regiao", "faixa"]
HD_FLOAT = ["biotemperatura", "biotemperatura_termica", "biotemperatura_nivel_mar", "P_anual", "ETP_anual", "razao_ETP",
            "biotemperatura_nivel_mar_corrigida", "biotemperatura_efetiva"]   # last two: library >= 1.5.0


def _blocks(n):
    for i in range(0, n, C.BLOCK):
        yield slice(i, min(i + C.BLOCK, n))


def zone_code(id38, region, belt):
    """Hierarchical code of the full zone: id38*100 + region*10 + belt (0 = no data)."""
    return np.where(id38 > 0, id38.astype("uint16") * 100 + region * 10 + belt, 0).astype("uint16")


def holdridge(T, P, lat, elev, frost=None, PET=None, fuzzy=C.FUZZY, method=C.HEXAGON_METHOD, region_by=C.REGION_BY):
    """T, P (12, N); lat, elev (N,). Returns a dict of (N,) vectors + 'zona' (hierarchical code)
    and a dict code -> (class pt, class en) with the names found."""
    n = T.shape[1]
    out = {k: np.zeros(n, "uint8") for k in HD_INT}
    out.update({k: np.full(n, np.nan, "float32") for k in HD_FLOAT})
    names = {}
    for s in _blocks(n):
        r = amp.classificacao_holdridge_grade(
            T[:, s], P[:, s], lat[s], ETP=None if PET is None else PET[:, s],
            geada=None if frost is None else frost[s], altitude=elev[s], regra_difusa=fuzzy,
            metodo_hexagono=method, regiao_por=region_by)
        for k in out:
            if k in r:                       # 'centroide' does not return the thermal/effective BT keys
                out[k][s] = r[k]
        code = zone_code(r["id"], r["regiao"], r["faixa"])
        for c, i in zip(*np.unique(code, return_index=True)):
            if c and c not in names:
                names[int(c)] = (str(r["classe"][i]), str(r["classe_en"][i]))
    out["zona"] = zone_code(out["id"], out["regiao"], out["faixa"])
    return out, names


def mode_filter(codes, radius=1):
    """Mode in a (2*radius+1)^2 window (= GEE focalMode); 0 = no data, does not vote; a tie keeps the
    original if it is among the tied codes. Same as climate_paraguay."""
    codes = np.asarray(codes)
    size = 2 * radius + 1
    best_count = np.zeros(codes.shape, "float32")
    best_code = np.zeros(codes.shape, codes.dtype)
    for c in np.unique(codes):
        if c == 0:
            continue
        count = np.round(uniform_filter((codes == c).astype("float32"), size=size, mode="constant") * size ** 2)
        wins = (count > best_count) | ((count == best_count) & (codes == c))
        best_count = np.where(wins, count, best_count)
        best_code = np.where(wins, c, best_code)
    return np.where(codes == 0, 0, best_code).astype(codes.dtype)


def latitudes(transform, shape):
    lat = transform.f + transform.e * (np.arange(shape[0]) + 0.5)
    return np.broadcast_to(lat[:, None], shape)


def area_km2(transform, shape):
    """Exact area of each lat/lon pixel on the authalic sphere (km²): R² Δλ |sin φ2 − sin φ1|."""
    lat_n = transform.f + transform.e * np.arange(shape[0])
    lat_s = lat_n + transform.e
    a = EARTH_R_KM ** 2 * np.radians(abs(transform.a)) * np.abs(np.sin(np.radians(lat_n)) - np.sin(np.radians(lat_s)))
    return np.broadcast_to(a[:, None].astype("float32"), shape)
