# figuras/

Exploratory figures for looking at the data; they are not the paper figures. Some may later go to the
supplementary material if they hold up.

- `f01_exploratory.py`: inputs (elevation, temperature, precipitation), latitude × month heatmaps, lapse-rate
  check, land mask, and the Costa Rica proof-of-concept life zones. Reads from the Release at reduced resolution;
  cache in `dados_brutos/_cache_figures/` (not in git).
- `exploratory/*.png`: outputs (small; kept in git).

Run: `.venv/bin/python figuras/f01_exploratory.py [name ...]`

## Results (`f02_results.py` → `results/*.png`)

Figures for following the runs (exploratory, not the paper figures yet). Read from the Release at 1/4 (~4 km);
re-run after each new variant: `.venv/bin/python figuras/f02_results.py [maps_periods change transitions
sensitivity_maps sensitivity_bars v05]`.

- `r01_zones_1961_1990_vs_1991_2020.png`: both periods, 2-D palette (hue = humidity province, lightness = thermal class).
- `r02_change_1961_1990_to_1991_2020.png`: kind of zone change (warmer/colder first, then drier/wetter) + by country (p05).
- `r03_transitions.png`: 25 largest zone transitions between the periods.
- `r04_sensitivity_maps.png`: where each V8 variant differs from the main map.
- `r05_sensitivity_area_changed.png`: % area changed per variant, LatAm and by country (v02d tables).
- `r06_v05_agreement_variants.png`: agreement with the national maps for the main map, 1961–90 and each variant.
- `r07_v09_monte_carlo.png`: V9, probability of keeping the zone and entropy under the V1 input errors; class areas with 95% CI.
- `r08_v10_stability.png`: V10, % of the years 1991–2020 in the normal zone (points) and area outside its zone per year.
- `r09_trends_1981_2024.png`: §3.4 B, Sen slope per decade of thermal BT, log₂P and log₂ PET ratio (TerraClimate 0.1°), hatched where not FDR-significant.
- `r10_velocity_belt_ascent.png`: §3.4 D, climate velocity of thermal BT and the median elevation of each montane belt by latitude (Andes; Mexico & Central America), 1961–90 vs 1991–2020, with the shift per decade (95% block-bootstrap CI).
- `r11_holdridge_space_time_to_limit.png`: §3.4 C, direction of the 1961–90 → 1991–2020 movement in (log₂ P, log₂ BTt), the vectors, and the years to the next zone limit if the 1981–2024 trend continues.
- `r12_moving_normals_emergence.png`: §3.4 F, moving 30-year normals 1930–2024 (CRU to 1957, TerraClimate after): area in another zone than 1961–90, by kind, and the year of emergence per point.
