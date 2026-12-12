# -*- coding: utf-8 -*-
"""Review round 1, item 15 (R14): uncertainty layers at the 10 000 design points, released with the maps.

The Monte Carlo probability is also a raster (v09_map_prob_latam.tif, ~4 km). Consistency across products and
interannual stability exist only at the points (each needs the class rebuilt per product or per year), so they are
released as a point layer with the design weight of each point (design_weights.py).

Columns: pid, lon, lat, GID_0, w (design weight), zona_1991_2020, p_mc_zone, p_mc_humidity (v09), stability_pct
(share of 1991–2020 years in the class of the normal, v10), changed_terraclimate (class 1961–1990 ≠ 1991–2020),
n_products_changed (of TerraClimate, CRU TS, ERA5-Land), consistent_3 (changed in all three, same direction of the
thermal and humidity axes).
Output (Release): uncertainty_points_latam.csv
Usage: HOLDRIDGE_DOMAIN=LATAM python p10_uncertainty_layers.py
"""
import numpy as np

import release as R
from v09_monte_carlo import _axes

OUT = "uncertainty_points_latam.csv"


def main():
    d = R.read_csv("p09d_robust_points.csv")
    T1, H1 = _axes(d.z1991.to_numpy())["termica"], _axes(d.z1991.to_numpy())["umidade"]
    sign = {}
    for p in ("terraclimate", "cru", "era5land"):
        a = _axes(d[f"z_{p}"].to_numpy())
        sign[p] = (np.sign(T1 - a["termica"]), np.sign(H1 - a["umidade"]), d[f"z_{p}"].to_numpy() != d.z1991)
    cons = sign["terraclimate"][2].copy()
    for p in ("cru", "era5land"):
        cons &= sign[p][2] & (sign[p][0] == sign["terraclimate"][0]) & (sign[p][1] == sign["terraclimate"][1])
    mc = R.read_csv("v09_points_prob.csv")[["pid", "p_zona", "p_umidade"]]
    st = R.read_csv("v10_stability_points.csv")[["pid", "pct_zona"]]
    gid = R.read_csv("p09b_attribution_points.csv")[["pid", "GID_0"]]
    out = (d[["pid", "lon", "lat", "w", "z1991", "n_products_changed"]]
           .assign(changed_terraclimate=sign["terraclimate"][2].astype(int), consistent_3=cons.astype(int))
           .merge(gid, on="pid", how="left").merge(mc, on="pid", how="left").merge(st, on="pid", how="left")
           .rename(columns={"z1991": "zona_1991_2020", "p_zona": "p_mc_zone", "p_umidade": "p_mc_humidity",
                            "pct_zona": "stability_pct"}))
    cols = ["pid", "lon", "lat", "GID_0", "w", "zona_1991_2020", "p_mc_zone", "p_mc_humidity", "stability_pct",
            "changed_terraclimate", "n_products_changed", "consistent_3"]
    out = out[cols]
    R.write_csv(out.round(4), OUT)
    w = out.w
    print(f"{len(out)} points; weighted: changed {100 * (w * out.changed_terraclimate).sum() / w.sum():.1f}%, "
          f"consistent {100 * (w * out.consistent_3).sum() / w.sum():.1f}%, "
          f"mean stability {np.average(out.stability_pct.fillna(0), weights=w):.1f}%")


if __name__ == "__main__":
    main()
