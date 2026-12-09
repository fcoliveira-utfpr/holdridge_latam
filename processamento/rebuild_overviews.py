# -*- coding: utf-8 -*-
"""Rebuilds the overviews of Release assets (downloads to _tmp, rewrites as COG, uploads with --clobber, deletes).
Usage: python rebuild_overviews.py [--cat] name1.tif name2.tif ...   (--cat = category map: mode)"""
import sys

import requests
import rasterio
from rasterio.shutil import copy as rio_copy

import release as R


def rebuild(name, categorical):
    raw = R.temp_path("orig_" + name)
    with requests.get(R.url(name), stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(raw, "wb") as f:
            for chunk in r.iter_content(1 << 22):
                f.write(chunk)
    profile = R.COG_PROFILE_CAT if categorical else R.COG_PROFILE
    with rasterio.open(raw) as s:
        pred = 3 if s.dtypes[0] == "float32" else 2
    dest = R.temp_path(name)
    rio_copy(raw, dest, driver="COG", **{**{k: v for k, v in profile.items() if k != "driver"},
                                         "predictor": pred, "overviews": "IGNORE_EXISTING"})
    raw.unlink()
    R.publish(dest)


if __name__ == "__main__":
    cat = "--cat" in sys.argv
    for n in [a for a in sys.argv[1:] if a != "--cat"]:
        rebuild(n, cat)
