# -*- coding: utf-8 -*-
"""Holdridge life zones (full classification) on the CHELSA normal.

Inputs (Release, read through /vsicurl/): tas/pr normals (p02), dem_<dom>.tif, limites_<dom>.tif, frost-day map (p04b).
Holdridge PET (58.93 × BT; Penman-Monteith PET is left for the sensitivity, V8). Frost: mean frost days/yr from
p04b ≥ C.FROST_THRESHOLD; without the map, the library falls back to the critical temperature line.
Hexagon by the "faixas" (belts) method (D9); region/belt by the thermal BT (D10, D11); agrometeorologiapy ≥ 1.5.2.

Processes in row stripes (STRIPE_ROWS) to fit in 8 GiB. The zone map (small) is assembled in a temporary GTiff
and converted to COG; the variables (float32, large) are written one stripe at a time (a COG that is uploaded and
deleted right away) and a .vrt in the Release joins the stripes: the disk peak is ~1 GB instead of ~8 GB.

Outputs:
  Release: holdridge_<dom>_<a0>_<a1>.tif  uint16 bands: zona (code id38*100+region*10+belt, raw),
           zona_moda3x3 (for maps), id38, regiao, faixa
           holdridge_vars_<dom>_<a0>_<a1>.vrt  mosaic of holdridge_vars_<dom>_<a0>_<a1>_rNNNNN.tif (one COG per
           row stripe, NNNNN = first row) float32 (K.HD_FLOAT): biotemperature, thermal BT, BT0, annual P,
           annual PET, PET ratio, corrected BT0, effective BT
           (runs before 07/12/2026 have a single holdridge_vars_<dom>_<a0>_<a1>.tif; see release.vrt_or_tif)
  Git:     dados/legenda_zonas_<dom>.csv and dados/composicao_<dom>_<a0>_<a1>.csv (area per unit × zone)

Usage: HOLDRIDGE_DOMAIN=LATAM python p04_classify.py [period]
"""
import os
import sys
import time
from xml.sax.saxutils import escape

import agrometeorologiapy as amp
import numpy as np
import pandas as pd
import rasterio
from rasterio.shutil import copy as rio_copy
from rasterio.windows import Window, bounds, from_bounds

import classif as K
import config as C
import release as R
from p02_normals import read_monthly_normal

DOM = C.DOMAIN.lower()
# sensitivity variants (V8): HOLDRIDGE_VARIANT is appended to the zone map and its tables (e.g. "_frost0.1"); the
# variables are shared. HOLDRIDGE_NO_FROST=1 ignores the frost map (critical temperature line of the library).
VARIANT = os.environ.get("HOLDRIDGE_VARIANT", "")
NO_FROST = os.environ.get("HOLDRIDGE_NO_FROST") == "1"
# HOLDRIDGE_BT_HOURLY=1 (V8, from V2/v02g): each monthly T is replaced by its hourly biotemperature, the mean of 24
# hourly values of a sinusoid between tasmin and Tmax = 2·tas − tasmin, limited to 0–30 °C; the variables then differ
# from the main ones and are not written (zones and tables only, with the variant suffix).
BT_HOURLY = os.environ.get("HOLDRIDGE_BT_HOURLY") == "1"
# other V8 sensitivities (zones only, with HOLDRIDGE_VARIANT): T offset (°C) and P factor applied to every month
# (frost map unchanged), hexagon method, region rule, PET = CHELSA Penman-Monteith normal instead of 58.93 × BT
T_OFFSET = float(os.environ.get("HOLDRIDGE_T_OFFSET", "0"))
P_FACTOR = float(os.environ.get("HOLDRIDGE_P_FACTOR", "1"))
HEX_METHOD = os.environ.get("HOLDRIDGE_HEX_METHOD", C.HEXAGON_METHOD)
REGION_RULE = os.environ.get("HOLDRIDGE_REGION_BY", C.REGION_BY)
PET_PM = os.environ.get("HOLDRIDGE_PET") == "pm"
SENSITIVITY = BT_HOURLY or T_OFFSET != 0 or P_FACTOR != 1 \
    or HEX_METHOD != C.HEXAGON_METHOD or REGION_RULE != C.REGION_BY or PET_PM
_PHASE = np.sin(2 * np.pi * (np.arange(24) + 0.5) / 24).astype("float32")
STRIPE_ROWS = 1200
FROST_NAME = "frost_days_latam_1991_2020.tif"     # p04b; the LatAm map also serves the CRI (same CHELSA grid)
# per period (p04b_frost.py frost <period>): set in main()


def _read(name, band, win):
    return R.retry(_read_once, name, band, win)


def _read_once(name, band, win):
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(name)) as s:
        return s.read(band, window=win), s.profile


def _to_cog(gtiff, name, categorical=False):
    dest = R.temp_path(name)
    opts = {k: v for k, v in (R.COG_PROFILE_CAT if categorical else R.COG_PROFILE).items() if k != "driver"}
    with rasterio.open(gtiff) as s:
        opts["predictor"] = 3 if s.dtypes[0] == "float32" else 2
    rio_copy(gtiff, dest, driver="COG", **opts)
    gtiff.unlink()
    R.publish(dest)


def _vars_stripe_name(vars_name, r0):
    return vars_name.replace(".vrt", f"_r{r0:05d}.tif")


def _write_vars_vrt(path, vars_name, stripes, W, H, profile, descriptions):
    """VRT mosaic of the stripe COGs. Sources are relative to the VRT, so it works from the Release URL
    (/vsicurl/) and survives a change of tag; GDAL uses the stripes' own overviews for reduced reads."""
    gt = ",".join(repr(float(v)) for v in profile["transform"].to_gdal())   # full precision (== the .tif grid)
    out = [f'<VRTDataset rasterXSize="{W}" rasterYSize="{H}">',
           f"  <SRS>{escape(profile['crs'].to_wkt())}</SRS>", f"  <GeoTransform>{gt}</GeoTransform>"]
    for b, desc in enumerate(descriptions, 1):
        out += [f'  <VRTRasterBand dataType="Float32" band="{b}">', f"    <Description>{desc}</Description>",
                "    <NoDataValue>nan</NoDataValue>"]
        for r0, h in stripes:
            out += ["    <SimpleSource>",
                    f'      <SourceFilename relativeToVRT="1">{_vars_stripe_name(vars_name, r0)}</SourceFilename>',
                    f"      <SourceBand>{b}</SourceBand>",
                    f'      <SourceProperties RasterXSize="{W}" RasterYSize="{h}" DataType="Float32" '
                    'BlockXSize="512" BlockYSize="512"/>',
                    f'      <SrcRect xOff="0" yOff="0" xSize="{W}" ySize="{h}"/>',
                    f'      <DstRect xOff="0" yOff="{r0}" xSize="{W}" ySize="{h}"/>',
                    "    </SimpleSource>"]
        out.append("  </VRTRasterBand>")
    out.append("</VRTDataset>")
    path.write_text("\n".join(out) + "\n")


def _frost(win, tr):
    """Frost (bool) for a window of the domain grid: mean frost days/yr >= C.FROST_THRESHOLD (Lugo et al. 1999).
    None if the frost map does not exist yet (the library then uses the critical temperature line)."""
    if NO_FROST or not R.exists(FROST_NAME):
        return None

    def read():
        with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(FROST_NAME)) as s:
            w = from_bounds(*bounds(win, tr), transform=s.transform).round_offsets().round_lengths()
            d = s.read(1, window=w, boundless=True, fill_value=s.nodata,
                       out_shape=(int(win.height), int(win.width)))
            return d, float(s.tags()[R.SCALE_TAG]), s.nodata
    d, scale, nd = R.retry(read)
    return (d != nd) & (d * scale >= C.FROST_THRESHOLD)


def _hourly_bt(T, win, land, period):
    """Monthly hourly biotemperature (12, N): mean over 24 h of clip(tas + a·sin, 0, 30), a = tas − tasmin."""
    out = np.empty_like(T)
    for m in range(12):
        a = np.maximum(T[m] - read_monthly_normal("tasmin", m + 1, period, win)[land], 0)
        acc = np.zeros_like(T[m])
        for ph in _PHASE:
            acc += np.clip(T[m] + a * ph, 0, 30)
        out[m] = acc / 24
    return out


def main(period="current"):
    global FROST_NAME
    a0, a1 = C.PERIODS[period]
    FROST_NAME = f"frost_days_latam_{a0}_{a1}.tif"
    out_name = f"holdridge_{DOM}_{a0}_{a1}{VARIANT}.tif"
    vars_name = f"holdridge_vars_{DOM}_{a0}_{a1}.vrt"
    if R.exists(out_name) and (SENSITIVITY or R.exists(vars_name)):
        print(f"{out_name}: already in the Release, skipping")
        return
    # the variables do not depend on frost: when only the zones are redone (e.g. a new frost map), keep them
    write_vars = not R.exists(vars_name) and not SENSITIVITY
    if SENSITIVITY and not VARIANT:
        sys.exit("sensitivity settings need HOLDRIDGE_VARIANT (e.g. _t+0.5): they must not replace the main map")
    if not write_vars:
        print(f"{vars_name}: already in the Release, writing the zones only", flush=True)
    use_frost = R.exists(FROST_NAME) and not NO_FROST
    if not use_frost and C.DOMAIN == "LATAM" and not NO_FROST:
        sys.exit(f"{FROST_NAME} not in the Release yet (run p04b_frost.py); HOLDRIDGE_NO_FROST=1 to run without it")
    print(f"frost: {'map ' + FROST_NAME if use_frost else 'critical temperature line (16.97 C)'}; "
          f"region by {REGION_RULE}; hexagon {HEX_METHOD}; T{T_OFFSET:+g}; P×{P_FACTOR:g}; "
          f"PET {'CHELSA Penman-Monteith' if PET_PM else 'Holdridge'}; BT {'hourly (tas, tasmin)' if BT_HOURLY else 'monthly'}; "
          f"library {amp.__version__}", flush=True)

    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(f"dem_{DOM}.tif")) as s:
        profile = s.profile
    H, W, tr = profile["height"], profile["width"], profile["transform"]
    base = dict(driver="GTiff", width=W, height=H, crs=profile["crs"], transform=tr, tiled=True,
                blockxsize=512, blockysize=512, compress="deflate", BIGTIFF="IF_SAFER")
    tmp_int = R.temp_path(out_name.replace(".tif", "_tmp.tif"))
    stripes = []                                  # (first row, rows) of the vars stripes written
    names, comp = {}, []
    zone_all = np.zeros((H, W), "uint16")         # for the mode filter over the whole domain (2 B/pixel)
    row_area = K.area_km2(tr, (H, 1))[:, 0]
    int_bands = ["zona", "zona_moda3x3", "id38", "regiao", "faixa"]

    with rasterio.open(tmp_int, "w", **base, count=5, dtype="uint16", nodata=0, predictor=2) as di:
        for i, k in enumerate(int_bands, 1):
            di.set_band_description(i, k)
        for r0 in range(0, H, STRIPE_ROWS):
            t = time.time()
            h = min(STRIPE_ROWS, H - r0)
            win = Window(0, r0, W, h)
            adm1, _ = _read(f"limites_{DOM}.tif", 2, win)
            land = adm1 > 0
            if not land.any():
                continue
            elev, _ = _read(f"dem_{DOM}.tif", 1, win)
            T = np.stack([read_monthly_normal("tas", m, period, win)[land] for m in range(1, 13)])
            if BT_HOURLY:
                T = _hourly_bt(T, win, land, period)
            P = np.stack([read_monthly_normal("pr", m, period, win)[land] for m in range(1, 13)])
            T, P = T + T_OFFSET, P * P_FACTOR
            PET = (np.stack([read_monthly_normal("pet", m, period, win)[land] for m in range(1, 13)])
                   if PET_PM else None)
            ok = np.all(np.isfinite(T), 0) & np.all(np.isfinite(P), 0) & np.isfinite(elev[land])
            if PET is not None:
                ok &= np.all(np.isfinite(PET), 0)
            idx = np.flatnonzero(land)[ok]
            lat = np.broadcast_to(K.latitudes(tr, (H, 1))[r0:r0 + h], (h, W)).ravel()[idx]
            g = _frost(win, tr)
            g = None if g is None else g.ravel()[idx]
            r, nm = K.holdridge(T[:, ok], P[:, ok], lat, elev.ravel()[idx], frost=g,
                                PET=None if PET is None else PET[:, ok], method=HEX_METHOD, region_by=REGION_RULE)
            del PET
            names.update(nm)
            del T, P

            def grid(v, dtype, fill):
                g = np.full(h * W, fill, dtype)
                g[idx] = v
                return g.reshape(h, W)

            zone = grid(r["zona"], "uint16", 0)
            zone_all[r0:r0 + h] = zone
            di.write(zone, 1, window=win)
            di.write(grid(r["id"], "uint16", 0), 3, window=win)
            di.write(grid(r["regiao"], "uint16", 0), 4, window=win)
            di.write(grid(r["faixa"], "uint16", 0), 5, window=win)
            # vars: this stripe as its own COG, uploaded and deleted right away (keeps the disk peak small)
            if write_vars:
                stripe_name = _vars_stripe_name(vars_name, r0)
                tmp_stripe = R.temp_path(stripe_name.replace(".tif", "_tmp.tif"))
                stripe_profile = {**base, "height": h, "transform": rasterio.windows.transform(win, tr)}
                with rasterio.open(tmp_stripe, "w", **stripe_profile, count=len(K.HD_FLOAT), dtype="float32",
                                   nodata=np.nan, predictor=3) as dv:
                    for i, k in enumerate(K.HD_FLOAT, 1):
                        dv.set_band_description(i, k)
                        dv.write(grid(r[k], "float32", np.nan), i)
                _to_cog(tmp_stripe, stripe_name)
                stripes.append((r0, h))
            row = idx // W
            comp.append(pd.DataFrame({"id_adm1": adm1.ravel()[idx], "codigo": r["zona"],
                                      "area_km2": row_area[r0 + row]})
                        .groupby(["id_adm1", "codigo"], as_index=False).area_km2.sum())
            print(f"  rows {r0}–{r0 + h}: {len(idx):,} px, {time.time() - t:.0f} s", flush=True)

        print("3×3 mode filter...", flush=True)
        # mode by stripes with a 1-row overlap (same result as over the whole domain)
        for r0 in range(0, H, STRIPE_ROWS):
            h = min(STRIPE_ROWS, H - r0)
            a, b = max(0, r0 - 1), min(H, r0 + h + 1)
            block = zone_all[a:b]
            if not block.any():
                continue
            mode = np.where(block > 0, K.mode_filter(block), 0).astype("uint16")
            di.write(mode[r0 - a:r0 - a + h], 2, window=Window(0, r0, W, h))
        # tag keys are part of the data contract (as in the published assets)
        di.update_tags(periodo=f"{a0}-{a1}", etp="Holdridge 58.93*BT",
                       geada=(f"{FROST_NAME} >= {C.FROST_THRESHOLD} d/yr" if use_frost else "linha critica (16.97 C)"),
                       regiao_por=C.REGION_BY,
                       fuzzy=str(C.FUZZY), metodo_hexagono=C.HEXAGON_METHOD, biblioteca=amp.__version__,
                       lapse_rate=str(C.LAPSE_RATE), codigo="id38*100+regiao*10+faixa")
    del zone_all

    _to_cog(tmp_int, out_name, categorical=True)
    if write_vars:
        vrt = R.temp_path(vars_name)
        _write_vars_vrt(vrt, vars_name, stripes, W, H, profile, K.HD_FLOAT)
        R.publish(vrt)

    leg = pd.DataFrame([(c, c // 100, (c // 10) % 10, c % 10, pt, en) for c, (pt, en) in sorted(names.items())],
                       columns=["codigo", "id38", "regiao", "faixa", "classe_pt", "classe_en"])
    per = "" if period == "current" else f"_{a0}_{a1}"           # the main legend stays the 1991–2020 one
    leg.to_csv(C.ROOT / "dados" / f"legenda_zonas_{DOM}{per}{VARIANT}.csv", index=False)
    units = pd.read_csv(C.ROOT / "dados" / f"unidades_{DOM}.csv")
    comp = pd.concat(comp).groupby(["id_adm1", "codigo"], as_index=False).area_km2.sum()
    comp["pct"] = 100 * comp.area_km2 / comp.groupby("id_adm1").area_km2.transform("sum")
    comp = comp.merge(units[["id_adm1", "GID_0", "GID_1", "NAME_1"]], on="id_adm1").merge(
        leg[["codigo", "classe_pt", "classe_en"]], on="codigo")
    comp.to_csv(C.ROOT / "dados" / f"composicao_{DOM}_{a0}_{a1}{VARIANT}.csv", index=False, float_format="%.3f")

    tot = comp.groupby("codigo").area_km2.sum().sort_values(ascending=False)
    print(f"{len(tot)} full zones ({leg.id38.nunique()} id38); total area {tot.sum():,.0f} km²")
    for c, a in tot.head(40).items():
        print(f"  {c:5d} {names[c][1]:<55s} {a:11,.0f} km² {100 * a / tot.sum():5.1f}%")


if __name__ == "__main__":
    main(*sys.argv[1:])
