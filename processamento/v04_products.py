# -*- coding: utf-8 -*-
"""V4 (between products): the same classification run on other climate products, at a common 0.05° grid.

Products (monthly normals; Earth Engine, D16, fetched with computePixels on the 0.05° grid):
  CHELSA          the project's 1991–2020 normals (Release COGs) averaged to 0.05° (reference)
  TerraClimate    IDAHO_EPSCOR/TERRACLIMATE, 1991–2020, T = (tmmx + tmmn)/2, P = pr
  ERA5-Land       ECMWF/ERA5_LAND/MONTHLY_AGGR, 1991–2020, temperature_2m, total_precipitation_sum
  CHIRPS+CHELSA-T UCSB-CHG/CHIRPS/PENTAD P (1991–2020, 50° S–50° N; CHELSA P south of 50° S) with CHELSA T
  WorldClim 1.4   WORLDCLIM/V1/MONTHLY (≈1960–1990 normals: the only WorldClim in the catalogue; period differs)
ERA5-Land (0.1°) is used as is: its smoothed orography makes the mountains warmer, part of what V4 measures.
Common to all: elevation (DEM mean), latitude, and frost = frost-day map (p04b) averaged to 0.05° ≥ 0.5 d/yr.
Classification: classif.holdridge (library, same options as p04).

Comparison of each product × CHELSA, on land pixels, for the full zone and per axis (thermal class T at the site,
humidity province, region, belt): agreement, Cohen's kappa, Pontius & Millones (2011) quantity and allocation
disagreement; ensemble (all products) per-pixel Shannon entropy of the zone. Also CHELSA 0.05° × the 1 km map
aggregated by mode (scale effect).
Cache: dados_brutos/v04_cache/<product>.npz (T, P). Release: v04_products_{agreement,country}.csv,
v04_zones_005deg.tif (one band per product + entropy).
Usage: HOLDRIDGE_DOMAIN=LATAM python v04_products.py
"""
import numpy as np
import pandas as pd
import rasterio
from rasterio.enums import Resampling
from rasterio.transform import from_origin

import classif as K
import config as C
import release as R
from p02_normals import monthly_normal_name

DOM = C.DOMAIN.lower()
RES = 0.05
Y0, Y1 = C.PERIODS["current"]
CACHE = C.RAW_DIR / "v04_cache"
PRODUCTS = ["CHELSA", "TerraClimate", "ERA5-Land", "CHIRPS+CHELSA-T", "WorldClim1.4"]


def grid():
    w = int(round((C.EAST - C.WEST) / RES))
    h = int(round((C.NORTH - C.SOUTH) / RES))
    return w, h, from_origin(C.WEST, C.NORTH, RES, RES)


def _read_avg(name, band=1, resampling=Resampling.average):
    w, h, _ = grid()
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(name)) as s:
        a = R.retry(s.read, band, out_shape=(h, w), resampling=resampling, masked=True)
        tags = s.tags()
    a = a.astype("float32").filled(np.nan)
    return a * float(tags.get(R.SCALE_TAG, 1)), tags


# --- inputs -----------------------------------------------------------------------------------------
def chelsa():
    f = CACHE / "CHELSA.npz"
    if f.exists():
        return dict(np.load(f))
    T = np.stack([_read_avg(monthly_normal_name("tas", m))[0] for m in range(1, 13)])
    P = np.stack([_read_avg(monthly_normal_name("pr", m))[0] for m in range(1, 13)])
    np.savez_compressed(f, T=T, P=P)
    return dict(T=T, P=P)


def _pixels(ee, img):
    w, h, _ = grid()
    out = []
    names = img.bandNames().getInfo()
    for k in range(0, len(names), 3):         # ≤ 48 MB per request
        part = img.select(names[k:k + 3]).unmask(-9999).toFloat()
        for t in range(5):
            try:
                arr = ee.data.computePixels({
                    "expression": part, "fileFormat": "NUMPY_NDARRAY",
                    "grid": {"dimensions": {"width": w, "height": h},
                             "affineTransform": {"scaleX": RES, "shearX": 0, "translateX": C.WEST,
                                                 "shearY": 0, "scaleY": -RES, "translateY": C.NORTH},
                             "crsCode": "EPSG:4326"}})
                break
            except ee.EEException as e:
                print(f"  retry {t + 1}: {str(e)[:80]}", flush=True)
                if t == 4:
                    raise
        out += [arr[n] for n in arr.dtype.names]
    a = np.stack(out).astype("float32")
    a[a <= -9998] = np.nan
    return a


def gee_product(name):
    f = CACHE / f"{name}.npz"
    if f.exists():
        return dict(np.load(f))
    import ee
    ee.Initialize(project="mapbiomas-brazil")
    d0, d1 = f"{Y0}-01-01", f"{Y1 + 1}-01-01"
    T = P = None
    if name == "TerraClimate":
        ic = ee.ImageCollection("IDAHO_EPSCOR/TERRACLIMATE").filterDate(d0, d1)
        t = [ic.filter(ee.Filter.calendarRange(m, m, "month"))
             .map(lambda i: i.select("tmmx").add(i.select("tmmn")).multiply(0.05)).mean() for m in range(1, 13)]
        p = [ic.filter(ee.Filter.calendarRange(m, m, "month")).select("pr").mean() for m in range(1, 13)]
    elif name == "ERA5-Land":
        ic = ee.ImageCollection("ECMWF/ERA5_LAND/MONTHLY_AGGR").filterDate(d0, d1)
        t = [ic.filter(ee.Filter.calendarRange(m, m, "month")).select("temperature_2m").mean().subtract(273.15)
             for m in range(1, 13)]
        p = [ic.filter(ee.Filter.calendarRange(m, m, "month")).select("total_precipitation_sum").mean()
             .multiply(1000) for m in range(1, 13)]
    elif name == "CHIRPS+CHELSA-T":
        ic = ee.ImageCollection("UCSB-CHG/CHIRPS/PENTAD").filterDate(d0, d1)
        n_years = Y1 - Y0 + 1
        p = [ic.filter(ee.Filter.calendarRange(m, m, "month")).select("precipitation").sum().divide(n_years)
             for m in range(1, 13)]
        t = None
    elif name == "WorldClim1.4":
        ic = ee.ImageCollection("WORLDCLIM/V1/MONTHLY")
        t = [ic.filter(ee.Filter.eq("month", m)).first().select("tavg").multiply(0.1) for m in range(1, 13)]
        p = [ic.filter(ee.Filter.eq("month", m)).first().select("prec") for m in range(1, 13)]
    if t is not None:
        T = _pixels(ee, ee.Image.cat([x.rename(f"t{m:02d}") for m, x in enumerate(t, 1)]))
    P = _pixels(ee, ee.Image.cat([x.rename(f"p{m:02d}") for m, x in enumerate(p, 1)]))
    out = {"P": P} if T is None else {"T": T, "P": P}
    np.savez_compressed(f, **out)
    return out


# --- comparison --------------------------------------------------------------------------------------
def compare(a, b, w):
    """a, b: class arrays; w: pixel areas. Agreement, kappa, quantity and allocation disagreement (%)."""
    cls = np.union1d(np.unique(a), np.unique(b))
    ia, ib = np.searchsorted(cls, a), np.searchsorted(cls, b)
    m = np.zeros((len(cls), len(cls)))
    np.add.at(m, (ia, ib), w)
    m /= m.sum()
    po = np.trace(m)
    pa, pb = m.sum(1), m.sum(0)
    pe = (pa * pb).sum()
    q = 0.5 * np.abs(pa - pb).sum()
    return dict(agreement=100 * po, kappa=(po - pe) / (1 - pe), quantity=100 * q, allocation=100 * (1 - po - q))


def axes(z):
    id38, reg, belt = z // 100, z // 10 % 10, z % 10
    from agrometeorologiapy.en.climate_classification import _HOLDRIDGE_HEXAGONS
    lr = np.full(40, -9.0)
    for k, v in _HOLDRIDGE_HEXAGONS.items():
        lr[k] = np.log2(v[3])
    return {"zone": z, "thermal": np.where(belt == 0, reg, belt), "humidity": lr[id38], "region": reg, "belt": belt}


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    w, h, tr = grid()
    elev, _ = _read_avg(f"dem_{DOM}.tif")
    frost_d, _ = _read_avg("frost_days_latam_1991_2020.tif")
    lim, _ = _read_avg(f"limites_{DOM}.tif", 1, Resampling.mode)
    z1km, _ = _read_avg(f"holdridge_{DOM}_1991_2020.tif", 1, Resampling.mode)
    land = (lim > 0) & np.isfinite(elev) & (z1km > 0)
    lat = np.broadcast_to((tr.f + tr.e * (np.arange(h) + 0.5))[:, None], (h, w))
    area = np.broadcast_to(K.area_km2(tr, (h, 1)), (h, w))
    ch = chelsa()
    data = {"CHELSA": ch}
    for p in PRODUCTS[1:]:
        print(f"{p}...", flush=True)
        data[p] = gee_product(p)
    data["CHIRPS+CHELSA-T"]["T"] = ch["T"]
    south = ~np.isfinite(data["CHIRPS+CHELSA-T"]["P"])
    data["CHIRPS+CHELSA-T"]["P"] = np.where(south, ch["P"], data["CHIRPS+CHELSA-T"]["P"])
    zones = {}
    for p in PRODUCTS:
        T, P = data[p]["T"], data[p]["P"]
        ok = land & np.all(np.isfinite(T), 0) & np.all(np.isfinite(P), 0)
        idx = np.flatnonzero(ok)
        r, _ = K.holdridge(T.reshape(12, -1)[:, idx], np.maximum(P, 0).reshape(12, -1)[:, idx], lat.ravel()[idx],
                           elev.ravel()[idx], frost=(frost_d.ravel()[idx] >= C.FROST_THRESHOLD))
        z = np.zeros(h * w, "uint16")
        z[idx] = r["zona"]
        zones[p] = z.reshape(h, w)
        print(f"  {p}: {ok.sum():,} px classified", flush=True)
    common = land & np.all([zones[p] > 0 for p in PRODUCTS], 0)
    wts = area[common]
    rows = []
    ref = axes(zones["CHELSA"][common].astype(int))
    for p in PRODUCTS[1:] + ["CHELSA 1 km (mode)"]:
        zz = z1km[common].astype(int) if p.startswith("CHELSA 1 km") else zones[p][common].astype(int)
        ax = axes(zz)
        for k in ref:
            rows.append(dict(product=p, axis=k, **compare(ref[k], ax[k], wts)))
    ag = pd.DataFrame(rows)
    # ensemble entropy of the zone over the products
    st = np.stack([zones[p][common] for p in PRODUCTS])
    ent = np.zeros(st.shape[1])
    for c in np.unique(st):
        f = (st == c).mean(0)
        ent -= np.where(f > 0, f * np.log2(np.where(f > 0, f, 1)), 0)
    ag = pd.concat([ag, pd.DataFrame([dict(product="ensemble", axis="zone entropy (bits, area mean)",
                                           agreement=np.average(ent, weights=wts))])], ignore_index=True)
    # per country, zone agreement of each product with CHELSA
    units = pd.read_csv(C.ROOT / "dados" / f"unidades_{DOM}.csv")
    country = units.drop_duplicates("id_pais").set_index("id_pais").GID_0
    pais = lim[common].astype(int)
    crow = []
    for p in PRODUCTS[1:]:
        same = zones[p][common] == zones["CHELSA"][common]
        for c in np.unique(pais):
            m = pais == c
            crow.append(dict(product=p, GID_0=country.get(c, c), area_km2=wts[m].sum(),
                             zone_agreement=100 * np.average(same[m], weights=wts[m])))
    cdf = pd.DataFrame(crow).pivot_table(index=["GID_0"], columns="product", values="zone_agreement")
    R.write_csv(ag, "v04_products_agreement.csv")
    R.write_csv(cdf.reset_index(), "v04_products_country.csv")
    entmap = np.full((h, w), np.nan, "float32")
    entmap[common] = ent
    tmp = R.temp_path("v04_zones_005deg.tif")
    with rasterio.open(tmp, "w", driver="GTiff", width=w, height=h, count=len(PRODUCTS) + 1, dtype="float32",
                       crs="EPSG:4326", transform=tr, compress="deflate", nodata=0) as d:
        for i, p in enumerate(PRODUCTS, 1):
            d.write(zones[p].astype("float32"), i)
            d.set_band_description(i, p)
        d.write(entmap, len(PRODUCTS) + 1)
        d.set_band_description(len(PRODUCTS) + 1, "entropy_bits")
    R.publish(tmp)
    with pd.option_context("display.width", 200, "display.float_format", "{:.2f}".format):
        print(ag.to_string(index=False))
        print(cdf.round(1).sort_index().to_string())


if __name__ == "__main__":
    main()
