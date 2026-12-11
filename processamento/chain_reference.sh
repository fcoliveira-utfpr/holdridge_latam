#!/bin/bash
# Reference normal 1961–1990 by the delta method (gee_delta_reference.py → p02): frost map, then the full p04 LATAM.
cd "$(dirname "$0")"
export PATH=/usr/local/bin:$PATH
PY=../.venv/bin/python
D=$(date +%Y%m%d_%H%M)
run() { echo "$(date '+%F %T') $1"; shift; caffeinate -i "$@" || { echo "$(date '+%F %T') FAILED"; exit 1; }; }
run "p04b frost 1961-1990" env HOLDRIDGE_DOMAIN=LATAM $PY -u -W ignore p04b_frost.py frost reference > ../logs/p04b_frost_reference_$D.log 2>&1
run "p04 LATAM 1961-1990" env HOLDRIDGE_DOMAIN=LATAM $PY -u -W ignore p04_classify.py reference > ../logs/p04_classify_latam_reference_$D.log 2>&1
echo "$(date '+%F %T') chain done"
