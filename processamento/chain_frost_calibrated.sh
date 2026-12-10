#!/bin/bash
# Frost-calibrated bias field (v02f, 10/12/2026): frost map → zones LATAM and CRI (zones only) → change vs the
# previous versions → GSOD and official-station scores of the new map → V8 sensitivity (threshold 0.1 / 1 d/yr,
# critical temperature line). Run after v02f_frost_calibrated_field.py has published the field.
cd "$(dirname "$0")" || exit 1
PY="caffeinate -i ../.venv/bin/python -u -W ignore"
D=$(date +%Y%m%d_%H%M)
run() { echo "$(date '+%F %T') $1"; shift; "$@" || { echo "$(date '+%F %T') FAILED: $*"; exit 1; }; }
L=LATAM
run "p04b frost (calibrated field)" env HOLDRIDGE_DOMAIN=$L $PY p04b_frost.py frost > ../logs/p04b_frost_calib_$D.log 2>&1
run "p04 LATAM zones" env HOLDRIDGE_DOMAIN=$L $PY p04_classify.py > ../logs/p04_classify_latam_calib_$D.log 2>&1
run "p04 CRI zones"   env HOLDRIDGE_DOMAIN=CRI $PY p04_classify.py > ../logs/p04_classify_cri_calib_$D.log 2>&1
for v in _tminfield _b-2.4; do
  run "v02d LATAM $v" env HOLDRIDGE_DOMAIN=$L $PY v02d_frost_change.py $v > ../logs/v02d_frost_change_latam${v}_$D.log 2>&1
done
run "v02e GSOD scores" env HOLDRIDGE_DOMAIN=$L $PY v02e_frost_gsod.py analyse > ../logs/v02e_frost_gsod_calib_$D.log 2>&1
run "v02b official scores" env HOLDRIDGE_DOMAIN=$L $PY v02b_frost_official.py > ../logs/v02b_frost_official_calib_$D.log 2>&1
for v in _frost0.1 _frost1 _critline; do
  case $v in
    _frost0.1) E="HOLDRIDGE_FROST_THRESHOLD=0.1" ;;
    _frost1)   E="HOLDRIDGE_FROST_THRESHOLD=1" ;;
    _critline) E="HOLDRIDGE_NO_FROST=1" ;;
  esac
  run "p04 LATAM $v" env HOLDRIDGE_DOMAIN=$L HOLDRIDGE_VARIANT=$v $E $PY p04_classify.py > ../logs/p04_classify_latam${v}_$D.log 2>&1
  run "v02d LATAM $v" env HOLDRIDGE_DOMAIN=$L $PY v02d_frost_change.py $v > ../logs/v02d_frost_change_latam${v}_$D.log 2>&1
done
echo "$(date '+%F %T') chain done"
