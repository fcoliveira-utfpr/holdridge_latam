# -*- coding: utf-8 -*-
"""Design weights of the 10 000 V3 points (review round 1, item R3).

The V6 sample keeps at most one pixel of each zone per THIN × THIN cell (v06_functional.sample), and V3 takes a
uniform subsample of it inside each zone. A cell crossed by a zone limit therefore gives one point to each zone it
holds, so pixels near limits are over-represented even after weighting each zone by its area. The unbiased
(ratio) estimator inside a zone weights each point by n_ck, the number of pixels of its zone c in its cell k:

    w_i = A_c · n_ck(i) / Σ_{j sampled in c} n_ck(j)

where A_c is the area of zone c (km², composicao_latam_1991_2020.csv). Shares are then Σ w_i y_i / Σ w_i.
The old weight (A_c / number of points of c) is kept as w_zone for comparison.

Output (Release): v03_design_weights.csv (pid, codigo, n_cell, w_zone, w_design).
Usage: HOLDRIDGE_DOMAIN=LATAM python design_weights.py
"""
import numpy as np
import pandas as pd
import rasterio

import config as C
import release as R

NAME = "v03_design_weights.csv"
ZONES = "holdridge_latam_1991_2020.tif"
THIN = 10


def build():
    if R.exists(NAME):
        print(f"{NAME}: already in the Release")
        return
    p = R.read_csv("v03_points_inputs.csv")
    p = p[p.zona_map > 0].reset_index(drop=True)
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(ZONES)) as s:
        z = R.retry(s.read, 1)
    n = np.zeros(len(p), "int32")
    for i, (r, c, code) in enumerate(zip(p.row.to_numpy(), p.col.to_numpy(), p.zona_map.to_numpy())):
        r0, c0 = (r // THIN) * THIN, (c // THIN) * THIN
        n[i] = int((z[r0:r0 + THIN, c0:c0 + THIN] == code).sum())
    del z
    code = p.zona_map.astype(int).to_numpy()
    area = pd.read_csv(C.ROOT / "dados" / "composicao_latam_1991_2020.csv").groupby("codigo").area_km2.sum()
    A = np.nan_to_num(area.reindex(code).to_numpy())
    npts = pd.Series(code).map(pd.Series(code).value_counts()).to_numpy()
    nsum = pd.Series(n).groupby(code).transform("sum").to_numpy()
    out = pd.DataFrame({"pid": p.pid, "codigo": code, "n_cell": n, "w_zone": A / npts,
                        "w_design": np.where(nsum > 0, A * n / np.maximum(nsum, 1), 0.0)})
    print(f"{len(out):,} points; n_cell median {np.median(n):.0f}, mean {n.mean():.1f}; "
          f"cells with < 50 px of the zone: {100 * (n < 50).mean():.1f}%", flush=True)
    R.write_csv(out, NAME)


def weights(pts):
    """Design weight for each row of pts (needs column pid), in the order of pts."""
    d = R.read_csv(NAME).set_index("pid")
    return np.nan_to_num(d.w_design.reindex(pts.pid.to_numpy()).to_numpy())


if __name__ == "__main__":
    build()
