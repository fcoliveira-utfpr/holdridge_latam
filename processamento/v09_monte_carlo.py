# -*- coding: utf-8 -*-
"""V9 Monte Carlo: how the errors of the CHELSA inputs propagate to the life zones.

Error model (from V1, station − grid, deduplicated stations):
- T: annual residual obs − grid adjusted to the station elevation (6 °C/km, removes the station–pixel
  elevation mismatch, which is not an error of the pixel); one additive shift for the 12 months.
- P: log(annual obs / annual grid); one multiplicative factor exp(e − σ²/2) for the 12 months (mean 1;
  review round 1, R10: exp(e) alone raised P by about 2.7% on average and shifted the class areas).
- Robust semivariogram (Cressie–Hawkins) fitted with an exponential model, nugget + partial sill, range a:
  γ(h) = c0 + c1 (1 − exp(−h/a)). The T and P errors are uncorrelated in V1 (Spearman −0.02), so they are
  simulated independently. Zero mean: the map is the best estimate; the mean bias of V1 is reported apart.
- Each realisation: the nugget as independent noise per point/cell, the structured part as a Gaussian random
  field (spectral FFT on a 0.25° grid, distance in km with 111 km per degree) interpolated bilinearly.
  The station residuals include representativeness error, so the spread is an upper bound.

Two runs:
1. points: the 10 000 V3 points (v03_points_inputs.csv), N_POINTS_MC realisations: probability that each
   point keeps its zone, region, belt, thermal class and humidity province; area of each class with 95%
   interval (points weighted by the area of their zone / number of points of that zone).
2. map: the inputs at 1/RED resolution (COG overviews), N_MAP_MC realisations: per-cell probability of the
   unperturbed zone and entropy of the class distribution (bits).

Outputs (Release): v09_error_model.csv, v09_points_prob.csv, v09_areas.csv, v09_map_prob_latam.tif.
Usage: python v09_monte_carlo.py [model|points|map]   (no step = all)
"""
import sys
import time

import numpy as np
import pandas as pd
import rasterio
from scipy.optimize import curve_fit
from scipy.interpolate import RegularGridInterpolator

import classif as K
import config as C
import design_weights
import release as R
from p02_normals import monthly_normal_name
from agrometeorologiapy.en.climate_classification import _HOLDRIDGE_HEXAGONS

SEED = 20261211
FORCE = __import__('os').environ.get('V09_FORCE') == '1'      # recompute even if the outputs exist
N_POINTS_MC = 1000
N_MAP_MC = 100
RED = 4                                   # 1/4 overview, ~4 km
CELL = 0.25                               # degrees, grid of the structured field
KM_DEG = 111.0
MODEL = "v09_error_model.csv"
PROVINCE = {16: 0, 8: 1, 4: 2, 2: 3, 1: 4, 0.5: 5, 0.25: 6, 0.125: 7}
TCOLS = [f"T{m:02d}" for m in range(1, 13)]
PCOLS = [f"P{m:02d}" for m in range(1, 13)]
BOUNDS = (C.WEST, C.SOUTH, C.EAST, C.NORTH) if hasattr(C, "WEST") else (-118.5, -56.5, -34.0, 33.0)


# --- 1. error model ----------------------------------------------------------------------------------
def _gc_km(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    i, j = np.triu_indices(len(la), 1)
    c = np.sin(la[i]) * np.sin(la[j]) + np.cos(la[i]) * np.cos(la[j]) * np.cos(lo[i] - lo[j])
    return i, j, 6371.0 * np.arccos(np.clip(c, -1, 1))


def _expo(h, c0, c1, a):
    return c0 + c1 * (1 - np.exp(-h / a))


def variogram(lat, lon, e, max_km=1500, width=25):
    i, j, d = _gc_km(lat, lon)
    keep = d < max_km
    i, j, d = i[keep], j[keep], d[keep]
    r = np.sqrt(np.abs(e[i] - e[j]))
    b = (d // width).astype(int)
    n = np.bincount(b)
    s = np.bincount(b, r)
    ok = n > 30
    h = (np.arange(len(n)) + 0.5) * width
    m = s[ok] / n[ok]
    gamma = 0.5 * m ** 4 / (0.457 + 0.494 / n[ok])           # Cressie & Hawkins (1980)
    return h[ok], gamma, n[ok]


def model():
    if R.exists(MODEL):
        return R.read_csv(MODEL).set_index("var")
    t = R.read_csv("v01_inputs_t_latam.csv")
    t = t[~t.duplicate & t.obs_annual.notna() & t.grid_adj_annual.notna()]
    p = R.read_csv("v01_inputs_p_latam.csv")
    p = p[~p.duplicate]
    po = p[[f"obs_m{m:02d}" for m in range(1, 13)]].sum(1, min_count=12)
    pg = p[[f"grid_m{m:02d}" for m in range(1, 13)]].sum(1, min_count=12)
    p = p.assign(e=np.log(po / pg))
    p = p[np.isfinite(p.e)]
    sets = {"T": (t.lat.to_numpy(), t.lon.to_numpy(), (t.obs_annual - t.grid_adj_annual).to_numpy()),
            "lnP": (p.lat.to_numpy(), p.lon.to_numpy(), p.e.to_numpy())}
    rows = []
    for v, (la, lo, e) in sets.items():
        # robust: trim gross outliers (> 5 MAD) before the variogram
        med, mad = np.median(e), 1.4826 * np.median(np.abs(e - np.median(e)))
        k = np.abs(e - med) < 5 * mad
        h, g, n = variogram(la[k], lo[k], e[k])
        (c0, c1, a), _ = curve_fit(_expo, h, g, p0=[g[0], g[-1] - g[0], 300], sigma=1 / np.sqrt(n),
                                   bounds=([0, 0, 10], [10, 10, 5000]))
        rows.append(dict(var=v, n=int(k.sum()), trimmed=int((~k).sum()), mean_bias=float(e[k].mean()),
                         sd=float(e[k].std()), nugget=c0, partial_sill=c1, range_km=a,
                         nugget_share=c0 / (c0 + c1)))
        print(f"{v}: n {k.sum()}, bias {e[k].mean():+.3f}, sd {e[k].std():.3f}, nugget {c0:.4f}, "
              f"partial sill {c1:.4f}, range {a:.0f} km", flush=True)
    m = pd.DataFrame(rows)
    R.write_csv(m, MODEL)
    return m.set_index("var")


# --- fields ----------------------------------------------------------------------------------------
class Field:
    """Zero-mean Gaussian random field with exponential covariance c1·exp(−h/a) on a CELL grid over the domain
    (spectral FFT on a padded torus), sampled bilinearly at (lon, lat)."""

    def __init__(self, c1, a_km, rng):
        w, s, e, n = BOUNDS
        pad = int(np.ceil(3 * a_km / KM_DEG / CELL))
        self.nx = int(np.ceil((e - w) / CELL)) + 2 * pad
        self.ny = int(np.ceil((n - s) / CELL)) + 2 * pad
        self.x0, self.y0 = w - pad * CELL, s - pad * CELL
        kx = np.fft.fftfreq(self.nx) * self.nx
        ky = np.fft.fftfreq(self.ny) * self.ny
        dx = np.minimum(np.arange(self.nx), self.nx - np.arange(self.nx)) * CELL * KM_DEG
        dy = np.minimum(np.arange(self.ny), self.ny - np.arange(self.ny)) * CELL * KM_DEG
        cov = c1 * np.exp(-np.hypot(dy[:, None], dx[None, :]) / a_km)
        self.sqrt_spec = np.sqrt(np.maximum(np.fft.fft2(cov).real, 0))
        self.rng = rng
        del kx, ky

    def draw(self):
        z = self.rng.standard_normal((self.ny, self.nx))
        f = np.fft.ifft2(self.sqrt_spec * np.fft.fft2(z)).real
        ys = self.y0 + (np.arange(self.ny) + 0.5) * CELL
        xs = self.x0 + (np.arange(self.nx) + 0.5) * CELL
        return RegularGridInterpolator((ys, xs), f, bounds_error=False, fill_value=0.0)


def _error(m, v, rng, n):
    """Sampler of the error of variable v at n locations: structured field (if its range exceeds two grid cells)
    + independent nugget. A range below the grid is folded into the nugget (interpolating it would shrink it)."""
    c0, c1, a = m.loc[v, "nugget"], m.loc[v, "partial_sill"], m.loc[v, "range_km"]
    if a < 2 * CELL * KM_DEG:
        f, c0 = None, c0 + c1
    else:
        f = Field(c1, a, rng)
    return lambda xy: (f.draw()(xy) if f else 0.0) + rng.normal(0, np.sqrt(c0), n)


def _half_var(m):
    """σ²/2 of the ln P error, subtracted so that the multiplicative factor exp(e) has mean 1 (review R10)."""
    return float(m.loc["lnP", "nugget"] + m.loc["lnP", "partial_sill"]) / 2


def _axes(code):
    code = np.asarray(code).astype(int)
    id38, reg, belt = code // 100, code // 10 % 10, code % 10
    T = np.where(belt == 0, reg, belt)
    lut = np.full(39, -1)
    for i, h in _HOLDRIDGE_HEXAGONS.items():
        lut[i] = PROVINCE[h[3]]
    return dict(zona=code, regiao=reg, faixa=belt, termica=T, umidade=lut[np.clip(id38, 0, 38)])


def _classify(T, P, lat, elev, frost):
    r, _ = K.holdridge(T, P, lat, elev, frost=frost)
    return r["zona"]


# --- 2. points -------------------------------------------------------------------------------------
def points(m):
    out_p, out_a = "v09_points_prob.csv", "v09_areas.csv"
    if R.exists(out_p) and R.exists(out_a) and not FORCE:
        print("points: already in the Release")
        return
    pts = R.read_csv("v03_points_inputs.csv")
    pts = pts[pts.zona_map > 0].reset_index(drop=True)
    T0 = pts[TCOLS].to_numpy("float32").T
    P0 = pts[PCOLS].to_numpy("float32").T
    lat, lon = pts.lat.to_numpy("float32"), pts.lon.to_numpy("float32")
    elev, frost = pts.elev.to_numpy("float32"), pts.frost.to_numpy(bool)
    base = _classify(T0, P0, lat, elev, frost)
    w = design_weights.weights(pts)                      # design weights, ratio estimator inside each zone
    rng = np.random.default_rng(SEED)
    fT, fP = _error(m, "T", rng, len(pts)), _error(m, "lnP", rng, len(pts))
    ax0 = _axes(base)
    keep = {k: np.zeros(len(pts)) for k in ax0}
    areas = []
    xy = np.column_stack([lat, lon])
    t = time.time()
    for it in range(N_POINTS_MC):
        eT, eP = fT(xy), fP(xy)
        z = _classify(T0 + eT.astype("float32"), P0 * np.exp(eP - _half_var(m)).astype("float32"), lat, elev, frost)
        ax = _axes(z)
        for k in keep:
            keep[k] += ax[k] == ax0[k]
        for k in ax:
            s = pd.Series(w).groupby(ax[k]).sum()
            areas.append(pd.DataFrame({"it": it, "axis": k, "cls": s.index, "area_km2": s.values}))
        if (it + 1) % 100 == 0:
            print(f"  points: {it + 1}/{N_POINTS_MC} realisations, {time.time() - t:.0f} s", flush=True)
    prob = pts[["pid", "lon", "lat"]].assign(zona=base, **{f"p_{k}": v / N_POINTS_MC for k, v in keep.items()})
    R.write_csv(prob, out_p)
    a = pd.concat(areas)
    ref = []
    for k, v in ax0.items():
        s = pd.Series(w).groupby(v).sum()
        ref.append(pd.DataFrame({"axis": k, "cls": s.index, "area_ref_km2": s.values}))
    summ = (a.groupby(["axis", "cls"]).area_km2.agg(mean="mean", q025=lambda x: x.quantile(0.025),
                                                     q975=lambda x: x.quantile(0.975))
            .reset_index().merge(pd.concat(ref), on=["axis", "cls"], how="outer"))
    R.write_csv(summ, out_a)
    print("probability of keeping the class (area-weighted):")
    for k in keep:
        print(f"  {k}: {np.average(prob[f'p_{k}'], weights=w):.3f}")


# --- 3. map ----------------------------------------------------------------------------------------
def _reduced(name, band=1):
    def run():
        with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(name)) as s:
            raw = s.read(band, out_shape=(s.height // RED, s.width // RED))
            scale = float(s.tags().get(R.SCALE_TAG, 1))
            nd = s.nodata
            tr = s.transform * s.transform.scale(s.width / raw.shape[1], s.height / raw.shape[0])
        d = raw.astype("float32") * np.float32(scale)
        if nd is not None and not np.isnan(nd):
            d[raw == nd] = np.nan
        return d, tr
    return R.retry(run)


def map_mc(m):
    out = "v09_map_prob_latam.tif"
    if R.exists(out) and not FORCE:
        print(f"{out}: already in the Release")
        return
    land, tr = _reduced("limites_latam.tif", 2)
    land = np.nan_to_num(land) > 0
    elev, _ = _reduced("dem_latam.tif")
    fd, _ = _reduced("frost_days_latam_1991_2020.tif")
    T = np.stack([_reduced(monthly_normal_name("tas", k))[0][land] for k in range(1, 13)])
    P = np.stack([_reduced(monthly_normal_name("pr", k))[0][land] for k in range(1, 13)])
    ok = np.all(np.isfinite(T), 0) & np.all(np.isfinite(P), 0) & np.isfinite(elev[land])
    idx = np.flatnonzero(land)[ok]
    T, P = T[:, ok], P[:, ok]
    H, W = land.shape
    rows, cols = np.divmod(idx, W)
    lat = (tr.f + tr.e * (rows + 0.5)).astype("float32")
    lon = (tr.c + tr.a * (cols + 0.5)).astype("float32")
    e = elev.ravel()[idx]
    fr = np.nan_to_num(fd.ravel()[idx]) >= C.FROST_THRESHOLD
    base = _classify(T, P, lat, e, fr)
    print(f"map: {len(idx):,} cells at 1/{RED}", flush=True)
    rng = np.random.default_rng(SEED + 1)
    fT, fP = _error(m, "T", rng, len(idx)), _error(m, "lnP", rng, len(idx))
    xy = np.column_stack([lat, lon])
    codes = np.unique(base)
    same = np.zeros(len(idx), "uint16")
    counts = {}                                 # class histogram per cell for the entropy (sparse by code)
    t = time.time()
    for it in range(N_MAP_MC):
        eT, eP = fT(xy), fP(xy)
        z = _classify(T + eT.astype("float32"), P * np.exp(eP - _half_var(m)).astype("float32"), lat, e, fr)
        same += z == base
        for c in np.unique(z):
            counts.setdefault(int(c), np.zeros(len(idx), "uint16"))
            counts[int(c)] += z == c
        if (it + 1) % 10 == 0:
            print(f"  map: {it + 1}/{N_MAP_MC} realisations, {time.time() - t:.0f} s", flush=True)
    ent = np.zeros(len(idx))
    for v in counts.values():
        p = v / N_MAP_MC
        nz = p > 0
        ent[nz] -= p[nz] * np.log2(p[nz])
    prob = np.full(H * W, np.nan, "float32")
    prob[idx] = same / N_MAP_MC
    entr = np.full(H * W, np.nan, "float32")
    entr[idx] = ent
    zb = np.zeros(H * W, "uint16")
    zb[idx] = base
    tmp = R.temp_path(out.replace(".tif", "_tmp.tif"))
    prof = dict(driver="GTiff", width=W, height=H, count=3, dtype="float32", crs="EPSG:4326", transform=tr,
                nodata=np.nan, tiled=True, blockxsize=512, blockysize=512, compress="deflate")
    with rasterio.open(tmp, "w", **prof) as d:
        d.write(prob.reshape(H, W), 1)
        d.write(entr.reshape(H, W), 2)
        d.write(zb.reshape(H, W).astype("float32"), 3)
        for b, n in enumerate(["p_same_zone", "entropy_bits", "zona_unperturbed"], 1):
            d.set_band_description(b, n)
        d.update_tags(realisations=N_MAP_MC, reduction=RED, seed=SEED + 1)
    from rasterio.shutil import copy as rio_copy
    dest = R.temp_path(out)
    rio_copy(tmp, dest, driver="COG", **{k: v for k, v in R.COG_PROFILE.items() if k != "driver"})
    tmp.unlink()
    R.publish(dest)
    land_area = K.area_km2(tr, (H, W)).ravel()[idx]
    print(f"area-weighted mean p(same zone) {np.average(same / N_MAP_MC, weights=land_area):.3f}; "
          f"share of area with p < 0.5: {100 * land_area[same / N_MAP_MC < 0.5].sum() / land_area.sum():.1f}%; "
          f"{len(codes)} zones", flush=True)


def main(step=None):
    m = model()
    print(m.round(4).to_string())
    if step in (None, "points"):
        points(m)
    if step in (None, "map"):
        map_mc(m)


if __name__ == "__main__":
    main(*sys.argv[1:])
