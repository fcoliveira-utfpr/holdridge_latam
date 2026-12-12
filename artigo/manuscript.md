# Holdridge life zones of continental Latin America at 1 km, validated against national life-zone maps, and their observed shifts since 1961

**Authors** Fabrício Correia de Oliveira [INSERIR COAUTORES E AFILIAÇÕES]

**Target journal** Global Ecology and Biogeography (Data and methods / Research paper)

**Running title** Holdridge life zones of Latin America and their shifts

---

## Abstract

**Aim** To produce a harmonized map of the full Holdridge life-zone classification (life zone, latitudinal region and altitudinal belt) for continental Latin America, to validate it against stations, national life-zone maps, climate products and ecosystem function, and to quantify where and why life zones shifted between 1961-1990 and 1991-2020.

**Location** Mexico, Central America and continental South America (20.3 million km², 21 countries and territories, 370 first-level units).

**Time period** 1901 to 2024 (map normal 1991-2020).

**Major taxa studied** Not applicable (bioclimatic classification).

**Methods** CHELSA V2.1 monthly normals at 30 arc-seconds were classified with an open implementation of the full Holdridge system, with frost occurrence mapped from daily minimum temperature and calibrated on 1,897 stations. The 1961-1990 normal and moving 30-year normals were built by the delta method (TerraClimate, ERA5-Land, CRU TS). Trends from 1981 to 2024 used Mann-Kendall tests with the Hamed-Rao correction and false discovery rate control. Uncertainty was propagated by Monte Carlo with spatially correlated station errors.

**Results** Tropical moist forest (31.1%) and tropical dry forest (16.0%) cover almost half of the area. Quantity agreement with national maps reached 80% (Colombia), 82% (Costa Rica), 76% (Brazil) and 63% (Guatemala). Between the two normals, 11.8% of the area changed zone; 50% of this change is attributable to temperature alone and 35% to precipitation alone, and 62% is reproduced in direction by three climate products. Montane belts in the Andes rose 36 to 65 m.

**Main conclusions** The life zones of Latin America are shifting at a rate that already exceeds early twentieth-century variability, mainly along humidity limits in the lowlands and thermal limits in the mountains.

**Keywords** bioclimatic classification; climate change; CHELSA; life zones; mountain belts

---

## 1 Introduction

The life-zone system was formulated from observations in tropical America (Holdridge, 1947) and later expanded into a full hierarchy of latitudinal regions, altitudinal belts and humidity provinces (Holdridge, 1967; Holdridge et al., 1971). Three variables define a zone, namely the mean annual biotemperature, the annual precipitation and the ratio of potential evapotranspiration to precipitation, and they are arranged on logarithmic axes so that each hexagon of the diagram spans a doubling of precipitation or of the evapotranspiration ratio. The same logic produces the latitudinal regions and the altitudinal belts, separated at a site by the frost line (Lugo et al., 1999).

Latin America is where the system was used most. From the 1950s to the 1990s, national life-zone maps were drawn for Peru (Tosi, 1960), Colombia (Espinal & Montenegro, 1963), Venezuela (Ewel & Madriz, 1968), Ecuador (Cañadas, 1983), Guatemala (De la Cruz, 1982) and Costa Rica (Bolaños & Watson, 1993), among others, and a map of Argentina followed decades later (Derguy et al., 2019). These maps were built from a few hundred stations, interpolated partly by hand and drawn with national conventions; the "subtropical" belt of the Colombian and Central American maps, for example, corresponds to the premontane belt of the original diagram. They were never harmonized, and the climate behind them is that of the mid-twentieth century.

Global applications of Holdridge followed a different route. Gridded climatologies at 0.5° or coarser were classified into the 38 hexagons without altitudinal belts (Leemans, 1990; Monserud & Leemans, 1992), and recent global studies at about 1 km quantified changes in the extent of life zones over the twentieth century (Elsen et al., 2022) or the precipitation uncertainty of life zones projected by CMIP6 models (Navarro et al., 2024). Regional studies addressed Argentina (Derguy et al., 2021), Brazil (Lima et al., 2022 [CONFIRMAR AUTORES]), Costa Rica (Birkel et al., 2021) and Central America (Khatun et al., 2013), mostly under future scenarios and with simplified versions of the system. None of these works mapped the full classification over the continent, checked it against the national maps that used the same system, or tested the observed change pixel by pixel against interannual variability and data uncertainty.

Three gaps follow. A continental map of the full classification at the resolution of the national maps does not exist. The national maps have never been used as a reference to validate a gridded classification, although they are the only validation within the system itself. And the observed shifts of life zones in the region have not been separated into a thermal and a hydric component, nor quantified as a rise of the altitudinal belts with confidence intervals. The hypotheses were that (H1) at least 10% of the area changed zone between 1961-1990 and 1991-2020; (H2) temperature dominates the change in the mountains and precipitation in the tropical lowlands; (H3) the altitudinal belts rose detectably along the Andes; (H4) agreement with the national maps is higher in humid forests than in dry and transitional zones; and (H5) the precipitation uncertainty between products is of the same order as the change signal, so that the consistent fraction of change is smaller than the raw fraction (Navarro et al., 2024).

This study aimed to establish a harmonized 1 km map of the full Holdridge life zones of continental Latin America for 1991-2020, to validate it against stations, national life-zone maps, climate products and ecosystem function, and to quantify the shifts of life zones since 1961 together with their attribution to temperature and precipitation.

---

## 2 Material and methods

### 2.1 Study area and units

The domain covers Mexico, Central America (Guatemala to Panama and Belize) and continental South America with French Guiana, from 33.3° N to 57° S and from 118° W to 34° W (Figure 1). Oceanic islands and the Antilles were excluded, because CHELSA is less reliable on small islands; islands connected to the mainland by chains of islands no more than 100 km apart were kept. Country and first-level boundaries came from GADM 4.1 and were rasterized on the CHELSA grid (370 units). Areas were computed with the exact area of each geographic pixel on the authalic sphere.

### 2.2 Climate data

The map used the CHELSA V2.1 monthly normals of mean temperature and precipitation for 1991-2020 at 30 arc-seconds (Karger et al., 2017), with the Copernicus GLO-90 digital elevation model resampled to the same grid. Frost used daily minimum temperature statistics from ERA5-Land for 1991-2020 (Muñoz-Sabater et al., 2021). Other products entered as comparison or as the source of anomalies: TerraClimate (Abatzoglou et al., 2018), CRU TS 4.08 (Harris et al., 2020), CHIRPS (Funk et al., 2015), WorldClim 1.4 (Hijmans et al., 2005) and ERA5-Land. Station data for validation came from GHCN-Daily (Menne et al., 2012), GSOD, INMET (Brazil), the Servicio Meteorológico Nacional (Argentina) and WMO climate normals.

### 2.3 Holdridge classification

The classification followed Holdridge (1967) and Lugo et al. (1999) as implemented in the agrometeorologiapy library, version 1.6.0 [INSERIR DOI DA BIBLIOTECA], with the hexagons delimited by the bands of the diagram. Mean annual biotemperature was computed from the monthly mean temperature *T*ₘ (eq. 1):

BT = (1/12) Σₘ T′ₘ, with T′ₘ = Tₘ − 0.03 |φ| (Tₘ − 24)² if Tₘ > 24 °C, and T′ₘ = 0 if T′ₘ < 0 or T′ₘ > 30 °C (eq. 1)

where BT is the biotemperature (°C), Tₘ the mean temperature of month m (°C) and φ the latitude (degrees). The correction above 24 °C follows Holdridge (1967). Potential evapotranspiration and its ratio to precipitation were (eq. 2 and eq. 3):

PET = 58.93 BT (eq. 2)

R = PET / P (eq. 3)

where PET is the annual potential evapotranspiration (mm), P the annual precipitation (mm) and R the potential evapotranspiration ratio (dimensionless). Each pixel was assigned to the hexagon whose bands of log₂ P and log₂ R contain it, with the transition rule of the library for points near a vertex.

The latitudinal region was taken from the biotemperature reduced to sea level with a lapse rate of 6 °C km⁻¹ and corrected for latitude; the altitudinal belt from the difference between the site biotemperature and the sea-level biotemperature. The warm temperate and subtropical regions, and the lower montane and premontane belts, were separated by frost, defined as at least 0.5 frost days per year (Lugo et al., 1999). The zone code combines the hexagon (1 to 38), the region (1 to 7) and the belt (0 basal, 1 nival to 6 premontane). For maps of axes, the thermal class at the site is the region in the basal belt and the belt elsewhere, and the humidity province is the class of R of the hexagon (superarid to superhumid).

Frost days were modelled for each month as the probability that the daily minimum temperature falls below 0 °C, Φ(−(Tmin + b)/(k σ)), where Tmin is the CHELSA monthly minimum temperature, σ the daily standard deviation of ERA5-Land and b and k calibration terms. The field of b was calibrated with frost-day observations at 1,897 stations (INMET, SMN Argentina, GHCN-Daily and GSOD) with a Gaussian kernel of 100 km, and it falls back on the field of Tmin bias where stations are lacking. In cross-validation leaving one station out, the frost/no-frost classification was correct at 89.7% of the stations (Brazil 97.6%, mean absolute error 0.11 days per year).

### 2.4 Normal 1961-1990, moving normals and trends

The 1961-1990 normal was built by the delta method. Monthly anomalies of TerraClimate for 1961-1990 relative to 1991-2020 were averaged on a 0.1° grid and added to the CHELSA normal, bilinearly interpolated, additively for temperature and as a ratio for precipitation (eq. 4):

P₆₁ = P₉₁ × clip((P̄ₜc,₆₁ + 10)/(P̄ₜc,₉₁ + 10), 0.25, 4) (eq. 4)

where P₆₁ and P₉₁ are the monthly precipitation of the two normals at 1 km (mm), P̄ₜc are the TerraClimate monthly normals of each period (mm) and the 10 mm floor limits the ratio in dry months. Frost in 1961-1990 kept the bias field of 1991-2020 with the older minimum temperature.

Moving 30-year normals with the last year from 1930 to 2024 were computed at 10,000 points stratified by zone, with CRU TS anomalies (0.5°) until 1957 and TerraClimate afterwards, both relative to their own 1991-2020 normal. Frost days of each window were interpolated in the mean temperature anomaly between the two frost maps. Time of emergence was the first window end after which the zone stayed outside the set of zones of the windows ending from 1960 to 1990.

Annual series of thermal biotemperature (eq. 1 without the correction above 24 °C), log₂ P and log₂ R from 1981 to 2024 were computed from TerraClimate and averaged to 0.1° (179,729 land cells). Trends were tested with the Mann-Kendall test with the Hamed-Rao correction for serial correlation (Hamed & Rao, 1998), their magnitude estimated by the Sen slope (Sen, 1968), and significance controlled by the Benjamini-Hochberg false discovery rate at q = 0.10 (Benjamini & Hochberg, 1995; Wilks, 2016). Change points in the domain mean were tested with the Pettitt test (Pettitt, 1979).

### 2.5 Analyses of change

Change between the two normals was classified per pixel as warmer or colder when the thermal class changed and, otherwise, as drier or wetter when the humidity province changed. Intensity analysis followed Aldwaik and Pontius (2012). To attribute change, each of the 10,000 points was reclassified with the temperature of 1961-1990 and the precipitation of 1991-2020, and vice versa; the change was thermal only, hydric only, both, or only by the combination of the two.

The ascent of the montane belts was estimated in the Andes and in Mexico and Central America as the difference of the median elevation of each belt between the two normals in bands of 1° of latitude, at 1 km. Confidence intervals came from a block bootstrap with blocks of 0.5° of longitude (500 replicates). Climate velocity was the ratio of the 1981-2024 trend of thermal biotemperature to its spatial gradient (Loarie et al., 2009).

To separate signal from data uncertainty, the 1961-1990 normal was rebuilt at the points from TerraClimate, ERA5-Land and CRU TS. A change was called consistent when the three products changed the zone in the same direction of both axes.

### 2.6 Validation

Six validation lines were used. (V1) CHELSA temperature and precipitation were compared with station normals (3,020 stations for temperature, 3,459 for precipitation). (V2) The biotemperature from monthly normals was compared with the hourly biotemperature of 2,731 stations, reconstructed from daily extremes with a sine curve. (V3) The Earth Engine port of the classification was compared with the Python implementation at 10,000 points. (V4) The map was reclassified with four other products at 0.05° and compared by overall agreement and Cohen's kappa. (V5) Areas per thermal class, humidity province and zone were compared with the published areas of the national maps of Colombia, Costa Rica, Guatemala, Brazil and Argentina, after harmonization of the national legends; agreement was the sum of the minima of the two area distributions. (V6) Tree cover, aboveground biomass (ESA CCI), canopy height, GEDI biomass and net primary production were compared among zones at 15,157 points with low human modification, by Kruskal-Wallis ε² with a spatial block bootstrap. The association between zones and the RESOLVE ecoregions (Dinerstein et al., 2017) was measured with Cramér's V and normalized mutual information.

Uncertainty of the map was propagated by Monte Carlo (V9). The residuals of V1 were modelled with robust variograms (Cressie & Hawkins, 1980) fitted with exponential models; temperature had a nugget of 1.07 °C², a partial sill of 0.55 °C² and a range of 129 km, and ln P a standard deviation of 0.25 without spatial structure above about 25 km. Gaussian random fields with these properties perturbed the inputs in 1,000 realizations at the points and 100 realizations over the map at about 4 km. Interannual stability (V10) was the share of years from 1991 to 2020 in which the zone of the year, built from the CHELSA normal plus the TerraClimate anomaly of the year, matched the zone of the normal.

Sensitivity (V8) compared the main map with variants: temperature ±0.5 °C, precipitation ±10%, Penman-Monteith PET from CHELSA instead of eq. 2, the critical temperature line instead of frost, frost thresholds of 0.1 and 1 day per year, hourly biotemperature and the hexagon assigned by the nearest centroid.

All processing was done in Python and Google Earth Engine (Gorelick et al., 2017). Code, data, the interactive map and an Earth Engine application are available (see Data availability).

---

## 3 Results and discussion

### 3.1 Life zones of Latin America in 1991-2020

The map contains 92 full zones (Figure 1). Tropical moist forest covers 31.1% of the area and tropical dry forest 16.0%, followed by warm temperate dry forest (6.5%), warm temperate moist forest (6.1%) and tropical premontane moist forest (5.1%). The tropical region occupies 69.9% of the area and the warm temperate region 20.8%; the basal belt covers 79.1%, the premontane belt 9.7% and the belts from lower montane to nival 13.2% together, almost all in the Andes, the Mexican highlands and the Central American cordilleras (Figure 2). By humidity province, humid (48.4%) and subhumid (28.4%) dominate, and the arid to perarid provinces cover 3.4%, mainly on the Pacific coast of Peru and Chile and in northwestern Mexico.

The size of the tropical region depends on the latitude correction of biotemperature. Without it, about half of Mexico fell in the tropical region; with the corrected sea-level biotemperature, 47.2% of Mexico and 5.8% of Paraguay are tropical, close to what the national maps show. Frost was decisive in the Southern Cone and in Mexico. Replacing it by the critical temperature line changes the zone of 18% of the domain, including 91% of Uruguay, 58% of Argentina and 50% of Mexico, where the subtropical region becomes warm temperate. Lugo et al. (1999) described this ambiguity of the subtropical and warm temperate regions, and the results show that its practical weight in Latin America is concentrated where frost is rare and irregular. Paraguay lies on the frost boundary: a threshold of 0.1 instead of 0.5 frost days per year changes 49% of its area.

### 3.2 Validation

**Inputs and method.** CHELSA reproduced the station temperature normals with a mean error of +0.21 °C, a mean absolute error of 1.0 °C and a Willmott index of 0.97, and precipitation with a median bias of +3.9%, which rises to +36% above 3,000 m (V1). The biotemperature from monthly normals exceeded the hourly biotemperature of the stations by 0.40 °C on average and by 0.77 °C in the class above 24 °C, because hours above 30 °C are hidden in months whose mean is below 30 °C (V2). This bias moves 6.3% of the stations across a biotemperature class. The hourly variant changes only 2.2% of the map, so the monthly formulation of Holdridge (1967) and Lugo et al. (1999) was kept. The Earth Engine and Python implementations agreed at 100% of the 10,000 points for zone, region and belt (V3).

**Climate products.** Reclassified with CHIRPS plus CHELSA temperature, ERA5-Land, WorldClim 1.4 and TerraClimate, the full zone agreed with the main map at 78.7%, 73.0%, 69.5% and 69.3% of the area (kappa from 0.64 to 0.75; V4). The thermal axis agreed at 91% to 93% and the humidity axis at 74% to 79%, and almost all of the humidity disagreement was allocation (18 to 21 points) rather than quantity (3 to 6 points). Precipitation is therefore the main source of disagreement between products, through the position of each humidity limit more than through the total area of each province. Agreement was lowest in the Andes (Peru 53% to 56%, Ecuador 43% to 57%) and highest in Brazil (80% to 90%) and Uruguay (about 100%).

**National life-zone maps.** Quantity agreement with the national maps reached 97% (thermal class), 82% (humidity) and 80% (zone) in Colombia, 85%, 95% and 82% in Costa Rica, 96%, 73% and 63% in Guatemala and 77%, 85% and 76% in Brazil (V5). In Argentina, agreement of region rose from 60% to 74% and of belt from 79% to 91% when the critical temperature line was used, as in Derguy et al. (2019), so the main difference there is the frost rule and not the climate data. The present map is warmer than the national maps, which agrees with both warming and the warm bias of monthly biotemperature: the tropical basal area of Costa Rica rises from 43% to 58% and that of Brazil from 55% to 78%. The 1961-1990 map agrees better with the national maps than the 1991-2020 map (Brazil zone 76% to 80%, Costa Rica 82% to 85%, Guatemala 63% to 66%), which is consistent with the age of their data. H4 could not be tested formally, because the published tables give areas and not locations; in Guatemala and Colombia, the largest disagreements were in the humidity of the Petén and of the moist to wet transition.

**Ecosystem function.** Zones separated the observed vegetation at natural sites with Kruskal-Wallis ε² of 0.78 for tree cover, 0.76 for ESA CCI biomass, 0.69 for net primary production, 0.66 for canopy height and 0.41 for GEDI biomass (V6), with block bootstrap intervals above 0.36 in every case. The humidity hexagon alone gave ε² from 0.36 to 0.70, and region and belt alone at most 0.33; within each region and belt, the vegetation variables increased with humidity (weighted Spearman ρ from 0.40 to 0.50), and between neighbouring hexagons the wetter one had the larger value in 35% to 55% of the pairs with a significant difference. Net primary production saturated in tropical wet and rain forests at about 1.1 kg C m⁻² yr⁻¹. The association between zones and RESOLVE biomes (Cramér's V 0.57) was strongest in Chile (0.79) and weakest in Paraguay (0.31), where the savanna biome of the Cerrado, Chaco and Llanos splits zones of dry and moist forest. Fire and soil define these savannas and are absent from the Holdridge criteria.

**Uncertainty and stability.** Under the propagated station error, the probability that a pixel keeps its zone was 0.64 on average, 0.95 for region, 0.88 for belt and 0.70 for humidity, and 19% of the area had a probability below 0.5 (V9; Figure 3). These values are a lower bound of certainty, because the station residuals include representativeness error. Year by year, a point stayed in the zone of its normal in 75% of the years from 1991 to 2020, and 35% of the area stayed in at least 90% of the years (V10). Between 19% and 36% of the area left its zone in each year, with peaks in 1998, 2015 and during the drought of 2019 and 2020.

### 3.3 Shifts of life zones between 1961-1990 and 1991-2020

Between the two normals, 11.8% of the area changed zone (2.4 million km²; Figure 4), which supports H1. The change was warmer in 4.6% of the area, colder in 0.1%, drier in 5.5% and wetter in 2.8% (the thermal and humidity categories overlap). Ecuador (18.9%) and Mexico (18.8%) changed most, followed by Guatemala (14.4%), Peru (13.7%), Chile (13.2%) and Brazil (12.6%); Uruguay changed in 0.1% of its area. The largest transitions were tropical dry forest to tropical moist forest (250,000 km², wetter), tropical premontane moist forest to tropical dry forest (215,000 km², warmer, as the premontane belt is replaced by the basal belt) and tropical dry to very dry forest (156,000 km²). Intensity analysis gave an interval intensity of 11.8%, with 65 of 94 zones active in gains and 68 in losses; the tropical premontane moist forest lost 30% of its 1961-1990 area.

Half of the change (50%) is attributable to temperature alone, 35% to precipitation alone and 13% to both. Temperature dominated in Guatemala (100%), Costa Rica (89%), Venezuela (73%), Mexico (69%), Colombia (68%) and Chile (67%), and precipitation in Paraguay (81%), Ecuador (79%) and Bolivia (66%), with an almost even share in Brazil (43% thermal, 50% hydric). This pattern agrees with H2 only in part. Temperature dominates where mountains and the premontane belt are extensive, as expected, but also in the dry lowlands of Mexico and Venezuela, where warming raises PET and pushes the humidity province towards drier classes. In Holdridge's diagram, a rise in biotemperature moves a site both to a warmer class and to a higher R, so the thermal attribution includes a part of the drying.

The direction of change in the diagram space confirms this coupling. About 97% of the area moved towards higher biotemperature; the basal belt tended to move warmer and wetter, and the montane belts warmer and drier. When the 1981-2024 trends are extrapolated, the first limit crossed is the humidity limit in 74% of the area, against 10% for the thermal limit, because warming raises R continuously while the thermal limits are a doubling of biotemperature apart.

The montane belts rose in the Andes by 36 to 65 m (from 12 to 22 m per decade), with 62% to 88% of the latitude bands showing a 95% interval above zero and none below zero (Figure 5), which supports H3. In Mexico and Central America the premontane belt rose 81 m and the montane belt 108 m (36 m per decade). These values agree with the expected rise for a warming of 0.3 to 0.45 °C under a lapse rate of 6 °C km⁻¹ (50 to 75 m). The median climate velocity of biotemperature was 5.6 km per decade, above the global estimate of Loarie et al. (2009) for the present climate (about 4 km per decade [CONFIRMAR DADO]); it reached 8.7 km per decade in the lowlands and 0.5 to 1.3 km per decade in the montane belts, with the highest values in Paraguay (30 km per decade), where the biotemperature gradient is very weak.

### 3.4 Trends from 1981 to 2024 and moving normals

Thermal biotemperature increased by 0.20 °C per decade, with significant increases in 88% of the area after FDR control and no significant decrease (Figure 6). Increases reached 0.3 °C per decade in Mexico and Guatemala, and the share of significant cells was small in Bolivia, Ecuador and Peru, where TerraClimate has fewer stations and the trend is weaker. The corrected biotemperature of eq. 1 decreased in 23% of the area, in the hottest lowlands, because the correction above 24 °C makes biotemperature fall as temperature rises. This non-monotonic behaviour is a property of the system and argues for using the thermal biotemperature to locate the belts and the thermal limits under warming. Precipitation decreased significantly in 12% of the area, with the largest shares in Paraguay (40%), Bolivia (39%) and Argentina (33%), and increased in 3%. The Pettitt test placed the change point of the domain mean in 2008 for biotemperature (p < 0.001) and in 2011 for precipitation (p from 0.02 to 0.04).

Moving normals put the recent change in historical perspective (Figure 7). Windows ending before 1960 already differed from 1961-1990 in about 15% of the area, almost all through humidity (drier about 6%, wetter about 5%) and with at most 1.5% of thermal change. The area in another zone than 1961-1990 then fell to zero in 1990 by construction and rose to 20.6% in the window ending in 2024, with 10.4% warmer, 9.3% drier and 3.6% wetter. The slope was −1.2% per decade until 1980 and +4.2% per decade afterwards. The present change therefore exceeds the early-century variability in size and differs from it in kind, since it is driven by temperature. The zone emerged from its 1960-1990 envelope in 12.9% of the area by 2024 (median year 2018), with the highest shares in Costa Rica (27%), Mexico (26%), Chile (23%) and Peru (18%). Before 1930, CRU TS relies on few stations in Ecuador, Costa Rica and parts of Peru and Colombia, and the early windows are less certain there.

### 3.5 Signal and data uncertainty

Of the area that changed on the map, 97% changed with at least two of the three products used to build 1961-1990, 67% with all three, and 62% with all three and in the same direction of both axes (Figure 8). The consistent change is therefore about 7.3% of Latin America, against 11.8% of raw change. The consistent fraction was 74% to 76% in Mexico, Colombia, Venezuela and Ecuador, where the change is mainly thermal, and 16% in Paraguay, where the change is hydric and the products disagree on rainfall. H5 holds for the hydric change and not for the thermal change. Navarro et al. (2024) reached a similar conclusion for CMIP6 projections, with precipitation as the source of low consensus in life zones; the present results show that the same applies to observations.

### 3.6 Limitations

The Holdridge system uses annual values and does not represent seasonality, which explains part of the disagreement with RESOLVE biomes in seasonal savannas. The PET of eq. 2 depends only on biotemperature; Penman-Monteith PET changes the zone in 19.1% of the area. Station density limits both the CHELSA precipitation in the high Andes (+36% bias above 3,000 m) and the early CRU TS windows. The point sample of the attribution and consistency analyses over-represents zone boundaries (17.5% of the points changed zone against 11.8% of the map), so these results are reported as shares of the mapped change. The national maps were compared by areas because their digital versions were not available.

---

## 4 Conclusions

1. The full Holdridge classification of continental Latin America at 1 km contains 92 zones; tropical moist and dry forests cover 47% of the area, and frost and the latitude correction of biotemperature determine the extent of the subtropical and tropical regions in the Southern Cone and in Mexico.
2. The map agrees with the national life-zone maps at 63% to 82% of the zone area and at 77% to 97% of the thermal class area; it separates vegetation structure and productivity (ε² up to 0.78), and its zone is stable under station error in 64% of the area.
3. Between 1961-1990 and 1991-2020, 11.8% of the area changed zone, 7.3% consistently across three climate products; temperature alone explains half of the change and precipitation alone one third.
4. Montane belts rose 36 to 65 m in the Andes and up to 108 m in Mexico and Central America, and thermal biotemperature increased by 0.20 °C per decade from 1981 to 2024 in 88% of the area.
5. The area in another zone than 1961-1990 reached 20.6% in the 1995-2024 normal, beyond the hydric variability of the early twentieth century, and the zone has already emerged from its historical envelope in 12.9% of the area.

---

## Acknowledgements

[INSERIR] CAPES, Fundação Araucária and UTFPR.

## Data availability

The 1 km maps (1961-1990 and 1991-2020), variables, trends and validation tables are available in the GitHub release of the repository https://github.com/fcoliveira-utfpr/holdridge_latam [INSERIR DOI ZENODO]. An interactive map and atlas in Spanish, Portuguese and English, with summaries for each country and first-level unit, are at [INSERIR URL GITHUB PAGES], and an Earth Engine application with the point series at [INSERIR URL DO APP].

---

## Figures

1. Life zones of continental Latin America, 1991-2020, with the thermal class by humidity province legend (source `atlas/en/fig_zonas.png`).
2. The axes: latitudinal region, altitudinal belt, thermal class and humidity province (`atlas/en/fig_ejes.png`).
3. Validation: agreement with national maps by axis, climate products, ecosystem function and Monte Carlo probability (`figuras/results/r06`, `r07`, `figuras/validation/v06_functional.png`) [PREPARAR FIGURA FINAL].
4. Zones of 1961-1990, kind of change and change by country (`atlas/en/fig_cambio.png`).
5. Climate velocity and ascent of the montane belts (`atlas/en/fig_velocidad.png`).
6. Trends of thermal biotemperature and precipitation from 1981 to 2024 (`atlas/en/fig_tendencias.png`).
7. Moving 30-year normals and time of emergence (`atlas/en/fig_normales.png`).
8. Attribution and consistency of change across products (`figuras/results/r11`) [PREPARAR FIGURA FINAL].

---

## References

Abatzoglou, J. T., Dobrowski, S. Z., Parks, S. A., & Hegewisch, K. C. (2018). TerraClimate, a high-resolution global dataset of monthly climate and climatic water balance from 1958-2015. *Scientific Data*, 5, 170191. https://doi.org/10.1038/sdata.2017.191

Aldwaik, S. Z., & Pontius, R. G., Jr. (2012). Intensity analysis to unify measurements of size and stationarity of land changes by interval, category, and transition. *Landscape and Urban Planning*, 106, 103-114. https://doi.org/10.1016/j.landurbplan.2012.02.010

Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society Series B*, 57, 289-300. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x

Birkel, C., Dehaspe, J., Chavarría Palma, A., et al. (2021). [CONFIRMAR INICIAIS] Projected climate change impacts on tropical life zones in Costa Rica. *Progress in Physical Geography: Earth and Environment*. https://doi.org/10.1177/03091333211047046 [INSERIR VOLUME E PÁGINAS]

Bolaños, R. A., & Watson, V. (1993). *Mapa ecológico de Costa Rica según el sistema de clasificación de zonas de vida del mundo de L. R. Holdridge*. Centro Científico Tropical. [CONFIRMAR DADO]

Cañadas, L. (1983). *El mapa bioclimático y ecológico del Ecuador*. MAG-PRONAREG. [CONFIRMAR DADO]

Cressie, N., & Hawkins, D. M. (1980). Robust estimation of the variogram. *Mathematical Geology*, 12, 115-125. https://doi.org/10.1007/BF01035243

De la Cruz, J. R. (1982). *Clasificación de zonas de vida de Guatemala a nivel de reconocimiento*. INAFOR. [CONFIRMAR DADO]

Derguy, M. R., Frangi, J. L., Drozd, A. A., Arturi, M. F., & Martinuzzi, S. (2019). *Holdridge life zone map: Republic of Argentina* (General Technical Report IITF-GTR-51). USDA Forest Service, International Institute of Tropical Forestry. https://data.fs.usda.gov/research/pubs/iitf/iitf_gtr_51.pdf

Derguy, M. R., Martinuzzi, S., & Arturi, M. F. (2021). Bioclimatic changes in ecoregions of southern South America: trends and projections based on Holdridge life zones. *Austral Ecology*. https://doi.org/10.1111/aec.13142 [INSERIR VOLUME E PÁGINAS]

Dinerstein, E., et al. (2017). An ecoregion-based approach to protecting half the terrestrial realm. *BioScience*, 67, 534-545. https://doi.org/10.1093/biosci/bix014

Elsen, P. R., et al. (2022). Accelerated shifts in terrestrial life zones under rapid climate change. *Global Change Biology*, 28(3), 918-935. https://doi.org/10.1111/gcb.15962 [CONFIRMAR COAUTORES]

Espinal, L. S., & Montenegro, E. (1963). *Formaciones vegetales de Colombia*. Instituto Geográfico Agustín Codazzi. [CONFIRMAR DADO]

Ewel, J. J., & Madriz, A. (1968). *Zonas de vida de Venezuela*. Ministerio de Agricultura y Cría. [CONFIRMAR DADO]

Funk, C., et al. (2015). The climate hazards infrared precipitation with stations, a new environmental record for monitoring extremes. *Scientific Data*, 2, 150066. https://doi.org/10.1038/sdata.2015.66

Gorelick, N., et al. (2017). Google Earth Engine: planetary-scale geospatial analysis for everyone. *Remote Sensing of Environment*, 202, 18-27. https://doi.org/10.1016/j.rse.2017.06.031

Hamed, K. H., & Rao, A. R. (1998). A modified Mann-Kendall trend test for autocorrelated data. *Journal of Hydrology*, 204, 182-196. https://doi.org/10.1016/S0022-1694(97)00125-X

Harris, I., Osborn, T. J., Jones, P., & Lister, D. (2020). Version 4 of the CRU TS monthly high-resolution gridded multivariate climate dataset. *Scientific Data*, 7, 109. https://doi.org/10.1038/s41597-020-0453-3

Hijmans, R. J., et al. (2005). Very high resolution interpolated climate surfaces for global land areas. *International Journal of Climatology*, 25, 1965-1978. https://doi.org/10.1002/joc.1276

Holdridge, L. R. (1947). Determination of world plant formations from simple climatic data. *Science*, 105, 367-368. https://doi.org/10.1126/science.105.2727.367

Holdridge, L. R. (1967). *Life zone ecology*. Tropical Science Center.

Holdridge, L. R., Grenke, W. C., Hatheway, W. H., Liang, T., & Tosi, J. A., Jr. (1971). *Forest environments in tropical life zones*. Pergamon Press.

Karger, D. N., et al. (2017). Climatologies at high resolution for the earth's land surface areas. *Scientific Data*, 4, 170122. https://doi.org/10.1038/sdata.2017.122

Khatun, K., Imbach, P., & Zamora, J. C. (2013). The implications of climate change impacts on conservation strategies for central America using the Holdridge Life Zone (HLZ) land classification. *iForest*, 6, 183-189. [INSERIR DOI; CONFIRMAR INICIAIS]

Leemans, R. (1990). *Possible change in natural vegetation patterns due to a global warming*. IIASA Working Paper WP-90-08. [CONFIRMAR DADO]

Lima, [CONFIRMAR AUTORES] (2022). Assessing life zone changes under climate change scenarios in Brazil. *Theoretical and Applied Climatology*, 150(3-4), 1687-1703. https://doi.org/10.1007/s00704-022-04133-1

Loarie, S. R., et al. (2009). The velocity of climate change. *Nature*, 462, 1052-1055. https://doi.org/10.1038/nature08649

Lugo, A. E., Brown, S. L., Dodson, R., Smith, T. S., & Shugart, H. H. (1999). The Holdridge life zones of the conterminous United States in relation to ecosystem mapping. *Journal of Biogeography*, 26, 1025-1038. https://doi.org/10.1046/j.1365-2699.1999.00329.x

Menne, M. J., Durre, I., Vose, R. S., Gleason, B. E., & Houston, T. G. (2012). An overview of the Global Historical Climatology Network-Daily database. *Journal of Atmospheric and Oceanic Technology*, 29, 897-910. https://doi.org/10.1175/JTECH-D-11-00103.1

Monserud, R. A., & Leemans, R. (1992). Comparing global vegetation maps with the Kappa statistic. *Ecological Modelling*, 62, 275-293. https://doi.org/10.1016/0304-3800(92)90003-W

Muñoz-Sabater, J., et al. (2021). ERA5-Land: a state-of-the-art global reanalysis dataset for land applications. *Earth System Science Data*, 13, 4349-4383. https://doi.org/10.5194/essd-13-4349-2021

Navarro, A., Lee, H., Martín, R., & Tapiador, F. J. (2024). [CONFIRMAR INICIAIS] Uncertainties in measuring precipitation hinders precise evaluation of loss of diversity in biomes and ecotones. *npj Climate and Atmospheric Science*, 7, 35. https://doi.org/10.1038/s41612-024-00581-w

Pettitt, A. N. (1979). A non-parametric approach to the change-point problem. *Applied Statistics*, 28, 126-135. https://doi.org/10.2307/2346729

Sen, P. K. (1968). Estimates of the regression coefficient based on Kendall's tau. *Journal of the American Statistical Association*, 63, 1379-1389. https://doi.org/10.1080/01621459.1968.10480934

Tosi, J. A., Jr. (1960). *Zonas de vida natural en el Perú*. IICA. [CONFIRMAR DADO]

Wilks, D. S. (2016). "The stippling shows statistically significant grid points": how research results are routinely overstated and overinterpreted, and what to do about it. *Bulletin of the American Meteorological Society*, 97, 2263-2273. https://doi.org/10.1175/BAMS-D-15-00267.1
