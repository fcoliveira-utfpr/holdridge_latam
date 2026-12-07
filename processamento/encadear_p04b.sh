#!/bin/bash
# Waits for p02 (tasmin normals) to finish, then builds the 1 km frost-day map (p04b frost).
cd "$(dirname "$0")" || exit 1
while pgrep -f "p02_normais.py" >/dev/null; do sleep 60; done
L=../logs/p04b_frost_$(date +%Y%m%d_%H%M).log
echo "$(date '+%F %T') p02 finished; launching p04b frost → $L"
HOLDRIDGE_DOMINIO=LATAM caffeinate -i ../.venv/bin/python -u -W ignore p04b_frost.py frost > "$L" 2>&1
echo "$(date '+%F %T') p04b finished (code $?)"
