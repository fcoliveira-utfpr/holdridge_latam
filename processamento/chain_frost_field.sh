#!/bin/bash
# Regional frost bias (10/12/2026): frost map with the v02c bias field → zones LATAM and CRI (zones only; the
# variables do not depend on frost) → change vs the b = −2.4 version → v02b scores of the new map.
cd "$(dirname "$0")" || exit 1
PY="caffeinate -i ../.venv/bin/python -u -W ignore"
D=$(date +%Y%m%d_%H%M)
run() { echo "$(date '+%F %T') $1"; shift; "$@" || { echo "$(date '+%F %T') FAILED: $*"; exit 1; }; }
run "p04b frost (bias field)" env HOLDRIDGE_DOMAIN=LATAM $PY p04b_frost.py frost > ../logs/p04b_frost_field_$D.log 2>&1
run "p04 LATAM zones"         env HOLDRIDGE_DOMAIN=LATAM $PY p04_classify.py > ../logs/p04_classify_latam_field_$D.log 2>&1
run "p04 CRI zones"           env HOLDRIDGE_DOMAIN=CRI $PY p04_classify.py > ../logs/p04_classify_cri_field_$D.log 2>&1
run "v02d change LATAM"       env HOLDRIDGE_DOMAIN=LATAM $PY v02d_frost_change.py > ../logs/v02d_frost_change_latam_$D.log 2>&1
run "v02d change CRI"         env HOLDRIDGE_DOMAIN=CRI $PY v02d_frost_change.py > ../logs/v02d_frost_change_cri_$D.log 2>&1
run "v02b on the new map"     env HOLDRIDGE_DOMAIN=LATAM $PY v02b_frost_official.py > ../logs/v02b_frost_official_field_$D.log 2>&1
echo "$(date '+%F %T') chain done"
