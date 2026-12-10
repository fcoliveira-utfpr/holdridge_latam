# -*- coding: utf-8 -*-
"""V2 (frost, Brazil): monthly aggregates of the INMET daily minimum temperature, observed days only, 1991–2020.

Source: projects/fcoliveira/assets/observados_inmet/Tmin (INMET stations used by Xavier et al. 2022, daily, gaps
filled with BR-DWGD; `preenchido` = 1 marks the filled days, which are dropped here so the stations stay independent
of the gridded product).

Batch export to an asset (D16; project mapbiomas-brazil):
  projects/fcoliveira/assets/holdridge_latam/inmet_tmin_monthly_9120 — one feature per station × year × month:
      cod_estacao, ano, mes, n (observed days), s (sum of Tmin, °C), f0 (days Tmin < 0 °C), f0e (days Tmin ≤ 0 °C)
  projects/fcoliveira/assets/holdridge_latam/inmet_tmin_stations — cod_estacao, lat, lon, alt, uf, municipio
Then `python gee_inmet_tmin.py fetch` reads both (small) into the Release asset v02_inmet_tmin_monthly.csv for v02b.

Usage: python gee_inmet_tmin.py [export|status|fetch|interactive]
(interactive = same table without the batch queue, one request per year; used when the export waits too long)
"""
import sys

import ee
import pandas as pd

import config as C
import release as R

SRC = "projects/fcoliveira/assets/observados_inmet/Tmin"
FOLDER = "projects/fcoliveira/assets/holdridge_latam"
MONTHLY = f"{FOLDER}/inmet_tmin_monthly_9120"
STATIONS = f"{FOLDER}/inmet_tmin_stations"
OUT = "v02_inmet_tmin_monthly.csv"                # Release asset
TASKS = C.RAW_DIR / "gee_inmet_tmin_tasks.txt"      # ids of the last export (the project has thousands of tasks)
Y0, Y1 = C.PERIODS["current"]


def _ensure_folder():
    try:
        ee.data.getAsset(FOLDER)
    except ee.EEException:
        ee.data.createAsset({"type": "FOLDER"}, FOLDER)


def export():
    _ensure_folder()
    fc = ee.FeatureCollection(SRC).filter(ee.Filter.eq("preenchido", 0))

    def per_year(y):
        y = ee.Number(y)
        d = fc.filter(ee.Filter.eq("ano", y)).map(lambda f: f.set({
            "k": ee.String(f.get("cod_estacao")).cat("_").cat(ee.Number(f.get("mes")).format("%02d")),
            "one": 1,
            "f0": ee.Number(f.get("valor")).lt(0),
            "f0e": ee.Number(f.get("valor")).lte(0)}))
        groups = ee.List(d.reduceColumns(ee.Reducer.sum().repeat(4).group(groupField=4, groupName="k"),
                                         ["one", "valor", "f0", "f0e", "k"]).get("groups"))

        def to_feature(g):
            g = ee.Dictionary(g)
            k = ee.String(g.get("k")).split("_")
            s = ee.List(g.get("sum"))
            return ee.Feature(None, {"cod_estacao": k.get(0), "ano": y, "mes": ee.Number.parse(k.get(1)),
                                     "n": s.get(0), "s": s.get(1), "f0": s.get(2), "f0e": s.get(3)})
        return ee.FeatureCollection(groups.map(to_feature))

    monthly = ee.FeatureCollection(ee.List.sequence(Y0, Y1).map(per_year)).flatten()
    t1 = ee.batch.Export.table.toAsset(collection=monthly, description="inmet_tmin_monthly_9120", assetId=MONTHLY)
    stations = (ee.FeatureCollection(SRC).filter(ee.Filter.rangeContains("ano", Y0, Y1))
                .distinct("cod_estacao").select(["cod_estacao", "lat", "lon", "alt", "uf", "municipio"]))
    t2 = ee.batch.Export.table.toAsset(collection=stations, description="inmet_tmin_stations", assetId=STATIONS)
    TASKS.parent.mkdir(parents=True, exist_ok=True)
    with open(TASKS, "w") as f:
        for t in (t1, t2):
            t.start()
            f.write(t.id + "\n")
            print("started", t.status()["description"], t.id)


def _year_groups(y):
    """Server-side monthly aggregates of one year (observed days only) as a list of features."""
    fc = ee.FeatureCollection(SRC).filter(ee.Filter.And(ee.Filter.eq("preenchido", 0), ee.Filter.eq("ano", y)))
    d = fc.map(lambda f: f.set({
        "k": ee.String(f.get("cod_estacao")).cat("_").cat(ee.Number(f.get("mes")).format("%02d")),
        "one": 1, "f0": ee.Number(f.get("valor")).lt(0), "f0e": ee.Number(f.get("valor")).lte(0)}))
    return d.reduceColumns(ee.Reducer.sum().repeat(4).group(groupField=4, groupName="k"),
                           ["one", "valor", "f0", "f0e", "k"]).get("groups")


def interactive():
    """Same aggregation without the batch queue: one interactive request per year, cached per year (resumable)."""
    cache = C.RAW_DIR / "gee_inmet_tmin"
    cache.mkdir(parents=True, exist_ok=True)
    for y in range(Y0, Y1 + 1):
        f = cache / f"{y}.csv"
        if f.exists():
            continue
        for attempt in range(3):
            try:
                g = ee.List(_year_groups(y)).getInfo()
                break
            except ee.EEException as e:
                print(f"  {y}: {e}", flush=True)
        else:
            continue
        rows = [{"cod_estacao": x["k"].split("_")[0], "ano": y, "mes": int(x["k"].split("_")[1]),
                 "n": x["sum"][0], "s": x["sum"][1], "f0": x["sum"][2], "f0e": x["sum"][3]} for x in g]
        pd.DataFrame(rows).to_csv(f, index=False)
        print(f"{y}: {len(rows)} station-months", flush=True)
    files = sorted(cache.glob("*.csv"))
    if len(files) == Y1 - Y0 + 1:
        m = pd.concat([pd.read_csv(x, dtype={"cod_estacao": str}) for x in files], ignore_index=True)
        st = ee.data.computeFeatures({"expression": ee.FeatureCollection(SRC).filter(ee.Filter.inList(
            "data", [f"{yy}-{mm:02d}-15" for yy in range(Y0, Y1 + 1, 2) for mm in (1, 7)])).select(
            ["cod_estacao", "lat", "lon", "alt", "uf", "municipio"]), "fileFormat": "PANDAS_DATAFRAME"})
        st = st.drop(columns="geo", errors="ignore").drop_duplicates("cod_estacao")
        df = m.merge(st, on="cod_estacao", how="left")
        R.write_csv(df.sort_values(["cod_estacao", "ano", "mes"]), OUT)
        print(f"{df.cod_estacao.nunique()} stations ({df.lat.isna().groupby(df.cod_estacao).any().sum()} without "
              f"coordinates), {len(df)} station-months → Release {OUT}")


def status():
    for tid in TASKS.read_text().split():
        s = ee.data.getTaskStatus(tid)[0]
        print(s["description"], s["state"], s.get("error_message", ""))


def _read(asset):
    fc = ee.FeatureCollection(asset)
    n = fc.size().getInfo()
    parts = [ee.data.computeFeatures({"expression": ee.FeatureCollection(fc.toList(50000, i)),
                                      "fileFormat": "PANDAS_DATAFRAME"}) for i in range(0, n, 50000)]
    return pd.concat(parts, ignore_index=True).drop(columns="geo", errors="ignore")


def fetch():
    m = _read(MONTHLY)
    st = _read(STATIONS)
    df = m.merge(st, on="cod_estacao", how="left")
    R.write_csv(df.sort_values(["cod_estacao", "ano", "mes"]), OUT)
    print(f"{df.cod_estacao.nunique()} stations, {len(df)} station-months → Release {OUT}")


if __name__ == "__main__":
    ee.Initialize(project="mapbiomas-brazil")
    {"export": export, "status": status, "fetch": fetch, "interactive": interactive}[sys.argv[1] if len(sys.argv) > 1 else "export"]()
