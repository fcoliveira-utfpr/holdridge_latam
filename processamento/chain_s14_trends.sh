#!/bin/bash
# Review round 1 (S14): ERA5-Land trends and detrended Pettitt; then TerraClimate trends again (adds detrended Pettitt).
cd "$(dirname "$0")"
PY=../.venv/bin/python
export HOLDRIDGE_DOMAIN=LATAM
echo "=== ERA5-Land $(date +%H:%M)"; P09_SOURCE=era5land $PY -u p09_trends.py
echo "=== TerraClimate trends $(date +%H:%M)"; $PY -u p09_trends.py trends
echo "=== done $(date +%H:%M)"
