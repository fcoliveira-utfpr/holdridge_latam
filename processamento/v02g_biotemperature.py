# -*- coding: utf-8 -*-
"""V2 (biotemperature): biotemperature from monthly normals (as in the map) × from daily station data.

Holdridge defines biotemperature from hourly temperatures (0 °C below 0; D11 here: limited to 0–30 °C). The map uses
the thermal BT of the monthly normals, mean_m clip(T_m, 0, 30) (library, `_holdridge_thermal_biotemperature`), which
misses the days and hours outside 0–30 °C inside months whose mean is inside (Lugo et al. 1999, Fig. 2).
Per station (1991–2020, daily TMAX and TMIN; GHCN-D and GSOD):
  bt_month   thermal BT of the station's own monthly normals (the map's method on the station's data)
  bt_day     mean of the daily means limited to 0–30 °C
  bt_hour    hourly approximation: sinusoid between TMIN and TMAX (24 values a day), limited to 0–30 °C
  bt_hour0   same, but hours above 30 °C count 0 (Holdridge 1967 literal reading; not used in the map)
  bt_map     thermal BT of the CHELSA normal at the pixel; bt_map_z with the monthly T moved to the station
             elevation (6 °C/km, Holdridge lapse rate)
Method error = bt_month − bt_hour; total error = bt_map(_z) − bt_hour. Also: share of stations whose biotemperature
row (1.5/3/6/12/24 °C) differs between the estimates.

Month valid with ≥ 25 days of TMAX and TMIN; a station needs ≥ MIN_YEARS valid years in every calendar month.
GSOD MAX/MIN are partly the extremes of the hourly readings (narrower range) → reported per network.
Candidates: stations with temperature normals in the V1 cache (v01_input_stations.py).

Cache (resumable): dados_brutos/v02g_bt/<net>/<id>.csv (year, month, n, tm, btd, bth, bth0).
Outputs (Release): v02g_biotemperature_stations.csv, v02g_biotemperature_summary.csv;
figure figuras/validation/v02g_biotemperature.png.
Usage: HOLDRIDGE_DOMAIN=LATAM python v02g_biotemperature.py [download|analyse]   (default: both)
"""
import io
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

import config as C
import release as R
from v01_input_stations import (BT_BINS, CACHE as V1_CACHE, GHCN, GSOD, MIN_YEARS, Y0, Y1, _get, normals,
                                sample_grid)

DOM = C.DOMAIN.lower()
CACHE = C.RAW_DIR / "v02g_bt"
LAPSE = 6.0 / 1000
ELEV_CLASSES = [-1e9, 500, 1500, 3000, 1e9]
ELEV_LABELS = ["<500 m", "500–1500 m", "1500–3000 m", "≥3000 m"]
_PHASE = np.sin(2 * np.pi * (np.arange(24) + 0.5) / 24)


def _daily_bt(tx, tn):
    """Daily mean, BT of the daily mean, hourly BT (sinusoid) clipped and with >30 → 0."""
    tm = (tx + tn) / 2
    h = tm[:, None] + ((tx - tn) / 2)[:, None] * _PHASE[None, :]
    return tm, np.clip(tm, 0, 30), np.clip(h, 0, 30).mean(1), np.where((h > 0) & (h <= 30), h, 0).mean(1)


def _monthly(dates, tx, tn):
    ok = tx.notna() & tn.notna() & (tx >= tn) & (tx - tn < 40)
    d = pd.DataFrame({"date": pd.to_datetime(dates)[ok.values], "tx": tx[ok].values, "tn": tn[ok].values})
    d = d.drop_duplicates("date")
    if d.empty:
        return pd.DataFrame(columns=["year", "month", "n", "tm", "btd", "bth", "bth0"])
    d["tm"], d["btd"], d["bth"], d["bth0"] = _daily_bt(d.tx.values, d.tn.values)
    g = d.groupby([d.date.dt.year.rename("year"), d.date.dt.month.rename("month")])
    out = g[["tm", "btd", "bth", "bth0"]].mean().assign(n=g.size())
    return out[out.n >= 25].reset_index()


def ghcnd_series(sid):
    txt = _get(f"{GHCN}/csv/by_station/{sid}.csv")
    if txt is None:
        return _monthly([], pd.Series(dtype=float), pd.Series(dtype=float))
    d = pd.read_csv(io.StringIO(txt), usecols=["DATE", "ELEMENT", "DATA_VALUE", "Q_FLAG"], dtype={"Q_FLAG": str})
    d = d[d.ELEMENT.isin(["TMAX", "TMIN"]) & d.Q_FLAG.isna()
          & (d.DATE >= Y0 * 10000 + 101) & (d.DATE <= Y1 * 10000 + 1231)]
    w = d.pivot_table(index="DATE", columns="ELEMENT", values="DATA_VALUE", aggfunc="first") / 10.0
    if w.empty or not {"TMAX", "TMIN"} <= set(w.columns):
        return _monthly([], pd.Series(dtype=float), pd.Series(dtype=float))
    return _monthly(pd.to_datetime(w.index.astype(str), format="%Y%m%d"), w.TMAX, w.TMIN)


def gsod_series(row):
    parts = []
    for y in range(max(int(row.y0), Y0), min(int(row.y1), Y1) + 1):
        txt = _get(f"{GSOD}/{y}/{row.id}.csv")
        if txt:
            parts.append(pd.read_csv(io.StringIO(txt), dtype=str, usecols=["DATE", "MAX", "MIN"]))
    if not parts:
        return _monthly([], pd.Series(dtype=float), pd.Series(dtype=float))
    d = pd.concat(parts, ignore_index=True)
    f = lambda s: ((pd.to_numeric(s, errors="coerce").where(lambda v: v < 9999)) - 32) * 5 / 9  # noqa: E731
    return _monthly(d.DATE, f(d.MAX), f(d.MIN))


def candidates(net):
    st = pd.read_csv(V1_CACHE / f"{net}_stations.csv", dtype={"id": str})
    ok = normals(net, "t").id
    return st[st.id.isin(ok)].reset_index(drop=True)


def download():
    for net, series in (("ghcnd", lambda r: ghcnd_series(r.id)), ("gsod", gsod_series)):
        st = candidates(net)
        folder = CACHE / net
        folder.mkdir(parents=True, exist_ok=True)
        todo = [r for r in st.itertuples() if not (folder / f"{r.id}.csv").exists()]
        print(f"{net}: {len(st)} candidates, {len(todo)} to fetch", flush=True)

        def job(r):
            try:
                m = series(r)
            except Exception as e:  # noqa: BLE001 — retried on the next run
                print(f"  {r.id}: {e}", flush=True)
                return
            m.to_csv(folder / f"{r.id}.csv", index=False)

        with ThreadPoolExecutor(12) as ex:
            for i, _ in enumerate(ex.map(job, todo), 1):
                if i % 100 == 0:
                    print(f"  {net}: {i}/{len(todo)}", flush=True)


# --- analysis -------------------------------------------------------------------------------------
def _thermal_bt(t12):
    return np.clip(t12, 0, 30).mean(-1)


def _row(bt):
    return np.digitize(bt, BT_BINS)


def station_table():
    rows = []
    for net in ("ghcnd", "gsod"):
        st = pd.read_csv(V1_CACHE / f"{net}_stations.csv", dtype={"id": str}).set_index("id")
        for f in sorted((CACHE / net).glob("*.csv")):
            m = pd.read_csv(f)
            if m.empty:
                continue
            n = m.groupby("month").size().reindex(range(1, 13), fill_value=0)
            if n.min() < MIN_YEARS:
                continue
            nm = m.groupby("month")[["tm", "btd", "bth", "bth0"]].mean()
            s = st.loc[f.stem]
            rows.append({"net": net, "id": f.stem, "name": s["name"], "lat": s.lat, "lon": s.lon, "elev": s.elev,
                         "id_pais": s.id_pais, "years_min": int(n.min()),
                         "t_annual": nm.tm.mean(), "bt_month": _thermal_bt(nm.tm.values),
                         "bt_day": nm.btd.mean(), "bt_hour": nm.bth.mean(), "bt_hour0": nm.bth0.mean(),
                         **{f"t_m{k:02d}": nm.tm[k] for k in range(1, 13)}})
    df = pd.DataFrame(rows)
    # GSOD within 2 km of a GHCN-D station: keep GHCN-D (true daily extremes)
    g = df[df.net == "ghcnd"]
    keep = np.ones(len(df), bool)
    for i, r in df[df.net == "gsod"].iterrows():
        d = np.hypot((g.lat - r.lat) * 111, (g.lon - r.lon) * 111 * np.cos(np.radians(r.lat)))
        if len(d) and d.min() < 2:
            keep[df.index.get_loc(i)] = False
    df = df[keep].reset_index(drop=True)
    grid = sample_grid(df, "tas")
    t12 = grid[[f"grid_m{m:02d}" for m in range(1, 13)]].to_numpy(float)
    dz = (df.elev.fillna(grid.elev_grid) - grid.elev_grid).to_numpy(float)
    df["elev_grid"] = grid.elev_grid
    df["bt_map"] = _thermal_bt(t12)
    df["bt_map_z"] = _thermal_bt(t12 - LAPSE * dz[:, None])
    return df.dropna(subset=["bt_map"]).reset_index(drop=True)


def _summ(d, label):
    out = {"set": label, "stations": len(d)}
    for est, ref in (("bt_month", "bt_hour"), ("bt_day", "bt_hour"), ("bt_map", "bt_hour"),
                     ("bt_map_z", "bt_hour"), ("bt_map_z", "bt_month")):
        e = d[est] - d[ref]
        k = f"{est}−{ref}"
        out[f"{k} ME"] = e.mean()
        out[f"{k} MAE"] = e.abs().mean()
        out[f"{k} P95|e|"] = e.abs().quantile(0.95)
        out[f"{k} row_changed_%"] = 100 * (_row(d[est]) != _row(d[ref])).mean()
    if len(d) > 2:
        b, a = np.polyfit(d.bt_month, d.bt_hour, 1)
        out["fit bt_hour = a + b·bt_month: a"], out["b"] = a, b
    return out


def analyse():
    df = station_table()
    R.write_csv(df, "v02g_biotemperature_stations.csv")
    sets = [("all", df)] + [(f"net {n}", df[df.net == n]) for n in ("ghcnd", "gsod")]
    df["elev_class"] = pd.cut(df.elev.fillna(df.elev_grid), ELEV_CLASSES, labels=ELEV_LABELS)
    sets += [(f"elev {c}", df[df.elev_class == c]) for c in ELEV_LABELS]
    df["row"] = _row(df.bt_hour)
    names = ["<1.5", "1.5–3", "3–6", "6–12", "12–24", "≥24"]
    sets += [(f"BT row {names[r]} °C", df[df.row == r]) for r in range(6)]
    sets += [("Mexico", df[df.id_pais == 13]), ("South America", df[df.lat < 0])]
    summ = pd.DataFrame([_summ(d, k) for k, d in sets if len(d)])
    R.write_csv(summ, "v02g_biotemperature_summary.csv")
    with pd.option_context("display.width", 250, "display.max_columns", 50, "display.float_format", "{:.2f}".format):
        print(summ.T.to_string())
    figure(df)


def figure(df):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = C.ROOT / "figuras" / "validation"
    out.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(1, 2, figsize=(10, 4.6), constrained_layout=True)
    for net, c in (("ghcnd", "#2a6f97"), ("gsod", "#e07a2e")):
        d = df[df.net == net]
        ax[0].scatter(d.bt_month, d.bt_hour - d.bt_month, s=6, c=c, alpha=.5, label=f"{net.upper()} ({len(d)})")
        ax[1].scatter(d.bt_hour, d.bt_map_z - d.bt_hour, s=6, c=c, alpha=.5)
    for a, xl, yl in ((ax[0], "BT from monthly normals (°C)", "BT hourly − BT monthly (°C)"),
                      (ax[1], "BT hourly, station (°C)", "BT map (elev.-adjusted) − BT hourly (°C)")):
        a.axhline(0, c="k", lw=.7)
        for v in BT_BINS:
            a.axvline(v, c="0.8", lw=.6, zorder=0)
        a.set_xlabel(xl)
        a.set_ylabel(yl)
    ax[0].legend(frameon=False, loc="lower right")
    ax[0].set_title("Method: monthly × hourly (station data)", fontsize=10)
    ax[1].set_title("Total: CHELSA map × station", fontsize=10)
    fig.savefig(out / "v02g_biotemperature.png", dpi=200)
    print(f"  → {out / 'v02g_biotemperature.png'}")


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    if step in ("download", "all"):
        download()
    if step in ("analyse", "all"):
        analyse()
