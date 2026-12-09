# -*- coding: utf-8 -*-
"""V2b (frost): observed frost days of the national networks × the gridded frost model (p04b), 1991–2020.

Complements v02_frost_stations.py (GHCN-D, 98% Mexico) where GHCN-D has no daily TMIN:
  Brazil     INMET daily Tmin, observed days only (gee_inmet_tmin.py → dados/v02_inmet_tmin_monthly.csv):
             frost days/yr = mean over complete years (≥ 330 observed days) of days with Tmin < 0 °C;
             monthly mean Tmin from months with ≥ 25 observed days; station kept with ≥ MIN_YEARS complete years.
  Argentina  WMO 1991–2020 normals (wmo_normals.py): days with Tmin ≤ 0 °C and mean Tmin, monthly.
  GHCN-D     the v02 table (dados/v02_frost_stations.csv), for the same report by region.
For each set: the published map (b = FROST_BIAS, k = FROST_K) and the model refitted on that set (b, k by grid
search maximising frost / no-frost agreement at FROST_THRESHOLD), plus the elevation-adjusted monthly Tmin bias.

Output (git): dados/v02b_frost_official.csv (one row per station) and dados/v02b_frost_fit.csv (one row per set).
Usage: HOLDRIDGE_DOMAIN=LATAM python v02b_frost_official.py
"""
import numpy as np
import pandas as pd

import config as C
import v02_frost_stations as V2

MIN_YEARS = 15
OUT = C.ROOT / "dados" / "v02b_frost_official.csv"
OUT_FIT = C.ROOT / "dados" / "v02b_frost_fit.csv"
MONTHS = [f"m{m:02d}" for m in range(1, 13)]


def inmet():
    m = pd.read_csv(C.ROOT / "dados" / "v02_inmet_tmin_monthly.csv", dtype={"cod_estacao": str})
    m = m[m.ano.between(*C.PERIODS["current"])]
    yr = m.groupby(["cod_estacao", "ano"]).agg(n=("n", "sum"), f0=("f0", "sum"))
    yr = yr[yr.n >= 330]
    frost = yr.groupby("cod_estacao").agg(years=("f0", "size"), frost_obs=("f0", "mean"))
    mm = m[m.n >= 25].assign(t=lambda d: d.s / d.n).groupby(["cod_estacao", "mes"]).t.mean().unstack()
    mm.columns = [f"tmin_obs_m{c:02d}" for c in mm.columns]
    st = m.drop_duplicates("cod_estacao").set_index("cod_estacao")[["lat", "lon", "alt", "municipio", "uf"]]
    df = frost.join(mm).join(st).reset_index()
    df = df[(df.years >= MIN_YEARS)].rename(columns={"cod_estacao": "id", "alt": "elev", "municipio": "name"})
    return df.dropna(subset=["lat", "lon"]).assign(set="Brazil (INMET daily)")


def argentina():
    w = pd.read_csv(C.ROOT / "dados" / f"wmo_normals_9120_{C.DOMAIN.lower()}.csv", dtype={"wmo_id": str})
    w = w[w.country == "Argentina"]
    f = w[w.param == "frost0"].set_index("wmo_id")
    t = w[w.param == "tmin"].set_index("wmo_id")[MONTHS]
    t.columns = [f"tmin_obs_{c}" for c in MONTHS]
    df = f[["name", "lat", "lon", "elev"]].assign(frost_obs=f[MONTHS].sum(1, min_count=12), years=f.noy_min)
    df = df.join(t, how="inner").reset_index().rename(columns={"wmo_id": "id"})
    return df.dropna(subset=["frost_obs"]).assign(set="Argentina (WMO normals, Tmin ≤ 0 °C)")


def ghcnd():
    g = pd.read_csv(C.ROOT / "dados" / "v02_frost_stations.csv")
    keep = ["id", "name", "lat", "lon", "elev", "years", "frost_obs"] + [f"tmin_obs_{c}" for c in MONTHS]
    g = g[keep].assign(set=np.where(g.id.str[:2] == "MX", "Mexico (GHCN-D)", "other GHCN-D (AR, UY)"))
    return g


def fit(df):
    obs, thr = df.frost_obs.to_numpy(), C.FROST_THRESHOLD
    best = None
    for b in np.arange(-4, 2.01, 0.1):
        for k in np.arange(0.8, 2.01, 0.05):
            p = V2.model(df, b, k)
            a = np.mean((obs >= thr) == (p >= thr))
            mae = np.mean(np.abs(p - obs))
            if best is None or a > best[0] + 1e-12 or (abs(a - best[0]) < 1e-12 and mae < best[3]):
                best = (a, b, k, mae)
    return best


def scores(obs, pred, thr):
    fr = obs >= thr
    return {"agreement_%": 100 * np.mean(fr == (pred >= thr)),
            "missed_frost_%": 100 * np.mean(fr & (pred < thr)) / max(np.mean(fr), 1e-9),
            "false_frost_%": 100 * np.mean(~fr & (pred >= thr)) / max(np.mean(~fr), 1e-9),
            "MAE_days": np.mean(np.abs(pred - obs)), "ME_days": np.mean(pred - obs)}


def main():
    sets = [s for s in (inmet(), argentina(), ghcnd()) if not s.empty]
    df = pd.concat(sets, ignore_index=True)
    df = pd.concat([df, V2.gridded(df)], axis=1).dropna(subset=["frost_grid", "sd_m07", "tmin_grid_m07"])
    df = df.reset_index(drop=True)
    dz = (df.elev - df.elev_grid).fillna(0).to_numpy()
    obs_t = df[[f"tmin_obs_{c}" for c in MONTHS]].to_numpy()
    grd_t = df[[f"tmin_grid_{c}" for c in MONTHS]].to_numpy() - C.LAPSE_RATE * dz[:, None] / 1000
    df["tmin_bias_annual"] = np.nanmean(obs_t - grd_t, 1)          # station − CHELSA (= b of the model)
    df["tmin_bias_jja"] = np.nanmean((obs_t - grd_t)[:, 5:8], 1)

    thr = C.FROST_THRESHOLD
    rows = []
    for name, g in [("all", df)] + list(df.groupby("set")):
        obs = g.frost_obs.to_numpy()
        a, b, k, _ = fit(g)
        base = {"set": name, "stations": len(g), "with_frost": int((obs >= thr).sum()),
                "tmin_bias_median": g.tmin_bias_annual.median(), "tmin_bias_jja_median": g.tmin_bias_jja.median()}
        rows.append({**base, "model": f"published map (b {C.FROST_BIAS:+.1f}, k {C.FROST_K:.2f})",
                     **scores(obs, g.frost_grid.to_numpy(), thr)})
        rows.append({**base, "model": "no correction (b 0, k 1)", **scores(obs, V2.model(g, 0, 1), thr)})
        rows.append({**base, "model": f"refit on this set (b {b:+.1f}, k {k:.2f})", "b": b, "k": k,
                     **scores(obs, V2.model(g, b, k), thr)})
    res = pd.DataFrame(rows)
    pd.set_option("display.width", 220)
    print(res.drop(columns=["b", "k"], errors="ignore").round(2).to_string(index=False))
    df.drop(columns=[c for c in df.columns if c.startswith("sd_m")]).round(3).to_csv(OUT, index=False)
    res.round(3).to_csv(OUT_FIT, index=False)
    print(f"→ {OUT.relative_to(C.ROOT)}, {OUT_FIT.relative_to(C.ROOT)}")


if __name__ == "__main__":
    main()
