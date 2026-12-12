# Review round 1, reanalysis numbers (2026-12-12)

Working sheet for the manuscript revision. Each item lists the letter item and registry id, the script and output
(Release dados-v0.1), and the numbers. Point shares use the design weights (processamento/design_weights.py).

## R3 (item 6) design weights
- design_weights.py → v03_design_weights.csv. n per thinning cell median 32, mean 43.2; 60.8% of cells < 50 px.
- 1961-90 → 1991-2020 changed share at points: 10.9% weighted (17.7% with the old zone weight); map 11.8%.
  Residual gap: TerraClimate at the 4 km point vs the 0.1° delta of the map.

## R1 / H2 attribution (p09b, reweighted)
- Shares of the changed area: thermal only 49.0%, hydric only 43.1%, both 5.5%, neither 2.5%.

## R2 (item 5) moving normals, weighted (p09f analyse)
- Window 1961-1990 reproduces the map at 99.3% of points.
- Changed vs 1961-1990 (%, 95% CI): end 1930 12.4 (10.2-14.7); 1960 12.3; 1970 9.4; 1980 5.8; 2000 5.0;
  2010 8.3 (6.7-10.1); 2020 10.8 (9.1-12.9); 2024 12.3. Warmer category: 0.5% (1930) → 4.3% (2020) → 5.2% (2024).
- Early windows mix CRU TS (≤1957) and TerraClimate. Single product (p09g; each product against its own 1961-1990
  window, weighted, 95% CI):
  CRU alone: end 1930 8.1 (6.5-9.6); 1945 8.5; 1957 8.8; 1960 8.2; 2020 12.5 (10.5-14.6); 2023 12.5.
  TerraClimate alone (1987-2024) = splice from 1958: 2020 10.8; 2024 12.3.
  → the splice inflated early change by ~4 points (1930: 12.4 vs 8.1; mostly wetter 4.2 vs 1.6 and colder 2.5 vs 1.4).
- Noise floor, same window CRU vs TerraClimate: 6.5% (end 1987-1990; thermal 1.9-2.0, humidity 4.9-5.0), 4.3% (2000),
  2.2% (2010); near-zero at 2020 by construction (both anchored to their own 1991-2020), so quote the pre-2000 value.
- CRU, windows 30 years apart (end years e → e+30, all pairs ending ≤ 1990): changed 6.4-8.7% (median 7.7);
  warmer 0.2-2.4%; drier 0.9-3.6%; wetter 1.7-5.4%. 1990 → 2020: changed 12.5%, warmer 5.5%, drier 5.9%, wetter 1.9%.
  → recent change exceeds the early 30-year spread overall (12.5 vs max 8.7), for warmer (5.5 vs 2.4) and also for
  drier (5.9 vs 3.6); wetter is within the early range. Bears on DA C1: in CRU the hydric (drying) part also exceeds
  early variability, but the early range is single-product and the product noise floor (~5% humidity) is of the
  same order as the drying signal.
- Country (by 2024): ALL 17.3% changed at least once, emerged 6.5%; median first change 2009, emergence 2018.

## R4 (item 7) four products, pairwise (p09h)
- Changed share per product (weighted): TerraClimate 10.9, CRU 12.3, GPCC P + CRU T 13.2, ERA5-Land 14.4%.
- Mean ΔT (1961-90 − 1991-2020): CRU −0.37, ERA5-Land −0.41, TerraClimate −0.39 °C.
- Same change in both, % of TerraClimate change: CRU 78.3 (dependent pair), GPCC 65.5, ERA5-Land 68.0.
  Both same / either: CRU×TC 58.6, CRU×GPCC 57.9, TC×GPCC 43.4, ERA5×TC 42.2, CRU×ERA5 37.4, ERA5×GPCC 34.3.
- TC × ERA5-Land × GPCC (no shared station P): 50.8% of the TC change → ~6.0% of the map (0.508 × 11.8).
  All four: 46.7%. Previous three-product unanimous same direction (p09d, reweighted): 59.6% → 7.0%.
- DA M2: consistent change (6.0 to 7.0%) < H1 threshold of 10%: H1 is supported only by the raw change.

## R5 (item 8) belt limits (p09c limits)
- Direct limit elevation per 0.5° block (best split between adjacent belts), shift 1991-2020 − 1961-1990:
  Andes basal|premontane +60 m (IQR 10-90, CI 50-61, 408 blocks, 37 bands, median 10 blocks/band, min 1);
  premontane|lower montane +70; lower montane|montane +62.5; montane|subalpine +55; subalpine|alpine +50;
  alpine|nival +50 m (77 to 93% of blocks up, 1 to 13% down).
  Mexico & Central America: basal|premontane +95; premontane|lower montane +87.5; lower montane|montane +117.5
  (62 blocks; median 3 per band); montane|subalpine +97.5 (6 blocks, not interpretable).
- Expected from annual ΔT / 6 °C km⁻¹ over montane V3 points: Andes CRU 46, TC 55, ERA5-Land 72 m;
  Mexico & CA CRU 130, TC 114, ERA5-Land 92 m. Mexico value = larger warming in the anomaly field
  (TC ΔT −0.69 vs −0.33 °C in the Andes). Realised shifts fall inside the product range.

## R7 (item 10) null baselines (v05b_null)
- See v05b_null_agreement.csv; ours exceeds continental, dominant and uniform except: COL humidity
  (continental 83.7 > 82.2), ARG region (uniform 61.3 > 59.7).

## R13 (item 11) frost rule × national maps (v05 variants)
- Critical-line variant changes only Argentina (the only map with region and belt): region 59.7 → 73.9,
  belt 78.9 → 91.2, humidity 82.4 = 82.4. BRA, COL, CRI, GTM: thermal/humidity axes identical (±0.9).
- DA M5: 1961-90 gain ≈ T −0.5 °C gain (BRA zone 79.9 vs 80.5; CRI thermal 89.0 vs 90.1; GTM zone 66.5 vs 65.0).

## S12 (item 28) P floor and clip (p09i)
- Changed share at points (weighted, 95% CI): floor 1 11.8 (10.0-13.7); floor 10 10.9 (9.2-12.8);
  floor 30 9.8 (8.2-11.6); no clip identical (clip reached in ≤ 0.25% of point-months).
  Humidity axis: 8.3 / 7.3 / 6.3%. Map delta at the points: 10.9%.

## S13 (item 29) frost CV baseline (v02f_frost_calib_sets.csv)
- All 1897 stations: prevalence 42.9%; accuracy 89.7%; majority baseline 57.1%; sensitivity 89.2%,
  specificity 90.1%; balanced accuracy 89.6%; κ 0.79.
- Brazil 255: prevalence 9.4%, accuracy 97.6% vs baseline 90.6%, balanced 89.4%, κ 0.85.
- Mexico 1391: accuracy 87.3%, κ 0.74.

## R10 (item 9) Monte Carlo, mean-preserving lnP (v09)
- Points: keep probability zone 0.648, region 0.951, belt 0.902, thermal 0.893, humidity 0.716.
- Class area bias (mean of realisations vs map) persists: T6 +22%, T7 −6.3%, T1/nival +19%, arid +41%,
  humid −13%, perhumid +34%: dispersion to neighbouring classes, not the lnP mean. Report as bias, separate.
- Map (1/4 resolution, 1.6 M cells, 100 realisations; v09_map_prob_latam.tif): area-weighted mean p(same zone)
  0.640; 19.7% of the area has p < 0.5.

## S14 (item 30) ERA5-Land trends and detrended Pettitt (p09_trends, P09_SOURCE=era5land)
- ERA5-Land 1981-2024: thermal BT +0.24 °C/decade, FDR-significant increase in 95.0% of the area (decrease 0.1%)
  [TerraClimate: +0.20, 88%]. log2 P −0.051/decade, significant decrease in 43.7% (increase 6.5%)
  [TerraClimate: decrease 12%, increase 3%]. log2 R up in 49.3%.
- Pettitt raw ERA5-Land: btt 2001 (p<0.001), log2P 2000 (p<0.001); after removing the Sen trend: btt p = 0.79,
  log2P p = 0.41, BT p = 1.0 → no change point beyond the trend.
- TerraClimate 1981-2024 (rerun): raw Pettitt btt 2008 (p<0.001), log2P 2011 (p = 0.042), log2R 2011 (p = 0.024);
  detrended: btt p = 0.67, log2P p = 0.31, log2R p = 0.31, BT p = 0.78 → same conclusion as ERA5-Land.

## R15 (item 16) savanna/grassland biomes (v07b_savanna)
- 33.3% of the map (6.77 M km²) is in RESOLVE biomes 7-10 (7: 19.8%, 8: 7.9%, 9: 1.2%, 10: 4.4%).
- 'forest' zones lying in those biomes: 27.0% of the map (5.49 M km²).
- 31.5% of the changed area lies in those biomes; 31.7% (79,000 km²) of the tropical dry → moist forest
  transition (250,000 km²).
- WorldCover 2021 in that transition (4,000 random pixels): all: tree cover 62.2%, grassland 22.6%, cropland 9.8%;
  in savanna biomes: tree 42.9%, grassland 30.3%, cropland 20.1%, shrubland 6.0%; elsewhere: tree 71.4%,
  grassland 18.9%, cropland 4.9%.

## Literature found (Consensus, verified titles)
- Romero & Martin 2026 Climatic Change: Köppen 1961-90 → 1991-2020, ERA5-Land, 12.4% of global land.
- Beck et al. 2023 Sci Data: ~5% of land changed major KG class 1901-30 → 1991-2020.
- Elsen et al. 2022 (online 2021) GCB 28(3): 18.3% of land changed life zone 1901-1920 → 1979-2013.
- Chen & Chen 2013 Env Dev; Rubel & Kottek 2010 Met Z; Cui et al. 2021 WIREs CC (review).
- Hawkins & Sutton 2012 GRL (ToE); Hawkins et al. 2020 GRL; King et al. 2024 ERL (multivariate emergence).
- Andes: Feeley et al. 2011 J Biogeogr (upslope migration Andean trees); Fadrique et al. 2018 Nature
  (thermophilization); Lutz et al. 2013 PLoS ONE timberline 0.05-0.24 m/yr; Rehm & Feeley 2015 Ecography
  (grass ceiling); Farfán-Ríos et al. 2025 PNAS (not tracking warming); Ramírez-Barahona et al. 2025 Science
  (Mesoamerican cloud forest 1.8-2.7 m/yr); Chen et al. 2011 Science (11.0 m/decade median elevational shift);
  He et al. 2023 GCB treelines (tropics 3.1 m/yr, 2000s).
- Tres et al. 2020 Floresta "Ecological life zones of Brazil" (Alvares et al. 2013 climate, municipalities, 35 LZ).
- de Lima, R. F., et al. 2022 Theor Appl Climatol 150 (resolves the Lima placeholder).
