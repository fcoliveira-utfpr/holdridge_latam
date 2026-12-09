#!/bin/bash
# Corrected frost map (p04b) → CRI and LATAM life zones with library 1.5.2 + frost.
cd "$(dirname "$0")" || exit 1
P=../.venv/bin/python; D=$(date +%Y%m%d_%H%M)
HOLDRIDGE_DOMAIN=LATAM caffeinate -i $P -u -W ignore p04b_frost.py frost > ../logs/p04b_frost_${D}_corr.log 2>&1 || { echo "p04b failed"; exit 1; }
echo "$(date '+%F %T') frost map done"
HOLDRIDGE_DOMAIN=CRI caffeinate -i $P -u -W ignore p04_classify.py > ../logs/p04_classify_cri_${D}.log 2>&1 || { echo "CRI failed"; exit 1; }
echo "$(date '+%F %T') CRI done"
HOLDRIDGE_DOMAIN=LATAM caffeinate -i $P -u -W ignore p04_classify.py > ../logs/p04_classify_latam_${D}.log 2>&1 || { echo "LATAM failed"; exit 1; }
echo "$(date '+%F %T') LATAM done"
