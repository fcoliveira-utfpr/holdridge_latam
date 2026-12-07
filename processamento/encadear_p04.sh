#!/bin/bash
# Espera o p02 (normais LATAM) terminar; se as 36 normais mensais estiverem no Release, lança o p04.
cd "$(dirname "$0")" || exit 1
while pgrep -f "p02_normais.py" >/dev/null; do sleep 60; done
n=$(gh release view dados-v0.1 -R fcoliveira-utfpr/holdridge_latam --json assets -q '[.assets[].name|select(test("^chelsa_latam_(tas|pr|pet)_normal_1991_2020_m[0-9]{2}\\.tif$"))]|length')
echo "$(date '+%F %T') p02 terminou; normais mensais no release: $n/36"
if [ "$n" = "36" ]; then
  L=../logs/p04_classificar_latam_$(date +%Y%m%d_%H%M).log
  echo "lançando p04 → $L"
  HOLDRIDGE_DOMINIO=LATAM caffeinate -i ../.venv/bin/python -u -W ignore p04_classificar.py > "$L" 2>&1
  echo "$(date '+%F %T') p04 terminou (código $?)"
else
  echo "faltam normais: relançar o p02 (ver memoria_projeto.md)"
fi
