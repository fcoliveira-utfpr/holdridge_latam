# -*- coding: utf-8 -*-
"""Heavy files in GitHub Releases, read straight from the URL (no local copy).

Flow of each heavy output:
    path = release.temp_path("zonas_cri_1991_2020.tif")   # write here (COG)
    ... write ...
    release.publish(path)                                  # upload to the Release and delete the local copy
Reading:
    with rasterio.open(release.vsi("zonas_cri_1991_2020.tif")) as src: ...
Resuming:
    if release.exists("zonas_cri_1991_2020.tif"): skip

The repository must be public for /vsicurl/ to work without a token.
GitHub limit: 2 GiB per asset (split by stripe/country beyond that).
"""
import functools
import hashlib
import json
import shutil
import subprocess
import time
from pathlib import Path

import certifi

import config as C

REPO = "fcoliveira-utfpr/holdridge_latam"
TAG = "dados-v0.1"                       # change with each data version (dados-v1.0 = DOI/Zenodo)
TMP_DIR = C.ROOT / "dados_brutos" / "_tmp"   # transit only; emptied after each upload
SCALE_TAG = "escala"                     # raster tag holding the integer scale factor (data contract)

# GDAL options for efficient remote reading
# GDAL_CURL_CA_BUNDLE: the CA bundle shipped inside the rasterio wheel lacks the newer Let's Encrypt chain that
# release-assets.githubusercontent.com uses since Dec 2026 ("SSL certificate problem" on every /vsicurl/ read)
GDAL_ENV = dict(GDAL_CURL_CA_BUNDLE=certifi.where(),
                GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif,.vrt",
                GDAL_HTTP_MULTIRANGE="YES", GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES",
                VSI_CACHE="TRUE", GDAL_CACHEMAX=256, GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="3")

# COG profile for the outputs (partial reads through /vsicurl/). Overviews: average for continuous variables;
# category maps (boundaries, zones) use COG_PROFILE_CAT (mode): interpolation invents codes.
COG_PROFILE = dict(driver="COG", compress="DEFLATE", predictor=2, blocksize=512, overviews="AUTO",
                   resampling="AVERAGE", BIGTIFF="IF_SAFER")
COG_PROFILE_CAT = {**COG_PROFILE, "resampling": "MODE"}


def retry(fn, *args, tries=6, wait=20, **kw):
    """Calls fn, retrying remote read errors (a /vsicurl/ read can fail after GDAL's own retries when the network
    hiccups; a multi-hour run should not die on it)."""
    import rasterio.errors
    for t in range(tries):
        try:
            return fn(*args, **kw)
        except (rasterio.errors.RasterioIOError, OSError) as e:
            if t == tries - 1:
                raise
            print(f"    read retry {t + 1}/{tries - 1} in {wait * (t + 1)} s: {str(e)[:100]}", flush=True)
            time.sleep(wait * (t + 1))


def url(name, tag=TAG):
    return f"https://github.com/{REPO}/releases/download/{tag}/{name}"


def vsi(name, tag=TAG):
    """GDAL path to read the remote asset (uses the temporary copy if it has not been uploaded yet)."""
    local = TMP_DIR / name
    return str(local) if local.exists() else "/vsicurl/" + url(name, tag)


def src(name, tag=TAG):
    """Path or URL of a non-raster asset (CSV, xlsx, zip): the transit copy if present, else the public URL."""
    local = TMP_DIR / name
    return str(local) if local.exists() else url(name, tag)


def read_bytes(name, tag=TAG):
    """Content of an asset as an in-memory buffer (requests + certifi: avoids the CA problem of urllib)."""
    import io
    import requests
    s = src(name, tag)
    if not s.startswith("http"):
        return open(s, "rb")
    for t in range(5):
        try:
            r = requests.get(s, timeout=300)
            r.raise_for_status()
            return io.BytesIO(r.content)
        except requests.RequestException:
            if t == 4:
                raise
            time.sleep(5 * (t + 1))


def read_csv(name, tag=TAG, **kw):
    """Tables of the validation live in the Release (not in git): read them straight from the URL."""
    import pandas as pd
    return pd.read_csv(read_bytes(name, tag), **kw)


def write_csv(df, name, tag=TAG, **kw):
    """Writes a table to the Release (via the transit folder, deleted after the upload)."""
    path = temp_path(name)
    df.to_csv(path, index=False, **kw)
    publish(path, tag)


def vrt_or_tif(tif_name, tag=TAG):
    """Striped outputs (p04 vars) are published as row-stripe COGs plus a .vrt mosaic; older runs as one .tif.
    Returns the .vrt name if it is in the Release, otherwise the .tif name."""
    vrt = tif_name.replace(".tif", ".vrt")
    return vrt if exists(vrt, tag) else tif_name


def temp_path(name):
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    return TMP_DIR / name


def _gh(*args):
    return subprocess.run(["gh", *args, "-R", REPO], check=True, capture_output=True, text=True).stdout


def ensure_release(tag=TAG, title=None):
    try:
        _gh("release", "view", tag)
    except subprocess.CalledProcessError:
        _gh("release", "create", tag, "--title", title or f"Data {tag}",
            "--notes", "Heavy files of holdridge_latam (COG). Read through /vsicurl/ or download.")
    assets.cache_clear()


@functools.lru_cache(maxsize=None)
def assets(tag=TAG):
    """Names of the assets already published (cached; cleared at each publication)."""
    try:
        out = _gh("release", "view", tag, "--json", "assets")
    except subprocess.CalledProcessError:
        return frozenset()
    return frozenset(a["name"] for a in json.loads(out)["assets"])


def exists(name, tag=TAG):
    return name in assets(tag)


def _md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def _wait_cdn(name, local_md5, tag=TAG, max_min=20):
    """After an asset of the same name is replaced, the public link (CDN) may serve the old version for a few
    minutes. Waits until the download matches the local file."""
    import requests
    for _ in range(max_min * 2):
        h = hashlib.md5()
        with requests.get(url(name, tag), stream=True, timeout=120) as r:
            for chunk in r.iter_content(1 << 22):
                h.update(chunk)
        if h.hexdigest() == local_md5:
            return
        time.sleep(30)
    raise RuntimeError(f"CDN still serves an old version of {name} after {max_min} min")


def publish(path, tag=TAG, delete=True):
    """Uploads the file to the Release (replacing it if it exists) and deletes the local copy. Waits for the public
    link to serve the new version before deleting (avoids reading the old version right after)."""
    path = Path(path)
    ensure_release(tag)
    replaces = exists(path.name, tag)
    _gh("release", "upload", tag, str(path), "--clobber")
    assets.cache_clear()
    # always check: a name may have been used before by an asset that was renamed or deleted (CDN cache)
    _wait_cdn(path.name, _md5(path), tag)
    if delete:
        path.unlink()
    print(f"  ↑ release {tag}: {path.name}" + (" (replaced; CDN checked)" if replaces else ""), flush=True)


def clear_tmp():
    shutil.rmtree(TMP_DIR, ignore_errors=True)
