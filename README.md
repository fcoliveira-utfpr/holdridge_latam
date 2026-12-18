<div align="center">

# Thermal or hydric?
### Partitioning the observed change in Holdridge life-zone climates of continental Latin America

**Full Holdridge classification (life zone × latitudinal region × altitudinal belt) at 1 km, 1961–1990 and 1991–2020,<br>
validated against the national life-zone maps, with the observed change split into its thermal and hydric parts.**

[![Manuscript](https://img.shields.io/badge/manuscript-in%20preparation-orange)](artigo/manuscript_v2.md)
[![Data release](https://img.shields.io/github/v/release/fcoliveira-utfpr/holdridge_latam?label=data%20release)](https://github.com/fcoliveira-utfpr/holdridge_latam/releases/tag/dados-v0.1)
[![Interactive map](https://img.shields.io/badge/interactive%20map-ES%20%C2%B7%20PT%20%C2%B7%20EN-2ea44f)](https://fcoliveira-utfpr.github.io/holdridge_latam/mapa.html)
[![Atlas](https://img.shields.io/badge/atlas-21%20countries%20%C2%B7%20370%20units-blue)](https://fcoliveira-utfpr.github.io/holdridge_latam/)
![Python](https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white)
![Earth Engine](https://img.shields.io/badge/Google%20Earth%20Engine-app-4285F4?logo=googleearth&logoColor=white)

<img src="figuras/manuscript/fig1_zones.png" width="820" alt="Life-zone climates of continental Latin America, 1991–2020">

<sub><b>Figure 1.</b> Life-zone climates of continental Latin America, 1991–2020 (CHELSA V2.1, 30″), coloured by thermal class × humidity province.</sub>

</div>

---

## Contents

- [Overview](#overview)
- [Key findings](#key-findings)
- [Explore the results](#explore-the-results)
- [Data products](#data-products)
- [Methods at a glance](#methods-at-a-glance)
- [Repository structure](#repository-structure)
- [Reproducing the analysis](#reproducing-the-analysis)
- [Figures and the scripts behind them](#figures-and-the-scripts-behind-them)
- [Manuscript](#manuscript)
- [Input data and credits](#input-data-and-credits)
- [How to cite](#how-to-cite)
- [License](#license)

---

## Overview

The Holdridge life-zone system classifies climate by three axes (biotemperature, annual precipitation and the
potential evapotranspiration ratio) plus a latitudinal region and an altitudinal belt. National life-zone maps of
Latin America were drawn decades ago, by hand and with different rules, and the same classes are used today to
stratify ecological zones in greenhouse-gas inventories (FAO, IPCC Tier 1).

This repository holds the code, data and manuscript of a study that asks:

1. **How well does a 1 km map of the full classification reproduce the national maps?**
2. **Which part of the observed change in life-zone climate is thermal and which is hydric**, and how much of it
   exceeds the uncertainty of the climate data and early twentieth-century variability?
3. **What does the change imply for the national maps and for the FAO and IPCC zones** used in inventories?

| | |
|---|---|
| **Location** | Mexico, Central America and continental South America (20.3 million km², 21 countries and territories) |
| **Resolution** | 30 arc-seconds (~1 km), CHELSA V2.1 grid |
| **Time period** | 1901–2024; map normals 1961–1990 and 1991–2020 |
| **Classification** | Holdridge (1967) and Lugo et al. (1999), via [`agrometeorologiapy`](https://pypi.org/project/agrometeorologiapy/) 1.6.0 |
| **Target journal** | *Global Ecology and Biogeography* (Research Article) |

## Key findings

- **Agreement with the national maps.** The map agrees in quantity with the national life-zone maps at **63–82 %**
  of zone area, above all null references.
- **11.8 %** of Latin America changed life-zone climate between 1961–1990 and 1991–2020.
  Temperature alone explains **49 %** of the change and precipitation alone **43 %**.
- **The thermal signal is robust; the hydric one is not (yet).** Three products without shared rain gauges reproduce
  about half of the change (≈ 6 % of the area). In CRU TS the 1961–1990 → 1991–2020 change (12.5 %) exceeds every
  earlier 30-year difference (6.4–8.7 %), and its *warmer* part (5.5 %) exceeds both that spread (≤ 2.4 %) and the
  disagreement between products.
- **Andean belt limits rose 50–70 m.**
- **National maps disagree with the present climate mostly by method, not by age.** Agreement of the Brazilian,
  Argentine and Colombian maps with moving 30-year windows behaves like a uniform temperature shift, so it cannot date
  the maps; the Brazilian map matches a climate ≥ 1.5 °C cooler than any window since 1901.
- **Inventory zones.** 9.4 % of the area changed FAO level I Holdridge zone and 7.1 % changed IPCC climate zone
  (only 1.5 % by temperature group). Three products reproduce 77 % of the thermal and 31 % of the hydric IPCC change.

> **Bottom line:** maps used to stratify inventory factors should be recomputed from current normals and published
> with layers that separate the thermal and hydric signals.

<div align="center">
<img src="figuras/manuscript/fig4_change.png" width="820" alt="Kind of life-zone change between 1961–1990 and 1991–2020">

<sub><b>Figure 5.</b> Kind of life-zone change between 1961–1990 and 1991–2020 and its robustness across climate products.</sub>
</div>

## Explore the results

| Resource | What you get |
|---|---|
| 🗺️ [**Interactive map**](https://fcoliveira-utfpr.github.io/holdridge_latam/mapa.html) | Leaflet viewer: zones of both periods, change, thermal class, humidity province, region, belt, trends, climate velocity, Monte Carlo confidence. Click a point for its zone, composition and climogram; download CSV. Shareable URLs (`?camada=&pais=&unidade=&ponto=lat,lon&lang=`). |
| 📘 [**Atlas**](https://fcoliveira-utfpr.github.io/holdridge_latam/) | Country and first-level-unit summaries (370 units) in Spanish, Portuguese and English: composition, change, axes, normals, trends, uncertainty. |
| 🌎 **Earth Engine app** ([`gee/`](gee/)) | Full classification computed live in GEE, moving 30-year normals 1987–2024 with a slider, FAO and IPCC zones, point time series. *URL added on publication.* |
| 📦 [**Data release**](https://github.com/fcoliveira-utfpr/holdridge_latam/releases/tag/dados-v0.1) | Cloud-optimised GeoTIFFs and all tables behind the figures (see below). |

## Data products

All rasters are **Cloud-Optimised GeoTIFFs** on the CHELSA 30″ grid (EPSG:4326), published as assets of the
GitHub Release [`dados-v0.1`](https://github.com/fcoliveira-utfpr/holdridge_latam/releases/tag/dados-v0.1).
They can be read without downloading:

```python
import rasterio
url = "https://github.com/fcoliveira-utfpr/holdridge_latam/releases/download/dados-v0.1/holdridge_latam_1991_2020.tif"
with rasterio.open(f"/vsicurl/{url}") as src:
    zone = src.read(2, window=src.window(-84.0, 8.0, -82.5, 11.2))   # band 2 = zona_moda3x3, Costa Rica
```

| File | Content |
|---|---|
| `holdridge_latam_1991_2020.tif` | Main map. `uint16` bands: **1** `zona` (code = `id38·100 + region·10 + belt`), **2** `zona_moda3x3` (3 × 3 mode, for display), **3** `id38` (hexagon), **4** `regiao` (latitudinal region), **5** `faixa` (altitudinal belt) |
| `holdridge_latam_1961_1990.tif` | Same bands, 1961–1990 normal (delta method) |
| `holdridge_vars_latam_{1991_2020,1961_1990}.vrt` | Continuous axes: biotemperatures, annual P, annual PET, PET ratio |
| `holdridge_latam_1991_2020_<variant>.tif` | 12 sensitivity variants (P ± 10 %, T ± 0.5 °C, Penman–Monteith PET, critical-temperature line, frost thresholds, hourly biotemperature, hexagon by centroid, …) |
| `frost_days_latam_*.tif` | Mean frost days per year, calibrated on 1,897 stations |
| `v09_map_prob_latam.tif` | Monte Carlo probability of keeping the zone under input errors |
| `p09_trends_latam_1981_2024*.tif` | Sen slopes 1981–2024 of the three axes (TerraClimate, ERA5-Land) |
| `p09c_velocity_latam.tif` | Climate velocity of thermal biotemperature |
| `uncertainty_points_latam.csv` | Uncertainty layer at the 10,000 design-weighted points (product agreement, attribution, MC) |
| `p05*`, `p09*`, `v0*`, `v1*` `.csv` | The tables behind every number and figure of the paper |

Zone names (ES · PT · EN) and colours: [`dados/legenda_zonas_latam.csv`](dados/legenda_zonas_latam.csv) and
[`dados/legendas.json`](dados/legendas.json). Country and unit summaries:
[`dados/atlas_paises.csv`](dados/atlas_paises.csv), [`dados/atlas_unidades.csv`](dados/atlas_unidades.csv).

## Methods at a glance

<div align="center">
<img src="figuras/manuscript/fig2_holdridge.png" width="760" alt="Holdridge diagram and classification flowchart">

<sub><b>Figure 2.</b> (a) Holdridge diagram with the share of Latin America in each hexagon; (b) classification of one pixel.</sub>
</div>

```mermaid
flowchart LR
    A[CHELSA V2.1<br/>1991–2020 normals<br/>tas · pr · tasmin] --> C[Biotemperature<br/>PET = 58.93·BT<br/>PET ratio]
    B[ERA5-Land Tmin<br/>+ 1,897 stations] --> F[Frost days<br/>calibrated field]
    C --> H[Hexagon<br/>log₂P × log₂R]
    C --> R[Region & belt<br/>sea-level BT, 6 °C/km]
    F --> R
    H --> Z[Life zone<br/>1 km]
    R --> Z
    D[TerraClimate anomalies<br/>delta method] --> Z61[1961–1990 map]
    Z --> X[Change ·<br/>attribution T / P]
    Z61 --> X
    X --> S[Signal × noise<br/>TerraClimate · ERA5-Land · CRU TS · GPCC]
    X --> M[Moving 30-yr normals<br/>1901–2024]
    Z --> V[Validation<br/>national maps · stations · MC · ecoregions]
    X --> I[FAO & IPCC<br/>inventory zones]
```

- **Classification.** Biotemperature with the Holdridge correction above 24 °C; hexagons delimited by the bands of
  the diagram; region from sea-level biotemperature (6 °C km⁻¹) and belt from the site–sea-level difference; warm
  temperate/subtropical and lower montane/premontane separated by frost (0.5 frost days per year; LOO accuracy 89.7 %,
  κ 0.79).
- **1961–1990 normal.** Delta method: TerraClimate anomalies added to CHELSA (additive for T, bounded ratio for P).
- **Attribution and robustness.** 10,000 design-weighted points rebuilt with four climate products; moving 30-year
  normals of a single product (CRU TS, TerraClimate); time of emergence.
- **Validation.** National life-zone maps (quantity agreement vs. null maps), station normals and frost days,
  Earth Engine vs. Python parity (100 % of points), between-product agreement, Monte Carlo error propagation,
  functional benchmark (productivity, canopy height, biomass), RESOLVE ecoregions, year-to-year stability.

Full description: manuscript §2 and Supporting Information S1–S4.

## Repository structure

```text
holdridge_latam/
├── processamento/          # analysis pipeline (Python); heavy outputs go to the GitHub Release
│   ├── config.py           #   domain (CRI | LATAM), grid, paths
│   ├── release.py          #   publish / read Release assets via /vsicurl/
│   ├── classif.py          #   full Holdridge classification on pixel blocks (agrometeorologiapy)
│   ├── holdridge_ee.py     #   line-by-line Earth Engine port of the classification
│   ├── p02–p04b_*.py       #   normals, boundaries/DEM, classification, frost
│   ├── p05*_*.py           #   change 1961–90 → 1991–2020, FAO levels, IPCC zones
│   ├── p06–p07_*.py        #   atlas tables and web map layers
│   ├── p09*_*.py           #   trends, attribution, belt ascent, signal × noise, moving normals
│   ├── p10_*.py            #   uncertainty layers
│   ├── v01–v10_*.py        #   validation (stations, frost, GEE parity, products, national maps, MC, stability)
│   └── chain_*.sh          #   resumable background runs
├── figuras/                # figure scripts
│   ├── f04_manuscript.py   #   → manuscript/  (paper figures)
│   ├── f02_results.py      #   → results/     (diagnostic figures)
│   ├── f03_atlas.py        #   → ../atlas/{es,pt,en}/
│   └── f01_exploratory.py  #   → exploratory/
├── artigo/                 # manuscript
│   ├── manuscript_v2.md    #   source text of the paper
│   ├── supporting_information.md
│   ├── latex/              #   Elsevier CAS LaTeX build (main, SI, response, cover letter)
│   └── review_round{1,2}/  #   simulated peer review and responses
├── gee/                    # Google Earth Engine app (JS) and asset upload
├── dados/                  # light tables, legends, GeoJSON and web layers (heavy data → Release)
├── atlas/                  # atlas figures (ES · PT · EN)
├── assets/ · index.html · mapa.html   # GitHub Pages site
├── plan.md                 # research plan (Portuguese)
└── requirements.txt
```

## Reproducing the analysis

> **Design choice:** no heavy file lives on disk. Inputs (CHELSA etc.) are read remotely by window through
> `/vsicurl/`, outputs are written to a temporary path and published to the Release by
> [`processamento/release.py`](processamento/release.py), which deletes the local copy. Every script checks
> `release.exists(name)` first, so runs are **resumable**.

**1. Environment**

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install "agrometeorologiapy>=1.6.0"
earthengine authenticate          # only for the GEE steps (delta method, ERA5-Land, parity)
gh auth login                     # only to publish to your own Release
```

**2. Domain.** Set `HOLDRIDGE_DOMAIN=CRI` for the fast Costa Rica proof of concept, or `LATAM` for the full run.

**3. Pipeline**

```bash
export HOLDRIDGE_DOMAIN=LATAM
cd processamento
python p02_normals.py              # CHELSA V2.1 normals (tas, pr, pet, tasmin), LATAM window
python p03_boundaries.py           # GADM 4.1 boundaries, Copernicus GLO-90 elevation
python p04b_frost.py               # frost days (calibrated field: v02c/v02f)
python p04_classify.py             # life zones 1991–2020 (+ variants)
python gee_delta_reference.py      # TerraClimate anomalies → 1961–1990 normal
python p05_change.py               # change and transitions; p05b–p05e: relabel, FAO, IPCC
python p09_trends.py               # then p09b … p09i (attribution, belts, robustness, moving normals)
python v01_input_stations.py       # then v02 … v10 (validation)
python p06_units.py && python p07_layers.py   # atlas and web layers
```

Long steps run in the background with a log in `logs/` (see `chain_*.sh`).

**4. Figures and manuscript**

```bash
.venv/bin/python figuras/f04_manuscript.py          # paper figures → figuras/manuscript/
cd artigo/latex && python3 tools/md2tex.py && latexmk -pdf main.tex supplementary.tex
```

## Figures and the scripts behind them

| Paper figure | File | Main scripts |
|---|---|---|
| 1 Life-zone climates 1991–2020 | `fig1_zones.png` | `p04_classify`, `v07b_savanna` |
| 2 Holdridge diagram and flowchart | `fig2_holdridge.png` | `classif`, `p04_classify` |
| 3 Region, belt, thermal class, humidity province | `fig2_axes.png` | `p04_classify` |
| 4 Validation | `fig3_validation.png` | `v05_literature`, `v05b_null`, `v01`, `v02*`, `v06b_benchmark` |
| 5 Kind of change 1961–90 → 1991–2020 | `fig4_change.png` | `p05_change`, `p05b_relabel`, `p09d_robust` |
| 6 Attribution and product consistency | `fig8_attribution_consistency.png` | `p09b_attribution`, `p09h_products_pairwise` |
| 7 Moving 30-year normals | `fig7_moving_normals.png` | `p09f_moving_normals`, `p09g_single_product` |
| 8 Trends 1981–2024 | `fig6_trends.png` | `p09_trends` |
| 9 Belt limits | `fig5_belts.png` | `p09c_ascent` |
| 10 Age of national maps and inventory zones | `fig9_map_age.png` | `v05c_window_agreement`, `v05d_offset_agreement`, `p05c`, `p05d`, `p05e` |
| S FAO and IPCC zone maps | `figS_fao_ipcc_maps.png` | `p05c_fao_levels`, `p05d_ipcc_zones` |
| S Monte Carlo and class limits | `figS_mc_limits.png` | `v09_monte_carlo` |

All in [`figuras/manuscript/`](figuras/manuscript/), produced by [`figuras/f04_manuscript.py`](figuras/f04_manuscript.py).

## Manuscript

| | |
|---|---|
| Source text | [`artigo/manuscript_v2.md`](artigo/manuscript_v2.md) · [`artigo/supporting_information.md`](artigo/supporting_information.md) |
| LaTeX build | [`artigo/latex/`](artigo/latex/) — see its [README](artigo/latex/README.md) |
| Review history | [`artigo/review_round1/`](artigo/review_round1/) · [`artigo/review_round2/`](artigo/review_round2/) |

**Status:** in preparation for submission.

## Input data and credits

| Data | Use | Reference |
|---|---|---|
| CHELSA V2.1 | 1991–2020 monthly normals (tas, pr, tasmin, pet) | Karger et al. (2017) |
| TerraClimate | 1961–1990 anomalies, moving normals, trends | Abatzoglou et al. (2018) |
| CRU TS 4.08 | Moving normals 1901–, product comparison | Harris et al. (2020) |
| ERA5-Land | Daily Tmin statistics for frost, trends | Muñoz-Sabater et al. (2021) |
| GPCC Full Data Monthly v2022 | Gauge-based product for the signal × noise test | Schneider et al. (2022) |
| CHIRPS, WorldClim 1.4 | Product comparison | Funk et al. (2015); Hijmans et al. (2005) |
| GHCN-Daily, GSOD, INMET, SMN, WMO normals | Station validation and frost calibration | Menne et al. (2012); national services |
| Copernicus GLO-90, GADM 4.1 | Elevation, boundaries | ESA; GADM |
| RESOLVE Ecoregions 2017 | Ecological comparison | Dinerstein et al. (2017) |

Classification: Holdridge, L. R. (1967) *Life Zone Ecology*; Lugo, A. E. et al. (1999) *J. Biogeogr.* 26, 1025–1038.
Please also follow the terms of each data provider.

## How to cite

If you use the maps, tables or code, please cite the article (and the data release once it has a DOI):

```bibtex
@article{oliveira_holdridge_latam,
  author  = {Oliveira, Fabrício Correia de},
  title   = {Thermal or hydric? Partitioning the observed change in Holdridge life-zone climates
             of continental Latin America},
  journal = {Global Ecology and Biogeography},
  year    = {in preparation}
}
```

Part of the **ClimaTec** series (CL · AR · PY · BR) — Universidade Tecnológica Federal do Paraná (UTFPR).

## License

<!-- TODO: add LICENSE file(s) before publication; suggested: MIT for code, CC BY 4.0 for maps and tables. -->
To be defined before publication.
