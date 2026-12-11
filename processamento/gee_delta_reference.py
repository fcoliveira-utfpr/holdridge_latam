# -*- coding: utf-8 -*-
"""Delta method for the reference normal 1961–1990 (plan §3.4 A, D4): monthly anomalies 1961–90 − 1991–2020 from
TerraClimate (Abatzoglou et al. 2018; IDAHO_EPSCOR/TERRACLIMATE, 1958–), added to the CHELSA 1991–2020 normal at 1 km
by p02_normals.read_monthly_normal(var, month, "reference").

Per month m, on the 0.1° grid of p04b (C.WEST/C.NORTH origin):
  tas     Δ = mean((tmmx + tmmn)/2)_6190 − mean(...)_9120           (°C, additive)
  tasmin  Δ = mean(tmmn)_6190 − mean(tmmn)_9120                      (°C, additive)
  pr      r = (mean(pr)_6190 + P_FLOOR) / (mean(pr)_9120 + P_FLOOR)  (ratio, clipped to [R_MIN, R_MAX])
Computed in Earth Engine (D16, project mapbiomas-brazil), fetched with computePixels (no export queue). Ocean/no-data
cells are filled with the nearest land value so coastal 1 km pixels get an anomaly.

Release: delta_<dom>_<var>_1961_1990.tif — 12 bands float32 (m01..m12), tags with the method.
Usage: HOLDRIDGE_DOMAIN=LATAM python gee_delta_reference.py
"""
import numpy as np
import rasterio
from rasterio.transform import from_origin
from scipy.ndimage import distance_transform_edt

import config as C
import release as R

DOM = C.DOMAIN.lower()
RES = 0.1
REF, CUR = C.PERIODS["reference"], C.PERIODS["current"]
P_FLOOR = 10.0          # mm/month: keeps the ratio stable in very dry months
R_MIN, R_MAX = 0.25, 4.0
VARS = ("tas", "tasmin", "pr")


def delta_name(var):
    return f"delta_{DOM}_{var}_{REF[0]}_{REF[1]}.tif"


def grid():
    w = int(round((C.EAST - C.WEST) / RES))
    h = int(round((C.NORTH - C.SOUTH) / RES))
    return w, h, from_origin(C.WEST, C.NORTH, RES, RES)


def _clim(ee, var, years, m):
    tc = (ee.ImageCollection("IDAHO_EPSCOR/TERRACLIMATE")
          .filterDate(f"{years[0]}-01-01", f"{years[1] + 1}-01-01").filter(ee.Filter.calendarRange(m, m, "month")))
    if var == "tas":
        tc = tc.map(lambda i: i.select("tmmx").add(i.select("tmmn")).multiply(0.05))
    elif var == "tasmin":
        tc = tc.map(lambda i: i.select("tmmn").multiply(0.1))
    else:
        tc = tc.select("pr")
    return tc.mean()


def anomaly(ee, var):
    w, h, tr = grid()
    bands = []
    for m in range(1, 13):
        a, b = _clim(ee, var, REF, m), _clim(ee, var, CUR, m)
        d = (a.subtract(b) if var != "pr" else
             a.add(P_FLOOR).divide(b.add(P_FLOOR)).clamp(R_MIN, R_MAX))
        bands.append(d.rename(f"m{m:02d}").toFloat())
    out = np.empty((12, h, w), "float32")
    for k in range(0, 12, 4):                     # 4 bands per request (< 48 MB)
        img = ee.Image.cat(bands[k:k + 4]).unmask(-9999)
        arr = ee.data.computePixels({
            "expression": img, "fileFormat": "NUMPY_NDARRAY",
            "grid": {"dimensions": {"width": w, "height": h},
                     "affineTransform": {"scaleX": RES, "shearX": 0, "translateX": C.WEST,
                                         "shearY": 0, "scaleY": -RES, "translateY": C.NORTH},
                     "crsCode": "EPSG:4326"}})
        for j, name in enumerate(arr.dtype.names):
            out[k + j] = arr[name]
    out[out <= -9998] = np.nan
    for m in range(12):                           # nearest land value into ocean/no-data cells
        bad = ~np.isfinite(out[m])
        idx = distance_transform_edt(bad, return_distances=False, return_indices=True)
        out[m] = out[m][tuple(idx)]
    return out, tr


def main():
    import ee
    ee.Initialize(project="mapbiomas-brazil")
    for var in VARS:
        name = delta_name(var)
        if R.exists(name):
            print(f"{name}: already in the Release")
            continue
        d, tr = anomaly(ee, var)
        print(f"{var}: Δ range {np.nanmin(d):.2f} … {np.nanmax(d):.2f}; domain mean by month "
              + " ".join(f"{np.nanmean(d[m]):+.2f}" for m in range(12)), flush=True)
        path = R.temp_path(name)
        with rasterio.open(path, "w", driver="GTiff", width=d.shape[2], height=d.shape[1], count=12,
                           dtype="float32", crs="EPSG:4326", transform=tr, compress="deflate", predictor=3,
                           tiled=True, blockxsize=256, blockysize=256) as dst:
            dst.write(d)
            for m in range(12):
                dst.set_band_description(m + 1, f"m{m + 1:02d}")
            dst.update_tags(source="TerraClimate (IDAHO_EPSCOR/TERRACLIMATE) via Earth Engine",
                            kind="ratio" if var == "pr" else "difference", reference=f"{REF[0]}-{REF[1]}",
                            base=f"{CUR[0]}-{CUR[1]}",
                            method=(f"(P_ref + {P_FLOOR})/(P_base + {P_FLOOR}), clipped to [{R_MIN}, {R_MAX}]"
                                    if var == "pr" else "mean_ref - mean_base"))
        R.publish(path)


if __name__ == "__main__":
    main()
