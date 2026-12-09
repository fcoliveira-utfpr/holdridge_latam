#!/bin/bash
# Validation chain (09/12/2026): waits for the running jobs, then
#   1. INMET Tmin (interactive GEE aggregation) → cancel the queued batch exports → v02b (frost, official networks)
#   2. V1 download (GHCN-D + GSOD) → a second download pass (retries stations that failed) → V1 analysis
# Each step logs to logs/<step>_<date>.log. Run from processamento/: nohup ./chain_validation.sh > ../logs/chain_validation.log 2>&1 &
cd "$(dirname "$0")"
P=../.venv/bin/python; D=$(date +%Y%m%d_%H%M)
export HOLDRIDGE_DOMAIN=LATAM

echo "$(date) waiting for the INMET Tmin aggregation"
while pgrep -f "gee_inmet_tmin.py interactive" >/dev/null; do sleep 60; done
$P -u gee_inmet_tmin.py interactive >> ../logs/gee_inmet_tmin_$D.log 2>&1     # resumes missing years, if any
if [ -f ../dados/v02_inmet_tmin_monthly.csv ]; then
  $P - <<'EOF'
import ee
ee.Initialize(project="mapbiomas-brazil")
for t in open("../dados_brutos/gee_inmet_tmin_tasks.txt").read().split():
    try:
        ee.data.cancelTask(t); print("cancelled batch export", t)
    except Exception as e:
        print("cancel", t, e)
EOF
  echo "$(date) v02b"
  $P -u v02b_frost_official.py > ../logs/v02b_frost_official_$D.log 2>&1
fi

echo "$(date) waiting for the V1 download"
while pgrep -f "v01_input_stations.py$" >/dev/null; do sleep 60; done
echo "$(date) V1 second download pass + analysis"
$P -u v01_input_stations.py download > ../logs/v01_inputs_latam_${D}_pass2.log 2>&1
$P -u v01_input_stations.py analyse > ../logs/v01_inputs_latam_${D}_analyse.log 2>&1
echo "$(date) chain done"
