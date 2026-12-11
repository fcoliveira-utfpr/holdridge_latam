#!/bin/bash
# Rerun of the V8 hex-centroid variant (failed in the night queue: missing BT keys with 'centroide').
cd "$(dirname "$0")"
export PATH=/usr/local/bin:$PATH HOLDRIDGE_DOMAIN=LATAM
PY="../.venv/bin/python -u -W ignore"
D=$(date +%Y%m%d_%H%M); v=_hex-centroid
run() { local name=$1 log=$2; shift 2; echo "$(date '+%F %T') $name"; "$@" > ../logs/${log}_$D.log 2>&1 || echo "$(date '+%F %T') FAILED: $name (see logs/${log}_$D.log)"; }
rm -f ../dados_brutos/_tmp/*_tmp.tif
run "p04 LATAM $v" p04_classify_latam$v env HOLDRIDGE_VARIANT=$v HOLDRIDGE_HEX_METHOD=centroide $PY p04_classify.py
run "v02d $v" v02d_frost_change_latam$v $PY v02d_frost_change.py $v
run "v05 $v" v05_literature$v $PY v05_literature.py $v
echo "$(date '+%F %T') done"
