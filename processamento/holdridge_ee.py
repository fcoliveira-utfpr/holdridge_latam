# -*- coding: utf-8 -*-
"""Full Holdridge classification in Google Earth Engine (ee.Image), a line-by-line port of
agrometeorologiapy.holdridge_classification_grid with hex_method='bands' (D9), frost given, fuzzy rule and
region_by 'corrected' or 'thermal'. Basis of the GEE app and of the V3 parity test (v03_gee_parity.py).

Inputs (ee.Image): T and P with 12 bands (°C, mm/month), elev (m), frost (1 = frost, 0 = none), lat (degrees).
Output: bands zona (id38*100 + region*10 + belt), id38, regiao, faixa, biotemperatura, razao_ETP.
"""
import math

import ee

PET_FACTOR = 58.93
CRITICAL_LINE = 12 * 2 ** 0.5
LAPSE = 6.0
REGION_LIMITS = [1.5, 3.0, 6.0, 12.0, 24.0]
FUZZY_LIMITS_BANDS = [1.68, 3.36, 6.72, 13.44, 24.0]
# (id, row, log2 P_min, log2 ratio_min) of the non-subtropical hexagons, in the library's order (argmin = first)
_HEX = {
    2: (1.5, 62.5, 1), 3: (1.5, 125, 0.5), 4: (1.5, 250, 0.25), 5: (1.5, 500, 0.125),
    6: (3, 62.5, 2), 7: (3, 125, 1), 8: (3, 250, 0.5), 9: (3, 500, 0.25), 10: (3, 1000, 0.125),
    11: (6, 62.5, 4), 12: (6, 125, 2), 13: (6, 250, 1), 14: (6, 500, 0.5), 15: (6, 1000, 0.25), 16: (6, 2000, 0.125),
    17: (12, 62.5, 8), 18: (12, 125, 4), 19: (12, 250, 2), 20: (12, 500, 1), 21: (12, 1000, 0.5),
    22: (12, 2000, 0.25), 23: (12, 4000, 0.125),
    31: (24, 62.5, 16), 32: (24, 125, 8), 33: (24, 250, 4), 34: (24, 500, 2), 35: (24, 1000, 1),
    36: (24, 2000, 0.5), 37: (24, 4000, 0.25), 38: (24, 8000, 0.125),
}


def _row_of(k):
    return 2 if k <= 5 else 3 if k <= 10 else 4 if k <= 16 else 5 if k <= 23 else 6 if k <= 30 else 7


def _row(bt, limits, warm):
    """1 + number of limits <= bt (np.digitize); 6 → 7 (tropical); 5 and not warm → 6 (subtropical)."""
    r = ee.Image(1)
    for L in limits:
        r = r.add(bt.gte(L))
    r = r.where(r.eq(6), 7)
    return r.where(r.eq(5).And(warm.Not()), 6)


def _mean12(img):
    return img.reduce(ee.Reducer.mean())


def holdridge(T, P, elev, frost, lat, fuzzy=True, region_by="corrected", correction_threshold=24.0):
    T, P = ee.Image(T).toDouble(), ee.Image(P).toDouble()
    alat = ee.Image(lat).abs().toDouble()
    frost = ee.Image(frost).neq(0)

    # corrected biotemperature (Holdridge 1967): PET and PET ratio
    corr = alat.multiply(0.03).multiply(T.subtract(24).pow(2)).where(T.lte(correction_threshold), 0)
    tb = T.subtract(corr)
    biotemp = _mean12(tb.where(tb.lt(0).Or(tb.gt(30)), 0))

    t0 = T.add(ee.Image(elev).toDouble().multiply(LAPSE / 1000))
    bt_thermal = _mean12(T.clamp(0, 30))
    bt0_thermal = _mean12(t0.clamp(0, 30))
    if region_by == "corrected":
        t = t0.max(0)
        a = alat.multiply(0.03)
        x_peak = ee.Image(1).divide(a.max(1e-12).multiply(2))      # lat 0: no peak (library: inf)
        x = t.subtract(24).max(0).min(x_peak)
        f = t.where(t.gt(24), x.pow(2).multiply(a).multiply(-1).add(x).add(24))
        bt0c = _mean12(f.clamp(0, 30))
    else:
        bt0c = bt0_thermal

    limits0 = FUZZY_LIMITS_BANDS if fuzzy else REGION_LIMITS
    row_thermal = _row(bt_thermal, REGION_LIMITS, frost)
    row0 = _row(bt0c, limits0, frost)
    region = row0.max(row_thermal.min(_row(bt0c, REGION_LIMITS, frost)))
    row_belt = _row(bt_thermal, REGION_LIMITS, bt_thermal.lt(CRITICAL_LINE).Or(frost))
    in56 = lambda im: im.eq(5).Or(im.eq(6))  # noqa: E731
    row_belt = row_belt.where(in56(region).And(in56(row_belt)), region)
    row = row_belt.min(region)
    belt = row_belt.where(row_belt.gte(region), 0)
    subtropical = row.eq(6)

    p_annual = P.reduce(ee.Reducer.sum())
    pet = biotemp.multiply(PET_FACTOR)
    p_safe = p_annual.max(1)
    ratio = pet.divide(p_safe)
    lp = p_safe.log().divide(math.log(2))
    lr = ratio.max(1e-6).log().divide(math.log(2))
    hrow = row.where(row.eq(6), 5)
    best_d, best_id = ee.Image(1e300), ee.Image(0)
    for k, (_, pmin, rmin) in _HEX.items():
        cp, cr = math.log2(pmin) + 0.5, math.log2(rmin) + 0.5
        d = lp.subtract(cp).pow(2).add(lr.subtract(cr).pow(2))
        d = d.where(hrow.neq(_row_of(k)), 1e300)
        upd = d.lt(best_d)
        best_id = best_id.where(upd, k)
        best_d = best_d.where(upd, d)
    zone = best_id.where(best_id.gte(17).And(best_id.lte(23)).And(subtropical), best_id.add(7))
    zone = zone.where(row.eq(1), 1)
    code = zone.multiply(100).add(region.multiply(10)).add(belt)
    return ee.Image.cat([code.rename("zona"), zone.rename("id38"), region.rename("regiao"), belt.rename("faixa"),
                         biotemp.rename("biotemperatura"), ratio.rename("razao_ETP"),
                         bt_thermal.rename("bt_termica"), bt0c.rename("bt0c")]).toDouble()
