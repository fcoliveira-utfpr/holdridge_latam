#!/bin/bash
# Night queue (10–11/12/2026, ~5 h): waits for chain_reference.sh (1961–1990 map), then
#   p05 change 1961–90 → 1991–2020 + V5 against 1961–90;
#   V8 sensitivities on LATAM (zones only, each p04 ~30 min + v02d + v05).
# A failed step is logged and the queue goes on. Completed p04 variants are skipped (Release check).
cd "$(dirname "$0")"
export PATH=/usr/local/bin:$PATH HOLDRIDGE_DOMAIN=LATAM
PY="../.venv/bin/python -u -W ignore"
D=$(date +%Y%m%d_%H%M)
run() { local name=$1 log=$2; shift 2; echo "$(date '+%F %T') $name"; "$@" > ../logs/${log}_$D.log 2>&1 || echo "$(date '+%F %T') FAILED: $name (see logs/${log}_$D.log)"; }
while pgrep -f chain_reference.sh > /dev/null; do sleep 120; done
echo "$(date '+%F %T') chain_reference finished: $(tail -1 $(ls -t ../logs/chain_reference_* | head -1))"
run "p05 change 1961-90 -> 1991-2020" p05_change $PY p05_change.py
run "v05 vs 1961-90" v05_literature_1961_1990 $PY v05_literature.py _1961_1990
for v in _t+0.5 _t-0.5 _p+10 _p-10 _hex-centroid _region-thermal _pet-pm; do
  case $v in
    _t+0.5) E="HOLDRIDGE_T_OFFSET=0.5" ;;
    _t-0.5) E="HOLDRIDGE_T_OFFSET=-0.5" ;;
    _p+10) E="HOLDRIDGE_P_FACTOR=1.1" ;;
    _p-10) E="HOLDRIDGE_P_FACTOR=0.9" ;;
    _hex-centroid) E="HOLDRIDGE_HEX_METHOD=centroide" ;;
    _region-thermal) E="HOLDRIDGE_REGION_BY=termica" ;;
    _pet-pm) E="HOLDRIDGE_PET=pm" ;;
  esac
  run "p04 LATAM $v" p04_classify_latam$v env HOLDRIDGE_VARIANT=$v $E $PY p04_classify.py
  run "v02d $v" v02d_frost_change_latam$v $PY v02d_frost_change.py $v
  run "v05 $v" v05_literature$v $PY v05_literature.py $v
done
echo "$(date '+%F %T') night queue done"
