#!/bin/bash
# Review round 1 (R3): rerun the point-sample analyses with the design weights.
cd "$(dirname "$0")"
export HOLDRIDGE_DOMAIN=LATAM
PY=../.venv/bin/python
for s in "p09b_attribution.py attribution" "p09d_robust.py" "p09e_holdridge_space.py" "p09f_moving_normals.py analyse"; do
  echo "=== $s $(date +%H:%M)"
  $PY -u $s || echo "FAILED: $s"
done
echo "=== done $(date +%H:%M)"
