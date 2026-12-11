#!/bin/bash
# V8 variant: hourly biotemperature (from V2/v02g) → zones-only p04 LATAM (CRI has no tasmin normal; v02d covers it), then v02d change tables.
cd "$(dirname "$0")"
export PATH=/usr/local/bin:$PATH
PY=../.venv/bin/python
D=$(date +%Y%m%d_%H%M)
run() { echo "$(date '+%F %T') $1"; shift; caffeinate -i "$@" || { echo "$(date '+%F %T') FAILED"; exit 1; }; }
run "p04 LATAM _bthourly" env HOLDRIDGE_DOMAIN=LATAM HOLDRIDGE_VARIANT=_bthourly HOLDRIDGE_BT_HOURLY=1 $PY -u -W ignore p04_classify.py > ../logs/p04_classify_latam_bthourly_$D.log 2>&1
run "v02d LATAM _bthourly" env HOLDRIDGE_DOMAIN=LATAM $PY -u -W ignore v02d_frost_change.py _bthourly > ../logs/v02d_frost_change_latam_bthourly_$D.log 2>&1
echo "$(date '+%F %T') chain done"
