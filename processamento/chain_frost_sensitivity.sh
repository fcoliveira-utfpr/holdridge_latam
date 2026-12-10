#!/bin/bash
# V8 frost sensitivity (10/12/2026): LatAm zones with frost threshold 0.1 and 1 day/yr and with the critical
# temperature line (no frost map), zones only; then v02d (area that changes zone vs the main map) for each.
cd "$(dirname "$0")" || exit 1
PY="caffeinate -i ../.venv/bin/python -u -W ignore"
D=$(date +%Y%m%d_%H%M)
run() { echo "$(date '+%F %T') $1"; shift; "$@" || { echo "$(date '+%F %T') FAILED: $*"; exit 1; }; }
for v in _frost0.1 _frost1 _critline; do
  case $v in
    _frost0.1) E="HOLDRIDGE_FROST_THRESHOLD=0.1" ;;
    _frost1)   E="HOLDRIDGE_FROST_THRESHOLD=1" ;;
    _critline) E="HOLDRIDGE_NO_FROST=1" ;;
  esac
  run "p04 LATAM $v" env HOLDRIDGE_DOMAIN=LATAM HOLDRIDGE_VARIANT=$v $E $PY p04_classify.py \
      > ../logs/p04_classify_latam${v}_$D.log 2>&1
  run "v02d LATAM $v" env HOLDRIDGE_DOMAIN=LATAM $PY v02d_frost_change.py $v > ../logs/v02d_frost_change_latam${v}_$D.log 2>&1
done
echo "$(date '+%F %T') chain done"
