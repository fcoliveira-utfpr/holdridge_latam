# -*- coding: utf-8 -*-
"""WMO Climatological Standard Normals 1991–2020 (national submissions, NOAA NCEI accession 0253808) for the domain.

Downloads the per-station CSV sheets of the domain countries to dados_brutos/_tmp/wmo/<Country>/ (transit; resumable:
files already there are skipped; afterwards zipped to the Release as wmo_normals_9120_raw.zip) and writes one tidy table with the parameters used in the validation:
  1  Precipitation_Total (Sum, mm)                          → V1 precipitation
  3  Daily_Maximum_Temperature (Mean, °C)
  4  Daily_Minimum_Temperature (Mean, °C)                   → frost bias check (CHELSA tasmin)
  5  Daily_Mean_Temperature (Mean, °C)                      → V1 temperature
  13 Number_of_Days_with_Minimum_Temperature_<=_0_Deg_C     → V2 frost (days/month); only when the label says 0 °C
     (in 1991–2020 only Argentina; the others submitted ≤ 5/10/15 °C under the same code)
with the number of years (NOY) behind each monthly value.

Output (Release): wmo_normals_9120_<domain>.csv — one row per station × parameter: wmo_id, country, name, lat, lon,
elev, param, m01..m12, annual, noy_min (smallest monthly NOY; NaN if not given).
Usage: HOLDRIDGE_DOMAIN=LATAM python wmo_normals.py [download|table]   (default: both)
"""
import csv
import io
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests

import config as C
import release as R

BASE = "https://www.ncei.noaa.gov/data/oceans/archive/arc0216/0253808/1.1/data/0-data"
COUNTRIES = {"Region-3-WMO-Normals-9120": ["Argentina", "Brazil", "Chile", "Colombia", "Ecuador", "Guyana",
                                           "Paraguay", "Peru", "Suriname", "Uruguay", "Venezuela"],
             "Region-4-WMO-Normals-9120": ["Mexico", "Guatemala", "Belize", "ElSalvador", "CostaRica"]}
PARAMS = {1: ("Sum", "prcp"), 3: ("Mean", "tmax"), 4: ("Mean", "tmin"), 5: ("Mean", "tavg"), 13: ("Count", "frost0")}
DIR = R.TMP_DIR / "wmo"                           # transit: the raw sheets go to the Release as one zip
RAW_ZIP = "wmo_normals_9120_raw.zip"
OUT = f"wmo_normals_9120_{C.DOMAIN.lower()}.csv"   # Release asset
MISSING = -9999.0


def _get(url, tries=6):
    for i in range(tries):
        try:
            r = requests.get(url, timeout=120)
            r.raise_for_status()
            return r.content
        except requests.RequestException:
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def download():
    restore_raw()
    jobs = []
    for region, countries in COUNTRIES.items():
        for c in countries:
            html = _get(f"{BASE}/{region}/{c}/CSV/").decode("utf-8", "replace")
            files = sorted(set(re.findall(r'href="([^"?/][^"]*\.csv)"', html)))
            (DIR / c).mkdir(parents=True, exist_ok=True)
            todo = [f for f in files if not (DIR / c / f).exists()]
            print(f"{c}: {len(files)} stations, {len(todo)} to fetch", flush=True)
            jobs += [(f"{BASE}/{region}/{c}/CSV/{f}", DIR / c / f) for f in todo]

    def job(j):
        url, path = j
        try:
            data = _get(url)
        except requests.RequestException as e:
            print(f"  {path.name}: {e}", flush=True)
            return
        path.with_suffix(".part").write_bytes(data)
        path.with_suffix(".part").rename(path)

    with ThreadPoolExecutor(6) as ex:
        list(ex.map(job, jobs))


def _dms(s):
    """'34|33|32|S' → -34.559; plain decimals are accepted too."""
    s = str(s).strip()
    if "|" not in s:
        return float(s) if s else np.nan
    p = s.split("|")
    num = [float(x) if x.strip() else 0.0 for x in p[:3]]
    v = num[0] + num[1] / 60 + num[2] / 3600
    return -v if p[-1].upper() in ("S", "W") else v


def parse(path, country):
    rows = [r + [""] * (17 - len(r)) for r in csv.reader(io.StringIO(path.read_bytes().decode("latin-1")))]
    meta = {}
    for i, r in enumerate(rows):
        if r[0] == "Station_Name":
            meta["name"] = r[1].strip()
        if r[0] == "WMO_Number" and r[1] == "Latitude":
            v = rows[i + 1]
            meta.update(wmo_id=v[0].strip(), lat=_dms(v[1]), lon=_dms(v[2]),
                        elev=pd.to_numeric(v[3], errors="coerce"))
    labels = {int(rows[i + 1][0]): rows[i + 1][1].strip() for i, r in enumerate(rows[:-1])
              if r[0] == "Parameter_Code" and r[1] == "Parameter_Name" and rows[i + 1][0].strip().isdigit()}
    out = []
    for i, r in enumerate(rows):
        if not (r[1].strip().isdigit() and r[0].strip() == meta.get("wmo_id") and r[2].strip()):
            continue
        code, calc = int(r[1]), r[2].strip()
        if code not in PARAMS or calc not in (PARAMS[code][0], "NOY"):
            continue
        if code == 13 and not labels.get(13, "").endswith("<=_0_Deg_C"):   # other countries use 5/10/15 °C
            continue
        vals = np.array(pd.to_numeric(pd.Series(r[4:17]), errors="coerce"), dtype=float)
        vals[vals <= MISSING + 1] = np.nan
        out.append((code, calc, vals))
    recs = []
    for code, (calc, name) in PARAMS.items():
        v = [x for c, k, x in out if c == code and k == calc]
        if not v:
            continue
        noy = [x for c, k, x in out if c == code and k == "NOY"]
        rec = {**meta, "country": country, "param": name, "annual": v[0][12],
               "noy_min": np.nanmin(noy[0][:12]) if noy and np.isfinite(noy[0][:12]).any() else np.nan}
        rec.update({f"m{m:02d}": v[0][m - 1] for m in range(1, 13)})
        recs.append(rec)
    return recs


def table():
    restore_raw()
    recs = []
    for c in sum(COUNTRIES.values(), []):
        for f in sorted((DIR / c).glob("*.csv")):
            try:
                recs += parse(f, c)
            except Exception as e:  # noqa: BLE001 — report and skip a malformed sheet
                print(f"  {c}/{f.name}: {e}", flush=True)
    df = pd.DataFrame(recs)
    df = df[(df.lon > C.WEST) & (df.lon < C.EAST) & (df.lat > C.SOUTH) & (df.lat < C.NORTH)]
    cols = ["wmo_id", "country", "name", "lat", "lon", "elev", "param"] + [f"m{m:02d}" for m in range(1, 13)]
    df = df[cols + ["annual", "noy_min"]]
    print(df.groupby(["param", "country"]).size().unstack(0).fillna(0).astype(int).to_string())
    R.write_csv(df.round(4), OUT)
    archive_raw()
    print(f"→ Release: {OUT}, {RAW_ZIP}")


def archive_raw():
    """Raw sheets → one zip in the Release; the transit folder is deleted."""
    import shutil
    z = shutil.make_archive(str(R.temp_path(RAW_ZIP))[:-4], "zip", DIR)
    R.publish(z)
    shutil.rmtree(DIR, ignore_errors=True)


def restore_raw():
    """Brings the raw sheets back from the Release zip (to rebuild the table without downloading again)."""
    import zipfile
    if R.exists(RAW_ZIP) and not DIR.exists():
        zipfile.ZipFile(R.read_bytes(RAW_ZIP)).extractall(DIR)


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    if stage in ("download", "all"):
        download()
    if stage in ("table", "all"):
        table()
