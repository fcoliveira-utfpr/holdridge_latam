#!/bin/bash
# Waits for p02 (LATAM normals) to finish; if the 36 monthly normals are in the Release, launches p04.
cd "$(dirname "$0")" || exit 1
while pgrep -f "p02_normals.py" >/dev/null; do sleep 60; done
n=$(gh release view dados-v0.1 -R fcoliveira-utfpr/holdridge_latam --json assets -q '[.assets[].name|select(test("^chelsa_latam_(tas|pr|pet)_normal_1991_2020_m[0-9]{2}\\.tif$"))]|length')
echo "$(date '+%F %T') p02 finished; monthly normals in the Release: $n/36"
if [ "$n" = "36" ]; then
  L=../logs/p04_classify_latam_$(date +%Y%m%d_%H%M).log
  echo "launching p04 → $L"
  HOLDRIDGE_DOMAIN=LATAM caffeinate -i ../.venv/bin/python -u -W ignore p04_classify.py > "$L" 2>&1
  echo "$(date '+%F %T') p04 finished (code $?)"
else
  echo "normals missing: relaunch p02 (see memoria_projeto.md)"
fi
