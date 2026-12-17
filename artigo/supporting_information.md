# Supporting Information

**Thermal or hydric? Partitioning the observed change in Holdridge life-zone climates of continental Latin America**

Contents: Appendix S1, methods details (frost calibration, uncertainty model, trends and change points, intensity analysis, climate velocity). Appendix S2, Earth Engine parity. Appendix S3, reclassification with other climate products. Appendix S4, additional results (Monte Carlo area bias, interannual stability, belt-limit sample sizes, trends, intensity analysis, FAO level I aggregation, method differences of the national maps, window agreement against temperature offsets, IPCC zones with other products). Table S1, legend crosswalk of the national maps. Table S2, sensitivity variants. Figure S1, lines of low Monte Carlo probability. Figure S2, FAO level I zones and the change of FAO and IPCC zones.

---

## Appendix S1 Methods details

**Frost calibration.** Frost days were modelled for each month as the probability that the daily minimum temperature falls below 0 °C, Φ(−(Tmin + b)/(k σ)), where Tmin is the CHELSA monthly minimum temperature, σ the daily standard deviation of minimum temperature in ERA5-Land and b and k calibration terms. The field of b was calibrated with frost-day observations at 1,897 stations (INMET, SMN Argentina, GHCN-Daily and GSOD) with a Gaussian kernel of 100 km, and it falls back on the field of Tmin bias where stations are lacking. In cross-validation leaving one station out, the frost/no-frost class (0.5 frost days per year) was correct at 89.7% of the stations, against 57.1% for the majority class (prevalence of frost 42.9%), with a balanced accuracy of 89.6% and Cohen's κ of 0.79. In Brazil, where frost is rare (prevalence 9.4%), the accuracy was 97.6% against a majority baseline of 90.6% (κ 0.85).

**Delta method, floor and clip.** The 10 mm floor of eq. 4 limits the precipitation ratio in dry months. It was tested with floors of 1 and 30 mm and without the clip of [0.25, 4]: the changed share at the points moved from 11.8% (1 mm) to 9.8% (30 mm), almost entirely through the humidity axis, and the clip was almost never reached. The 1961-1990 minimum temperature came from the TerraClimate anomaly of minimum temperature added to the CHELSA 1991-2020 normal, and frost in 1961-1990 kept the bias field of 1991-2020. Frost days of each moving window were interpolated in the mean temperature anomaly between the two frost maps.

**Design weights.** The 10,000 points were drawn by zone with one point per zone in each cell of 10 × 10 pixels, which over-represents small or fragmented zones and zone edges. Each point was weighted by the area of its zone in its cell divided by the number of pixels of that zone in the cell (a ratio estimator within each stratum). Shares were reported with 95% bootstrap intervals over points (300 to 500 replicates). With these weights, the changed share at the points was 10.9%, against 11.8% on the map. The remaining difference comes from reading the TerraClimate anomaly at 4 km at the point and at 0.1° on the map.

**Uncertainty model (V4).** The residuals of the station comparison (V1; temperature: observed minus grid adjusted to station elevation; precipitation: ln of the observed-to-grid annual ratio) were modelled with robust variograms (Cressie & Hawkins, 1980) and an exponential model. Temperature had a nugget of 1.07 °C², a partial sill of 0.55 °C² and a range of 129 km. ln P had a variance of 0.053 with a fitted range of 19 km, below the spacing of the stations, so its field was treated as nearly uncorrelated. Temperature and precipitation residuals were uncorrelated (ρ = −0.02) and were simulated independently with zero mean. The mean V1 biases were reported separately. Gaussian random fields (FFT) perturbed the inputs in 1,000 realizations at the points and 100 over the map at about 4 km, with P multiplied by exp(ε − σ²/2) so that the perturbation preserves mean precipitation. Because station residuals include the representativeness error of a point against a 1 km cell, the propagated dispersion is an upper bound.

**Interannual stability.** For each year from 1991 to 2020, the class at each point was rebuilt from the CHELSA normal plus the TerraClimate anomaly of that year (temperature additively, precipitation as a ratio, as for 1961-1990), with frost from the normal. Stability was the design-weighted share of years in the class of the normal.

**Trends and change points.** Annual series of thermal biotemperature (eq. 1 without the correction above 24 °C), log₂ P and log₂ R from 1981 to 2024 were computed from TerraClimate and from ERA5-Land and averaged to 0.1° (179,729 land cells). Trends were tested with the Mann-Kendall test with the Hamed-Rao correction for serial correlation (Hamed & Rao, 1998), their magnitude estimated by the Sen slope (Sen, 1968), and significance controlled by the Benjamini-Hochberg false discovery rate at q = 0.10 (Benjamini & Hochberg, 1995; Wilks, 2016). The Pettitt test (Pettitt, 1979) was applied to the domain mean before and after removal of the Sen trend.

**Intensity analysis.** Transitions between the two normals were analysed at interval and category level following Aldwaik & Pontius (2012).

**Climate velocity.** Velocity was the ratio of the 1981-2024 trend of thermal biotemperature to its spatial gradient at 0.1° (Loarie et al., 2009).

## Appendix S2 Earth Engine parity

The classification was ported to Google Earth Engine (Python API and JavaScript) for the interactive application. At the 10,000 points, with the same inputs (CHELSA temperature and precipitation, elevation and frost) read at the pixel, the Earth Engine port and the Python library agreed on zone, hexagon, region and belt at 100% of the points, and the Python classification agreed with the published map at 100%. The largest difference in biotemperature was below 2 × 10⁻⁶ °C (single against double precision). A synthetic test of 300 points covering 89 zones also agreed at 100%.

## Appendix S3 Reclassification with other climate products

The 1991-2020 classification was repeated at 0.05° with the same relief, frost model and library, replacing the CHELSA inputs, and compared with CHELSA aggregated to the same grid by mode (scale effect alone: 95.4% agreement). Agreement in full zone with CHELSA was 78.7% (κ 0.75) for CHIRPS precipitation with CHELSA temperature, 73.0% (κ 0.69) for ERA5-Land, 69.5% (κ 0.65) for WorldClim 1.4 and 69.3% (κ 0.64) for TerraClimate. The thermal axis agreed at 91% to 93% (region 96% to 97%, belt 90% to 93%) and the humidity province at 74% to 79%. The humidity disagreement was almost all allocation (18 to 21 points) with little quantity disagreement (3 to 6 points; Pontius & Millones, 2011): precipitation products agree on how much area each province has more than on where its limits lie. By country, zone agreement was 80% to 90% in Brazil, about 100% in Uruguay and 67% to 81% in Mexico, and lowest in the Andes (Peru 53% to 56%, Ecuador 43% to 57%, Bolivia 52% to 65%, Chile 42% to 70%) and El Salvador (28% to 60%). ERA5-Land has no relief correction at 0.1°, which lowers its agreement in mountains.

## Appendix S4 Additional results

**Monte Carlo area bias.** Relative to the map, the realizations moved area from the largest classes to their neighbours: the premontane thermal class gained 22%, the perhumid province 34% and the arid provinces 41%, and the humid province lost 13%. This is a property of perturbing a classification near its limits with a large nugget, not an estimate of map bias, and is reported apart from the dispersion. Lines of low probability of keeping the zone over the Chaco and southern Brazil follow humidity and region limits that cross smooth climatic gradients (Figure S1).

**Interannual stability.** Between 19% and 36% of the area left the class of its normal in each year from 1991 to 2020, with peaks in 1998, 2015 and during the drought of 2019 and 2020. Design-weighted stability was 80% of years for the full class, and 42% of the area stayed in its class in at least 90% of the years.

**Belt-limit sample sizes.** In the Andes each limit rests on 175 to 408 blocks of 0.5° × 1° in 37 to 52 bands of latitude, with a median of 3 to 10 blocks per band (minimum 1), fewer for the higher limits. 77% to 93% of the blocks rose and 1% to 13% fell. In Mexico and Central America, the basal to premontane and premontane to lower montane limits rest on 184 and 112 blocks (medians of 11 and 9 per band) and the lower montane to montane limit on 62 blocks (median 3 per band). The montane to subalpine limit rests on 6 blocks and is not interpreted.

**Trends 1981-2024.** Precipitation decreased significantly in 12% of the area in TerraClimate and 44% in ERA5-Land, and increased in 3% and 7%. The corrected biotemperature of eq. 1 decreased in 23% of the area, in the hottest lowlands, because the correction above 24 °C makes biotemperature fall as temperature rises. Thermal biotemperature is therefore the better variable to locate thermal limits under warming. The Pettitt test placed change points in the domain mean of biotemperature (2008) and precipitation (2011) in TerraClimate, but after removal of the Sen trend no change point remained in either product (p ≥ 0.31).

**Intensity analysis.** The interval intensity was 11.8%, with 65 of 94 zones active in gains and 68 in losses. The tropical premontane moist forest lost 30% of its 1961-1990 area.

**FAO level I aggregation.** Level I follows the code of Audebert et al. (2024; repository phil-aud/ecological-zoning, script Visualization/LifeZones_Level1_GEZ2023). Within each latitudinal row (tropical, subtropical, warm temperate, cool temperate, boreal, subpolar, polar), the hexagons are joined as follows: rain and wet forest; moist forest; dry and very dry forest; thorn woodland or thorn steppe with desert scrub as shrubland; and desert. In the cool temperate row, desert scrub joins the steppe. In the boreal and subpolar rows the groups are rain or wet, moist, dry scrub or dry tundra, and desert. The polar row is one class. This gives 27 classes. A change was thermal when the row changed.

**Method differences of the national maps.** Besides the frost rule, the Argentine map (Derguy et al., 2019) replaces monthly temperatures above 30 °C by 30 °C rather than by 0 °C, recalculates the frost line from the biotemperature of stations that record frost, and builds temperature from a model fitted to 1986-2000 and precipitation from isohyets of 1921-1961. The Brazilian map (Tres et al., 2020) classifies whole municipalities with the climate of Alvares et al. (2013). These choices change the area of classes independently of climate.

**Window agreement against temperature offsets.** Quantity agreement of the 1991-2020 points shifted uniformly by −1.5 to +0.5 °C, against the national maps, reproduced the CRU TS window curves with a root mean square difference of 0.6 points for the Brazilian zone and thermal class, 0.3 to 1.3 points for the Argentine axes and 0.4 to 0.8 points for Colombia. Agreement at the best offset: Brazil zone 90% at −1.5 °C (present map 76%), thermal class 96% (77%); Argentina region 77% at −0.9 °C (75%) and belt 97% at −1.1 °C (93%), with the critical line; Colombia zone 80% at 0 °C. Mean CRU TS anomaly of the windows over the country's points, relative to 1991-2020: Brazil −0.82 °C (window ending 1930) and −0.69 °C (1990); Argentina −0.47 and −0.32 °C; Colombia −0.70 and −0.52 °C.

**IPCC zones with other products.** The IPCC zone change between 1961-1990 and 1991-2020 was 7.1% with TerraClimate, 7.4% with CRU TS, 8.9% with ERA5-Land and 10.5% with GPCC precipitation (thermal 1.5% to 1.7% in all). TerraClimate, ERA5-Land and GPCC gave the same 1961-1990 zone in 41% of the TerraClimate change (77% of its thermal and 31% of its hydric part). By country, 82% in Mexico, 73% in Argentina, 39% in Brazil and Bolivia, 28% in Peru, 10% in Colombia and 0% in Venezuela and Ecuador.

**Climate velocity.** The median velocity of thermal biotemperature was 5.6 km per decade, 8.7 km per decade in the lowlands and 0.5 to 1.3 km per decade in the montane belts, highest in Paraguay (30 km per decade), where the gradient is very weak. Velocity depends on the resolution of the gradient and on the period: the global estimate of Loarie et al. (2009) is for projected climate in 2000-2100 at about 50 km, and observed velocities (Burrows et al., 2011) were computed at 1°, so magnitudes are not compared. The contrast of an order of magnitude between lowlands and mountains does not depend on resolution.

---

## Table S1 Legend crosswalk of the national life-zone maps

Each published unit was assigned to the thermal class at the site and to the humidity province of the Holdridge diagram. The thermal classes are: 7, biotemperature (BT) ≥ 24 °C (tropical basal); 6, 12-24 °C without frost (subtropical region or premontane belt); 5, 12-24 °C with frost (warm temperate region or lower montane belt); 4, 6-12 °C; 3, 3-6 °C; 2, 1.5-3 °C; 1, < 1.5 °C. The "subtropical" belt of the Colombian and Central American maps is the premontane belt (class 6). De la Cruz (1982) splits "subtropical" zones into warm and temperate variants that span classes 6 and 7, so in Guatemala these classes were compared jointly. Transitional units were counted in the first-named zone. For Argentina, region, belt and humidity province were compared directly (region codes: 7 tropical, 6 subtropical, 5 warm temperate, 4 cool temperate, 3 boreal; belt codes: 0 basal, 6 premontane, 5 lower montane, 4 montane, 3 subalpine, 2 alpine, 1 nival). Areas are percentages of the national total as published. Notes record corrections of the digitized tables.

**Colombia: Espinal & Montenegro (1963); areas from González M. (1965)**

| Published unit | Level | Area (%) | Thermal class at the site | Humidity province | Note |
|---|---|---:|---|---|---|
| Maleza desertica tropical | zone | 0.3 | Tropical / basal (BT ≥ 24 °C) | Perarid |  |
| Monte espinoso tropical | zone | 0.6 | Tropical / basal (BT ≥ 24 °C) | Arid |  |
| Bosque muy seco tropical | zone | 1.7 | Tropical / basal (BT ≥ 24 °C) | Semiarid | area/pct inconsistent in the OCR (10,240 km2 = 0.9%); pct used |
| Bosque seco tropical | zone | 17.6 | Tropical / basal (BT ≥ 24 °C) | Subhumid |  |
| Transicion bosque seco a bosque humedo tropical | zone | 3.1 | Tropical / basal (BT ≥ 24 °C) | Subhumid | transition counted in the first-named zone |
| Bosque humedo tropical | zone | 27.3 | Tropical / basal (BT ≥ 24 °C) | Humid |  |
| Transicion bosque humedo a muy humedo tropical | zone | 19.7 | Tropical / basal (BT ≥ 24 °C) | Humid | transition counted in the first-named zone |
| Bosque muy humedo tropical | zone | 7.3 | Tropical / basal (BT ≥ 24 °C) | Perhumid |  |
| Bosque pluvial tropical | zone | 1.4 | Tropical / basal (BT ≥ 24 °C) | Superhumid |  |
| Monte espinoso subtropical | zone | 0.03 | Subtropical or premontane (12 to 24 °C, no frost) | Semiarid | Colombian 'subtropical' = premontane belt |
| Bosque seco subtropical | zone | 0.5 | Subtropical or premontane (12 to 24 °C, no frost) | Subhumid |  |
| Bosque humedo subtropical | zone | 3 | Subtropical or premontane (12 to 24 °C, no frost) | Humid |  |
| Bosque muy humedo subtropical | zone | 3.7 | Subtropical or premontane (12 to 24 °C, no frost) | Perhumid |  |
| Bosque pluvial subtropical | zone | 2.9 | Subtropical or premontane (12 to 24 °C, no frost) | Superhumid | OCR reads 82,343; 2.9% implies ~32,343 km2 |
| Bosque seco montano bajo | zone | 1 | Warm temperate or lower montane (12 to 24 °C, frost) | Subhumid |  |
| Bosque humedo montano bajo | zone | 0.9 | Warm temperate or lower montane (12 to 24 °C, frost) | Humid |  |
| Bosque muy humedo montano bajo | zone | 3.9 | Warm temperate or lower montane (12 to 24 °C, frost) | Perhumid |  |
| Bosque pluvial montano bajo | zone | 1.5 | Warm temperate or lower montane (12 to 24 °C, frost) | Superhumid |  |
| Bosque humedo montano | zone | 0.7 | Cool temperate or montane (6 to 12 °C) | Humid |  |
| Bosque muy humedo montano | zone | 1.1 | Cool temperate or montane (6 to 12 °C) | Perhumid |  |
| Bosque pluvial montano | zone | 1.2 | Cool temperate or montane (6 to 12 °C) | Superhumid |  |
| Region subalpina, alpina y nival | zone | 0.6 | Classes 1 to 3 joined |  |  |

**Costa Rica: Bolaños & Watson (1993); areas from Alpízar Vaglio (2014, Cuadro 11)**

| Published unit | Level | Area (%) | Thermal class at the site | Humidity province | Note |
|---|---|---:|---|---|---|
| bh-MB | zone | 0.465 | Warm temperate or lower montane (12 to 24 °C, frost) | Humid |  |
| bh-P | zone | 1.74 | Subtropical or premontane (12 to 24 °C, no frost) | Humid |  |
| bh-P/T | zone | 9.281 | Subtropical or premontane (12 to 24 °C, no frost) | Humid | transition counted in the first-named zone |
| bh-T | zone | 13.988 | Tropical / basal (BT ≥ 24 °C) | Humid |  |
| bh-T/mh | zone | 2.938 | Tropical / basal (BT ≥ 24 °C) | Humid | transition counted in the first-named zone |
| bh-T/P | zone | 1.553 | Tropical / basal (BT ≥ 24 °C) | Humid | transition counted in the first-named zone |
| bh-T/s | zone | 2.115 | Tropical / basal (BT ≥ 24 °C) | Humid | transition counted in the first-named zone |
| bmh-MB/h | zone | 0.029 | Warm temperate or lower montane (12 to 24 °C, frost) | Perhumid | transition counted in the first-named zone |
| bmh-M | zone | 0.033 | Cool temperate or montane (6 to 12 °C) | Perhumid |  |
| bmh-MB | zone | 2.162 | Warm temperate or lower montane (12 to 24 °C, frost) | Perhumid |  |
| bmh-P | zone | 10.154 | Subtropical or premontane (12 to 24 °C, no frost) | Perhumid |  |
| bmh-P/p | zone | 1.317 | Subtropical or premontane (12 to 24 °C, no frost) | Perhumid | transition counted in the first-named zone |
| bmh-P/T | zone | 13.574 | Subtropical or premontane (12 to 24 °C, no frost) | Perhumid | transition counted in the first-named zone |
| bmh-T | zone | 16.52 | Tropical / basal (BT ≥ 24 °C) | Perhumid |  |
| bmh-T/P | zone | 3.576 | Tropical / basal (BT ≥ 24 °C) | Perhumid | transition counted in the first-named zone |
| bp-M | zone | 2.288 | Cool temperate or montane (6 to 12 °C) | Superhumid |  |
| bp-M/MB | zone | 0.015 | Cool temperate or montane (6 to 12 °C) | Superhumid | transition counted in the first-named zone |
| bp-MB | zone | 6.773 | Warm temperate or lower montane (12 to 24 °C, frost) | Superhumid |  |
| bp-P | zone | 8.573 | Subtropical or premontane (12 to 24 °C, no frost) | Superhumid |  |
| bp-P/T | zone | 0.133 | Subtropical or premontane (12 to 24 °C, no frost) | Superhumid | transition counted in the first-named zone |
| bs-T | zone | 2.07 | Tropical / basal (BT ≥ 24 °C) | Subhumid |  |
| bs-T/h | zone | 0.617 | Tropical / basal (BT ≥ 24 °C) | Subhumid | transition counted in the first-named zone |
| pp/SA | zone | 0.085 | Boreal or subalpine (3 to 6 °C) | Superhumid | transition counted in the first-named zone |

**Guatemala: De la Cruz (1982); areas from Melgar (2003)**

| Published unit | Level | Area (%) | Thermal class at the site | Humidity province | Note |
|---|---|---:|---|---|---|
| Subtropical thorn scrub | zone | 0.85 | Classes 6 and 7 joined | Semiarid | joined 6/7 |
| Tropical dry forest | zone | 0.2 | Classes 6 and 7 joined | Subhumid | joined 6/7 |
| Subtropical dry forest | zone | 3.64 | Classes 6 and 7 joined | Subhumid | joined 6/7 |
| Subtropical moist forest (temperate) | zone | 11.32 | Classes 6 and 7 joined | Humid | joined 6/7 |
| Subtropical moist forest (warm) | zone | 24.81 | Classes 6 and 7 joined | Humid | joined 6/7 |
| Subtropical wet forest (warm) | zone | 37.41 | Classes 6 and 7 joined | Perhumid | joined 6/7 |
| Subtropical wet forest (temperate) | zone | 2.38 | Classes 6 and 7 joined | Perhumid | joined 6/7 |
| Subtropical rain forest | zone | 1.05 | Classes 6 and 7 joined | Superhumid | joined 6/7 |
| Tropical rain forest | zone | 2.42 | Classes 6 and 7 joined | Superhumid | joined 6/7 |
| Subtropical lower montane moist forest | zone | 8.98 | Warm temperate or lower montane (12 to 24 °C, frost) | Humid | joined 6/7 |
| Subtropical lower montane wet forest | zone | 5.07 | Warm temperate or lower montane (12 to 24 °C, frost) | Perhumid | joined 6/7 |
| Subtropical lower montane rain forest | zone | 0.83 | Warm temperate or lower montane (12 to 24 °C, frost) | Superhumid | joined 6/7 |
| Subtropical montane moist forest | zone | 0.08 | Cool temperate or montane (6 to 12 °C) | Humid | joined 6/7 |
| Subtropical montane wet forest | zone | 0.96 | Cool temperate or montane (6 to 12 °C) | Perhumid | joined 6/7 |

**Brazil: Tres et al. (2020, Table 1); municipalities classified with the climate of Alvares et al. (2013)**

| Published unit | Level | Area (%) | Thermal class at the site | Humidity province | Note |
|---|---|---:|---|---|---|
| Tropical moist forest | zone | 33.55 | Tropical / basal (BT ≥ 24 °C) | Humid |  |
| Tropical premontane moist forest | zone | 15.55 | Subtropical or premontane (12 to 24 °C, no frost) | Humid |  |
| Subtropical moist forest | zone | 7.62 | Subtropical or premontane (12 to 24 °C, no frost) | Humid |  |
| Tropical moist/wet forest | zone | 5.83 | Tropical / basal (BT ≥ 24 °C) | Humid | transition counted in the first-named zone |
| Tropical dry forest | zone | 4.44 | Tropical / basal (BT ≥ 24 °C) | Subhumid |  |
| Tropical premontane moist/wet forest | zone | 4.36 | Subtropical or premontane (12 to 24 °C, no frost) | Humid | transition counted in the first-named zone |
| Tropical premontane dry forest | zone | 3.65 | Subtropical or premontane (12 to 24 °C, no frost) | Subhumid |  |
| Tropical dry/moist forest | zone | 3.15 | Tropical / basal (BT ≥ 24 °C) | Subhumid | transition counted in the first-named zone |
| Subtropical lower montane moist forest | zone | 3.06 | Warm temperate or lower montane (12 to 24 °C, frost) | Humid |  |
| Tropical very dry/dry forest | zone | 2.16 | Tropical / basal (BT ≥ 24 °C) | Semiarid | transition counted in the first-named zone |
| Tropical premontane moist/dry forest | zone | 2.09 | Subtropical or premontane (12 to 24 °C, no frost) | Humid | transition counted in the first-named zone |
| Tropical very dry forest | zone | 2.09 | Tropical / basal (BT ≥ 24 °C) | Semiarid |  |
| Tropical premontane wet/moist forest | zone | 1.87 | Subtropical or premontane (12 to 24 °C, no frost) | Perhumid | transition counted in the first-named zone |
| Tropical moist/dry forest | zone | 1.78 | Tropical / basal (BT ≥ 24 °C) | Humid | transition counted in the first-named zone |
| Tropical premontane dry/moist forest | zone | 1.53 | Subtropical or premontane (12 to 24 °C, no frost) | Subhumid | transition counted in the first-named zone |
| Tropical wet/moist forest | zone | 1.28 | Tropical / basal (BT ≥ 24 °C) | Perhumid | transition counted in the first-named zone |
| Tropical premontane wet forest | zone | 0.89 | Subtropical or premontane (12 to 24 °C, no frost) | Perhumid |  |
| Tropical dry/very dry forest | zone | 0.75 | Tropical / basal (BT ≥ 24 °C) | Subhumid | transition counted in the first-named zone |
| Subtropical wet/moist forest | zone | 0.68 | Subtropical or premontane (12 to 24 °C, no frost) | Perhumid | transition counted in the first-named zone |
| Tropical premontane dry/very dry forest/thorn woodland | zone | 0.65 | Subtropical or premontane (12 to 24 °C, no frost) | Subhumid | transition counted in the first-named zone |
| Tropical premontane thorn woodland/dry/very dry forest | zone | 0.49 | Subtropical or premontane (12 to 24 °C, no frost) | Semiarid | transition counted in the first-named zone |
| Subtropical moist/dry forest | zone | 0.45 | Subtropical or premontane (12 to 24 °C, no frost) | Humid | transition counted in the first-named zone |
| Subtropical lower montane moist/wet forest | zone | 0.35 | Warm temperate or lower montane (12 to 24 °C, frost) | Humid | transition counted in the first-named zone |
| Warm temperate moist forest | zone | 0.33 | Warm temperate or lower montane (12 to 24 °C, frost) | Humid |  |
| Tropical premontane thorn woodland | zone | 0.3 | Subtropical or premontane (12 to 24 °C, no frost) | Semiarid |  |
| Tropical premontane very dry forest/thorn woodland/dry forest | zone | 0.29 | Subtropical or premontane (12 to 24 °C, no frost) | Semiarid | transition counted in the first-named zone |
| Tropical very dry forest/thorn woodland | zone | 0.21 | Tropical / basal (BT ≥ 24 °C) | Semiarid | transition counted in the first-named zone |
| Subtropical dry/moist forest | zone | 0.17 | Subtropical or premontane (12 to 24 °C, no frost) | Subhumid | transition counted in the first-named zone |
| Subtropical lower montane wet/moist forest | zone | 0.12 | Warm temperate or lower montane (12 to 24 °C, frost) | Perhumid | transition counted in the first-named zone |
| Tropical lower montane moist forest | zone | 0.12 | Warm temperate or lower montane (12 to 24 °C, frost) | Humid |  |
| Subtropical lower montane wet forest | zone | 0.09 | Warm temperate or lower montane (12 to 24 °C, frost) | Perhumid |  |
| Subtropical moist/wet forest | zone | 0.05 | Subtropical or premontane (12 to 24 °C, no frost) | Humid | transition counted in the first-named zone |
| Subtropical wet forest | zone | 0.03 | Subtropical or premontane (12 to 24 °C, no frost) | Perhumid |  |
| Tropical thorn woodland/very dry forest | zone | 0.02 | Tropical / basal (BT ≥ 24 °C) | Arid | transition counted in the first-named zone |
| Subtropical dry forest | zone | 0.01 | Subtropical or premontane (12 to 24 °C, no frost) | Subhumid |  |

**Argentina: Derguy et al. (2019, Tables 1, 2 and 4; region, belt, humidity province and the four largest zones)**

| Published unit | Level | Area (%) | Thermal class at the site | Humidity province | Note |
|---|---|---:|---|---|---|
| Tropical | region | 11 | region 7 |  | Table 1 |
| Subtropical | region | 33 | region 6 |  | Table 1 |
| Warm temperate | region | 45.5 | region 5 |  | Table 1 |
| Cool temperate | region | 9.4 | region 4 |  | Table 1 |
| Boreal | region | 0.8 | region 3 |  | Table 1 |
| Nival | belt | 0.6 | belt 1 |  | Table 2 |
| Alpine | belt | 1.8 | belt 2 |  | Table 2 |
| Subalpine | belt | 6.4 | belt 3 |  | Table 2 |
| Montane | belt | 15.8 | belt 4 |  | Table 2 |
| Lower montane | belt | 14.6 | belt 5 |  | Table 2 |
| Premontane | belt | 1.9 | belt 6 |  | Table 2 |
| Basal | belt | 58.9 | belt 0 |  | Table 2 |
| Superarid | humidity | 0.17 |  | Superarid | Table 4 |
| Perarid | humidity | 2.03 |  | Perarid | Table 4 |
| Arid | humidity | 8.91 |  | Arid | Table 4 |
| Semiarid | humidity | 32.6 |  | Semiarid | Table 4 |
| Subhumid | humidity | 31.3 |  | Subhumid | Table 4 |
| Humid | humidity | 21.59 |  | Humid | Table 4 |
| Perhumid | humidity | 2.42 |  | Perhumid | Table 4 |
| Superhumid | humidity | 0.66 |  | Superhumid | Table 4 |
| Semisaturated | humidity | 0.24 |  | Superhumid | Table 4; beyond the triangle, merged with superhumid |
| Subsaturated | humidity | 0.07 |  | Superhumid | Table 4; beyond the triangle, merged with superhumid |
| Warm temperate dry forest | zone (largest) | 15 | zone code 2050 |  | text, p. 27 |
| Subtropical dry forest | zone (largest) | 9 | zone code 2760 |  | text, p. 27 |
| Warm temperate thorn steppe | zone (largest) | 8 | zone code 1950 |  | text, p. 27 |
| Warm temperate montane desert scrub | zone (largest) | 7 | zone code 1254 |  | text, p. 27 |

## Table S2 Sensitivity variants

Share of the domain (%) whose zone differs from the main map (1991-2020) in each variant.

| Variant | Zone changed (% of domain) | Remarks |
|---|---:|---|
| Hexagon assigned by nearest centroid instead of the bands of the diagram | 46.5 | Bolivia 92%, Peru 72%, Colombia 69%; changes the geometry of the hexagons |
| Penman-Monteith PET from CHELSA instead of eq. 2 | 19.1 | |
| Critical temperature line instead of frost | 18.0 | Uruguay 91%, Argentina 58%, Mexico 50% |
| Precipitation −10% | 15.2 | |
| Precipitation +10% | 13.6 | |
| Region from thermal biotemperature (without the correction above 24 °C) | 10.2 | Mexico 46%, Paraguay 66% |
| Temperature −0.5 °C | 7.9 | |
| Temperature +0.5 °C | 6.6 | |
| Frost threshold 0.1 day per year | 2.8 | Paraguay 49% |
| Hourly biotemperature: mean of 24 hourly values of a sinusoid between Tmin and Tmax = 2T − Tmin, limited to 0-30 °C | 2.2 | |
| Frost threshold 1 day per year | 1.6 | |
| Frost bias field from the mean Tmin bias at stations instead of the frost-day calibration | 1.0 | |

---

## Figure S1

Probability of keeping the zone over the Chaco and southern Brazil (a), proximity of log₂ R to the nearest humidity limit, |log₂ R − round(log₂ R)| (b), and zones (c). The lines of low probability follow class limits that cross smooth climatic gradients (Spearman ρ between probability and distance to the limit = 0.28) (`figuras/manuscript/figS_mc_limits.png`).

---

## Figure S2

(a) FAO level I Holdridge ecological zones in 1991-2020, aggregated from the hexagons as in Audebert et al. (2024): rain and wet forest, moist forest, dry forest, shrubland and desert in each latitudinal row (colour: humidity group; lightness: row). (b) Change of level I class between 1961-1990 and 1991-2020, by a change of latitudinal row (thermal, 4.7% of the area) or within the row (hydric, 4.7%), on the map reduced for display. (c) Change of IPCC climate zone (IPCC, 2019) at the 10,000 design-weighted points, by temperature group (1.5%) or moisture class (5.6%); small grey dots: unchanged.

---

## References cited in the Supporting Information

Aldwaik, S. Z., & Pontius, R. G., Jr. (2012). Intensity analysis to unify measurements of size and stationarity of land changes by interval, category, and transition. *Landscape and Urban Planning*, 106, 103-114. https://doi.org/10.1016/j.landurbplan.2012.02.010

Alpízar Vaglio, E. (2014). *Zonificación agroecológica del café (Coffea arabica) y el cacao (Theobroma cacao) en Costa Rica, mediante el sistema de zonas de vida* [Master's thesis, Instituto Tecnológico de Costa Rica]. https://repositoriotec.tec.ac.cr/handle/2238/3930

Alvares, C. A., Stape, J. L., Sentelhas, P. C., de Moraes Gonçalves, J. L., & Sparovek, G. (2013). Köppen's climate classification map for Brazil. *Meteorologische Zeitschrift*, 22, 711-728. https://doi.org/10.1127/0941-2948/2013/0507

Audebert, P., Milne, E., Schiettecatte, L.-S., Dionisio, D., Sinitambirivoutin, M., Pais, C., Proença, C., & Bernoux, M. (2024). Ecological zoning for climate policy and global change studies. *Nature Sustainability*, 7, 1294-1303. https://doi.org/10.1038/s41893-024-01416-5

Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society Series B*, 57, 289-300. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x

Bolaños, R. A., & Watson, V. (1993). *Mapa ecológico de Costa Rica (zonas de vida), según el sistema de clasificación de zonas de vida del mundo de L. R. Holdridge* [Map, 1:200,000]. Centro Científico Tropical.

Burrows, M. T., Schoeman, D. S., Buckley, L. B., et al. (2011). The pace of shifting climate in marine and terrestrial ecosystems. *Science*, 334, 652-655. https://doi.org/10.1126/science.1210288

Cressie, N., & Hawkins, D. M. (1980). Robust estimation of the variogram. *Mathematical Geology*, 12, 115-125. https://doi.org/10.1007/BF01035243

De la Cruz, J. R. (1982). *Clasificación de zonas de vida de Guatemala a nivel de reconocimiento*. Instituto Nacional Forestal (INAFOR).

Derguy, M. R., Frangi, J. L., Drozd, A. A., Arturi, M. F., & Martinuzzi, S. (2019). *Holdridge life zone map: Republic of Argentina* (General Technical Report IITF-GTR-51). USDA Forest Service, International Institute of Tropical Forestry. https://data.fs.usda.gov/research/pubs/iitf/iitf_gtr_51.pdf

Espinal, L. S., & Montenegro, E. (1963). *Formaciones vegetales de Colombia: memoria explicativa sobre el mapa ecológico*. Instituto Geográfico Agustín Codazzi.

González M., A. (1965). Un punto de vista sobre la investigación agropecuaria en Colombia. *Acta Agronómica*, 15. https://revistas.unal.edu.co/index.php/acta_agronomica/article/view/48928

Hamed, K. H., & Rao, A. R. (1998). A modified Mann-Kendall trend test for autocorrelated data. *Journal of Hydrology*, 204, 182-196. https://doi.org/10.1016/S0022-1694(97)00125-X

IPCC. (2019). *2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories. Volume 4: Agriculture, Forestry and Other Land Use*, Chapter 3, Annex 3A.5 (with the 1st corrigenda). IPCC.

Loarie, S. R., et al. (2009). The velocity of climate change. *Nature*, 462, 1052-1055. https://doi.org/10.1038/nature08649

Melgar, W. (2003). *Estado de la diversidad biológica de los árboles y bosques de Guatemala* (Documentos de Trabajo: Recursos Genéticos Forestales FGR/53S). FAO. https://www.fao.org/4/j0605s/j0605s00.htm

Pettitt, A. N. (1979). A non-parametric approach to the change-point problem. *Applied Statistics*, 28, 126-135. https://doi.org/10.2307/2346729

Pontius, R. G., Jr., & Millones, M. (2011). Death to Kappa: birth of quantity disagreement and allocation disagreement for accuracy assessment. *International Journal of Remote Sensing*, 32, 4407-4429. https://doi.org/10.1080/01431161.2011.552923

Sen, P. K. (1968). Estimates of the regression coefficient based on Kendall's tau. *Journal of the American Statistical Association*, 63, 1379-1389. https://doi.org/10.1080/01621459.1968.10480934

Tres, A., Tetto, A. F., Soares, R. V., Wendling, W. T., & Santos, G. H. (2020). Ecological life zones of Brazil. *Floresta*, 50(3), 1575-1584. https://doi.org/10.5380/rf.v50i3.64833

Wilks, D. S. (2016). "The stippling shows statistically significant grid points": how research results are routinely overstated and overinterpreted, and what to do about it. *Bulletin of the American Meteorological Society*, 97, 2263-2273. https://doi.org/10.1175/BAMS-D-15-00267.1

