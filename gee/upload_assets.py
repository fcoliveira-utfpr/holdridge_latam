# -*- coding: utf-8 -*-
"""Uploads the layers of the GEE app from the GitHub Release to projects/fcoliveira/assets/holdridge_latam.

Flow (as climate_paraguay/codigo/subir_gee.py): each Release file is downloaded to dados_brutos/_tmp/gee (one at a
time; the disk is small), float NaN rewritten as −9999 (GEE ingestion has no NaN), sent to a temporary GCS bucket
of the project fcoliveira, ingested with ee.data.startIngestion, and the local copy deleted. Assets that already
exist are skipped (resumable). `cleanup` deletes the bucket once every task has finished.

Assets (see ASSETS): zones_1991_2020, zones_1961_1990 (mode pyramids), vars_1991_2020 (mosaic of the p04 stripes),
chelsa_normals_1991_2020 (tas_01…pr_12, integers with the scale in the properties), chelsa_pet_1991_2020
(pet_01…pet_12, for the IPCC climate zones), dem, frost_days_1991_2020,
frost_days_1961_1990, boundaries (id_pais, id_adm1), trends_1981_2024, velocity, mc_probability, ensemble_005deg,
and the table adm1 (dados/adm1_latam.geojson, simplified boundaries of the first-level units).

Usage: .venv/bin/python gee/upload_assets.py [upload|status|cleanup] [asset ...]
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

import ee
import numpy as np
import os
import rasterio

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "processamento"))
import release as R  # noqa: E402

EE_PROJECT = "mapbiomas-brazil"
FOLDER = "projects/fcoliveira/assets/holdridge_latam"
# Staging bucket: override with HOLDRIDGE_BUCKET_PROJECT / HOLDRIDGE_BUCKET to reuse an existing bucket of
# another project (files go under PREFIX and only they are removed by `cleanup`).
BUCKET_PROJECT = os.environ.get("HOLDRIDGE_BUCKET_PROJECT", "fcoliveira")
BUCKET = os.environ.get("HOLDRIDGE_BUCKET", "fcoliveira-holdridge-latam-tmp")
PREFIX = "holdridge_latam_tmp/"
NODATA = -9999.0
TMP = ROOT / "dados_brutos" / "_tmp" / "gee"
VARS_STRIPES = [f"holdridge_vars_latam_1991_2020_r{r:05d}.tif" for r in range(0, 10800, 1200)]
VARS_BANDS = ["biotemperatura", "biotemperatura_termica", "biotemperatura_nivel_mar", "P_anual", "ETP_anual",
              "razao_ETP", "biotemperatura_nivel_mar_corrigida", "biotemperatura_efetiva"]
ZONE_BANDS = ["zona", "zona_moda3x3", "id38", "regiao", "faixa"]
TREND_BANDS = [f"{v}_{s}" for v in ("btt", "bt", "log2p", "log2ratio") for s in ("sen_decade", "mk_p", "fdr")]

# name: (list of (Release file, [band ids], missing value or None = from the file), pyramiding, properties)
ASSETS = {
    "zones_1991_2020": ([("holdridge_latam_1991_2020.tif", ZONE_BANDS, 0)], "MODE", {"period": "1991-2020"}),
    "zones_1961_1990": ([("holdridge_latam_1961_1990.tif", ZONE_BANDS, 0)], "MODE", {"period": "1961-1990"}),
    "vars_1991_2020": ([(f, VARS_BANDS, NODATA) for f in VARS_STRIPES], "MEAN", {"period": "1991-2020"}),
    "chelsa_normals_1991_2020": (
        [(f"chelsa_latam_tas_normal_1991_2020_m{m:02d}.tif", [f"tas_{m:02d}"], -32768) for m in range(1, 13)]
        + [(f"chelsa_latam_pr_normal_1991_2020_m{m:02d}.tif", [f"pr_{m:02d}"], 65535) for m in range(1, 13)],
        "MEAN", {"scale_tas": 0.01, "scale_pr": 0.1, "units": "tas degC, pr mm/month (after scaling)"}),
    "chelsa_pet_1991_2020": (
        [(f"chelsa_latam_pet_normal_1991_2020_m{m:02d}.tif", [f"pet_{m:02d}"], 65535) for m in range(1, 13)],
        "MEAN", {"scale_pet": 0.1, "units": "Penman-Monteith PET mm/month (after scaling)"}),
    "dem": ([("dem_latam.tif", ["elev_m"], NODATA)], "MEAN", {}),
    "frost_days_1991_2020": ([("frost_days_latam_1991_2020.tif", ["frost_days"], 65535)], "MEAN", {"scale": 0.1}),
    "frost_days_1961_1990": ([("frost_days_latam_1961_1990.tif", ["frost_days"], 65535)], "MEAN", {"scale": 0.1}),
    "boundaries": ([("limites_latam.tif", ["id_pais", "id_adm1"], 0)], "MODE", {}),
    "trends_1981_2024": ([("p09_trends_latam_1981_2024.tif", TREND_BANDS, NODATA)], "MEAN", {"years": "1981-2024"}),
    "velocity": ([("p09c_velocity_latam.tif", ["velocity_km_decade", "btt_gradient_c_km"], NODATA)], "MEAN", {}),
    "mc_probability": ([("v09_map_prob_latam.tif", ["p_same_zone", "entropy_bits", "zona_unperturbed"], NODATA)],
                       "MEAN", {"realisations": 100}),
    "ensemble_005deg": ([("v04_zones_005deg.tif", ["chelsa", "terraclimate", "era5land", "chirps_chelsa",
                                                   "worldclim14", "entropy_bits"], NODATA)], "MODE", {}),
}


def init():
    ee.Initialize(project=EE_PROJECT)
    from google.cloud import storage
    return storage.Client(project=BUCKET_PROJECT, credentials=ee.data.get_persistent_credentials())


def _exists(asset_id):
    try:
        ee.data.getAsset(asset_id)
        return True
    except ee.EEException:
        return False


def _folder():
    if not _exists(FOLDER):
        ee.data.createAsset({"type": "FOLDER"}, FOLDER)


def _bucket(client):
    b = client.lookup_bucket(BUCKET)
    return b if b is not None else client.create_bucket(BUCKET, location="us-central1")


def _send(bucket, name):
    """Release file → (NaN → −9999 if float) → gs://. Returns the URI."""
    blob = bucket.blob(PREFIX + name)
    if blob.exists():
        return f"gs://{BUCKET}/{PREFIX}{name}"
    TMP.mkdir(parents=True, exist_ok=True)
    raw = TMP / name
    R.retry(urllib.request.urlretrieve, R.url(name), raw)
    with rasterio.open(raw) as s:
        float_nan = np.issubdtype(np.dtype(s.dtypes[0]), np.floating) and (s.nodata is None or np.isnan(s.nodata))
    up = raw
    if float_nan:
        up = TMP / f"nd_{name}"
        with rasterio.open(raw) as s:
            prof = s.profile.copy()
            prof.update(driver="GTiff", nodata=NODATA, compress="deflate", tiled=True, blockxsize=512,
                        blockysize=512, BIGTIFF="IF_SAFER")
            with rasterio.open(up, "w", **prof) as d:
                for _, w in s.block_windows(1):
                    a = s.read(window=w)
                    d.write(np.where(np.isfinite(a), a, NODATA).astype(prof["dtype"]), window=w)
                d.descriptions = s.descriptions
        raw.unlink()
    blob.upload_from_filename(str(up), timeout=600)
    up.unlink()
    return f"gs://{BUCKET}/{PREFIX}{name}"


def upload(client, names):
    _folder()
    bucket = _bucket(client)
    tasks = {}
    for an in names:
        if an == "adm1":
            continue
        aid = f"{FOLDER}/{an}"
        if _exists(aid):
            print(f"{an}: exists")
            continue
        files, pyr, props = ASSETS[an]
        tilesets, bands = [], []
        single = len({tuple(b) for _, b, _ in files}) == 1 and len(files) > 1     # mosaic of stripes
        if single:
            uris = [_send(bucket, f) for f, _, _ in files]
            tilesets = [{"id": "ts", "sources": [{"uris": [u]} for u in uris]}]
            _, bnames, nd = files[0]
            bands = [{"id": b, "tilesetId": "ts", "tilesetBandIndex": i, "pyramidingPolicy": pyr,
                      "missingData": {"values": [nd]}} for i, b in enumerate(bnames)]
        else:
            for k, (f, bnames, nd) in enumerate(files):
                u = _send(bucket, f)
                tilesets.append({"id": f"ts{k}", "sources": [{"uris": [u]}]})
                bands += [{"id": b, "tilesetId": f"ts{k}", "tilesetBandIndex": i, "pyramidingPolicy": pyr,
                           "missingData": {"values": [nd]}} for i, b in enumerate(bnames)]
        manifest = {"name": aid, "tilesets": tilesets, "bands": bands,
                    "properties": {**props, "source": "github.com/fcoliveira-utfpr/holdridge_latam release dados-v0.1"}}
        tid = ee.data.newTaskId()[0]
        ee.data.startIngestion(tid, manifest)
        tasks[an] = tid
        print(f"{an}: ingestion started ({tid})", flush=True)
    if "adm1" in names and not _exists(f"{FOLDER}/adm1"):
        gj = json.loads((ROOT / "dados" / "adm1_latam.geojson").read_text())
        fc = ee.FeatureCollection([ee.Feature(ee.Geometry(f["geometry"], geodesic=False),
                                              {k: v for k, v in f["properties"].items() if v is not None})
                                   for f in gj["features"]])
        t = ee.batch.Export.table.toAsset(fc, "holdridge_latam adm1", f"{FOLDER}/adm1")
        t.start()
        tasks["adm1"] = t.id
        print(f"adm1: export started ({t.id})", flush=True)
    return tasks


def status():
    for t in ee.data.getTaskList()[:40]:
        if "holdridge" in t.get("description", "") or FOLDER in str(t):
            print(t.get("state"), t.get("description"), t.get("error_message", ""))
    for a in ee.data.listAssets({"parent": FOLDER}).get("assets", []):
        print("asset", a["name"].split("/")[-1], a["type"])


def cleanup(client):
    b = client.lookup_bucket(BUCKET)
    if b is not None:
        for blob in b.list_blobs(prefix=PREFIX):
            blob.delete()
        print(f"gs://{BUCKET}/{PREFIX} emptied")
        if BUCKET == "fcoliveira-holdridge-latam-tmp":      # only the bucket this script creates
            b.delete()
            print(f"bucket gs://{BUCKET} deleted")


def main(step="upload", *names):
    client = init()
    if step == "upload":
        names = list(names) or [*ASSETS, "adm1"]
        upload(client, names)
    elif step == "status":
        status()
    elif step == "cleanup":
        cleanup(client)


if __name__ == "__main__":
    main(*sys.argv[1:])
