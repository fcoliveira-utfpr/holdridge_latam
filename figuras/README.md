# figuras/

Exploratory figures for looking at the data; they are not the paper figures. Some may later go to the
supplementary material if they hold up.

- `f01_exploratory.py`: inputs (elevation, temperature, precipitation), latitude × month heatmaps, lapse-rate
  check, land mask, and the Costa Rica proof-of-concept life zones. Reads from the Release at reduced resolution;
  cache in `dados_brutos/_cache_figures/` (not in git).
- `exploratory/*.png`: outputs (small; kept in git).

Run: `.venv/bin/python figuras/f01_exploratory.py [name ...]`
