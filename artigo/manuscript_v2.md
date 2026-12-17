# Thermal or hydric? Partitioning the observed change in Holdridge life-zone climates of continental Latin America

**Authors** Fabrício Correia de Oliveira [INSERIR COAUTORES E AFILIAÇÕES]

**Target journal** Global Ecology and Biogeography (Research Article)

**Running title** Holdridge life-zone climates of Latin America

---

## Abstract

**Aim** To ask which part of the observed change in Holdridge life-zone climate is thermal and which is hydric, how much of it exceeds data uncertainty and early twentieth-century variability, and what it implies for the national life-zone maps and the ecological zones used in greenhouse-gas inventories, using continental Latin America and a 1 km map of the full classification as the test case.

**Location** Mexico, Central America and continental South America (20.3 million km², 21 countries and territories).

**Time period** 1901 to 2024 (map normal 1991-2020).

**Major taxa studied** Not applicable (bioclimatic classification).

**Methods** CHELSA V2.1 monthly normals at 30 arc-seconds were classified into life zone, latitudinal region and altitudinal belt, with frost calibrated on 1,897 stations. The 1961-1990 normal was built by the delta method. Change was attributed to temperature and precipitation at 10,000 design-weighted points, rebuilt with four climate products, and compared with moving 30-year normals of a single product, which were also compared with the national maps and reclassified into FAO and IPCC zones.

**Results** The map agreed in quantity with the national life-zone maps at 63% to 82% of zone area, above all null references. Between 1961-1990 and 1991-2020, 11.8% of the area changed life-zone climate. Temperature alone explained 49% of the change and precipitation alone 43%. Three products without shared rain gauges reproduced about half of the change (≈6% of the area). In CRU TS, the change from 1961-1990 to 1991-2020 (12.5%) exceeded every earlier 30-year difference (6.4% to 8.7%), and its warmer part (5.5%) exceeded both that spread (≤2.4%) and the difference between products. Andean belt limits rose 50 to 70 m. Agreement with the national maps of Brazil, Argentina and Colombia changed across 30-year windows as a uniform temperature shift of the same size would change it, so it could not date the maps. The Brazilian map matched best a climate at least 1.5 °C cooler than the present map, cooler than any window since 1901. Between the two normals, 9.4% of the area changed FAO level I Holdridge zone and 7.1% changed IPCC climate zone, of which only 1.5% by temperature group. Three products reproduced 77% of the thermal and 31% of the hydric IPCC change.

**Main conclusions** The part of the observed change in Holdridge life-zone climate that exceeds data uncertainty is thermal. The hydric part is as large in area but is of the order of the disagreement between precipitation products, and the classes describe climate, which vegetation may follow with a lag or not at all. Maps used to stratify inventory factors should be recomputed from current normals and published with layers that separate the two signals, and the disagreement of the national maps with the present climate is mostly one of method, not of age.

**Keywords** bioclimatic classification; climate change; CHELSA; detection; life zones; mountain belts; precipitation uncertainty

---

## 1 Introduction

Climate classifications compress temperature and precipitation into classes that stand for broad vegetation types, and their change over time is read as a change in the conditions those types require. Between 1961-1990 and 1991-2020, 12.4% of the global land surface changed Köppen-Geiger class in ERA5-Land (Romero & Martin, 2026), and about 5% changed main class between 1901-1930 and 1991-2020 (Beck et al., 2023). For the Holdridge life zones, 18.3% of the land changed zone between 1901-1920 and 1979-2013 (Elsen et al., 2022). These figures mix two kinds of change. Temperature has a strong and spatially coherent trend, whereas precipitation trends are weak relative to their variability and differ between products (Hawkins et al., 2020; Navarro et al., 2024). A class change driven by temperature therefore carries a different weight of evidence from one driven by precipitation, and the global estimates do not separate them.

The Holdridge system makes this separation explicit. A zone is a cell of a diagram with logarithmic axes of biotemperature, annual precipitation and the ratio of potential evapotranspiration to precipitation (Holdridge, 1947, 1967), and the thermal axis is subdivided into latitudinal regions and altitudinal belts, separated by frost (Lugo et al., 1999). Because potential evapotranspiration is proportional to biotemperature, warming also moves a site towards drier provinces without any change in rainfall. A change of class can thus be attributed to temperature, precipitation or their combination, and the rise of a belt limit expressed in metres. A change of class is a change of climate. Vegetation may follow it with a lag, or not at all where fire, soils or land use control it.

Latin America is a natural test case. The system was formulated there, and national maps of the full classification were drawn for Peru (Tosi, 1960), Colombia (Espinal & Montenegro, 1963), Venezuela (Ewel & Madriz, 1968), Guatemala (De la Cruz, 1982), Ecuador (Cañadas, 1983), Costa Rica (Bolaños & Watson, 1993), Brazil (Tres et al., 2020) and Argentina (Derguy et al., 2019). These maps give an independent reference for a gridded classification made with the same rules. Gridded work used the 38 hexagons without belts at 0.5° or coarser (Leemans, 1990; Monserud & Leemans, 1992) or, globally at 1 km, hexagons without regions and belts (Elsen et al., 2022), and regional studies projected simplified versions of the system (Khatun et al., 2013; Birkel et al., 2022; Derguy et al., 2022; de Lima et al., 2022). Most national maps were drawn from climate data of the mid-twentieth century, some with later editions (Peru: INRENA, 1995). The Brazilian and Argentine maps used data up to 1990 and 2000, and the Argentine map was described by its authors as a tool that "should be reevaluated periodically" (Derguy et al., 2019).

Three general questions were asked, with continental Latin America as the case. (Q1) Which part of the observed change in Holdridge class between 1961-1990 and 1991-2020 is thermal and which is hydric, once the effect of warming on potential evapotranspiration is counted as thermal? (Q2) How much of that change survives the differences between climate products, and does it exceed the change between 30-year windows of the early twentieth century in the same product? (Q3) How far has the climate moved from that of the national maps and from the zones used to stratify greenhouse-gas inventories? The Intergovernmental Panel on Climate Change (IPCC) stratifies default (Tier 1) emission and stock change factors of agriculture, forestry and other land use by climate zones and by the global ecological zones of the Food and Agriculture Organization (FAO), a static dataset compiled from different national sources (IPCC, 2019; Audebert et al., 2024), and an aggregation of the Holdridge zones has been proposed to replace it (Audebert et al., 2024). This study aimed to answer these questions with a 1 km map of the full classification, checked against stations, the national maps and vegetation structure, and to describe how the observed warming translates into the elevation of the belt limits over real relief.

---

## 2 Material and methods

### 2.1 Study area and units

The domain covers Mexico, Central America and continental South America with French Guiana, from 33.3° N to 57° S and from 118° W to 34° W (20.3 million km², 21 countries and territories; Figure 1). Oceanic islands and the Antilles were excluded. Country and first-level boundaries came from GADM 4.1 and were rasterized on the CHELSA grid (370 units). Areas were computed from the exact area of each geographic pixel on the authalic sphere.

### 2.2 Climate data

The map used the CHELSA V2.1 monthly normals of mean temperature and precipitation for 1991-2020 at 30 arc-seconds (Karger et al., 2017), with the Copernicus GLO-90 digital elevation model resampled to the same grid. Frost used daily minimum temperature statistics of ERA5-Land for 1991-2020 (Muñoz-Sabater et al., 2021). Anomalies for the 1961-1990 normal and the moving normals came from TerraClimate (Abatzoglou et al., 2018), CRU TS 4.08 (Harris et al., 2020), ERA5-Land and GPCC Full Data Monthly v2022 (Schneider et al., 2022). TerraClimate builds its anomalies from CRU TS. ERA5-Land does not assimilate station precipitation, and GPCC is a gauge analysis independent of CRU TS. CHIRPS (Funk et al., 2015) and WorldClim 1.4 (Hijmans et al., 2005) entered only the comparison of products (Appendix S3). Station data came from GHCN-Daily (Menne et al., 2012), GSOD, INMET (Brazil), the Servicio Meteorológico Nacional (Argentina) and WMO climate normals.

### 2.3 Holdridge classification

The classification followed Holdridge (1967) and Lugo et al. (1999) as implemented in the agrometeorologiapy library, version 1.6.0 [INSERIR DOI DA BIBLIOTECA], with the hexagons delimited by the bands of the diagram. Mean annual biotemperature was computed from the monthly mean temperature *T*ₘ (eq. 1):

BT = (1/12) Σₘ T′ₘ, with T′ₘ = Tₘ − 0.03 |φ| (Tₘ − 24)² if Tₘ > 24 °C, and T′ₘ = 0 if T′ₘ < 0 or T′ₘ > 30 °C (eq. 1)

where BT is the biotemperature (°C), Tₘ the mean temperature of month m (°C) and φ the latitude (degrees). The correction above 24 °C follows Holdridge (1967). Potential evapotranspiration (PET) and its ratio to precipitation were (eq. 2 and eq. 3):

PET = 58.93 BT (eq. 2)

R = PET / P (eq. 3)

where PET is the annual potential evapotranspiration (mm), P the annual precipitation (mm) and R the potential evapotranspiration ratio (dimensionless). Each pixel was assigned to the hexagon whose bands of log₂ P and log₂ R contain it, with the transition rule of the library for points near a vertex. In the diagram, each hexagon is the intersection of the bands of biotemperature, P and R, each one doubling wide, and the triangles left between three hexagons are transitional (Figure 2a).

The latitudinal region was taken from the biotemperature reduced to sea level (6 °C km⁻¹) and the altitudinal belt from the difference between site and sea-level biotemperature. The warm temperate and subtropical regions, and the lower montane and premontane belts, were separated by frost. Lugo et al. (1999) give no numerical threshold. 0.5 frost days per year, frost in at least one year in two, is an operational choice of this study. The alternative of Holdridge (1967), the critical temperature line, was mapped as a variant and compared with all national maps (section 2.6). A zone combines hexagon, region and belt. The thermal class at the site is the region in the basal belt and the belt elsewhere, and the humidity province is the class of R of the hexagon. Figure 2b gives the order of these steps for one pixel.

Monthly frost days were modelled as the probability that the daily minimum temperature falls below 0 °C, from the CHELSA minimum temperature and the daily variability of ERA5-Land, with a bias term calibrated on frost-day observations at 1,897 stations. In leave-one-out cross-validation the frost class was correct at 89.7% of the stations (majority class 57.1%; κ 0.79; Appendix S1).

### 2.4 Normal 1961-1990, moving normals and trends

The 1961-1990 normal was built by the delta method. Monthly anomalies of TerraClimate for 1961-1990 relative to 1991-2020 were averaged on a 0.1° grid and added to the CHELSA normal, bilinearly interpolated, additively for temperature and as a ratio for precipitation (eq. 4):

P₆₁ = P₉₁ × clip((P̄ₜc,₆₁ + 10)/(P̄ₜc,₉₁ + 10), 0.25, 4) (eq. 4)

where P₆₁ and P₉₁ are the monthly precipitation of the two normals at 1 km (mm), P̄ₜc are the TerraClimate monthly normals of each period (mm) and the 10 mm floor limits the ratio in dry months. Minimum temperature was shifted by its own TerraClimate anomaly in the same way as the mean. The floor and the clip were tested (Appendix S1).

Moving 30-year normals were computed at the points of section 2.5 separately for each product, relative to its own 1991-2020 normal: CRU TS for windows ending from 1930 to 2023 and TerraClimate for windows ending from 1987 to 2024. For each window, the share of area in another class than the product's own 1961-1990 window was computed. The difference between the two products in the same window gave a noise floor of the method, and the variability before the recent warming was expressed as the spread of the change between CRU TS windows 30 years apart, for all pairs ending up to 1990. Time of emergence (Hawkins & Sutton, 2012) was the first window end after which the class stayed outside the set of classes of the windows ending from 1960 to 1990.

Trends from 1981 to 2024 of thermal biotemperature (eq. 1 without the correction above 24 °C), log₂ P and log₂ R were computed from TerraClimate and ERA5-Land at 0.1°, with the Mann-Kendall test corrected for serial correlation (Hamed & Rao, 1998), Sen slopes (Sen, 1968), false discovery rate control at q = 0.10 (Benjamini & Hochberg, 1995; Wilks, 2016) and the Pettitt test (Pettitt, 1979) on the detrended domain mean (Appendix S1).

### 2.5 Analyses of change

Change between the two normals was classified per pixel into exclusive categories: warmer or colder when the thermal class at the site changed; otherwise drier or wetter when the humidity province changed; otherwise an exchange of region and belt labels, when the zone changed but neither the thermal class nor the province did. An exchange occurs where a site crosses a region limit and the belt is renamed at the same biotemperature, for example from subtropical basal to tropical premontane. For exchanges, the distance of the sea-level biotemperature to the crossed limit was recorded. Intensity analysis is in Appendix S4 (Aldwaik & Pontius, 2012).

The attribution and product analyses used 10,000 points drawn by zone with one point per zone in each cell of 10 × 10 pixels. Because this design over-represents small zones and zone edges, each point was weighted by the area it represents within its cell (a ratio estimator; Appendix S1), and shares are reported with 95% bootstrap intervals. The weighted changed share was 10.9%, against 11.8% on the map. Country shares are given only for countries with at least 100 points.

Attribution reclassified each point with the temperature of 1961-1990 and the precipitation of 1991-2020, and vice versa. The change was temperature only, precipitation only, both, or only the combination. Because potential evapotranspiration follows biotemperature, drying by warming falls in the temperature component.

To separate signal from data uncertainty, the 1961-1990 normal was rebuilt at the points with the anomalies of TerraClimate, CRU TS, ERA5-Land and GPCC (GPCC for precipitation, combined with the CRU TS temperature anomaly). Consistency was reported for each pair of products and for the three products without shared station precipitation (TerraClimate, ERA5-Land and GPCC), as the share of the TerraClimate change reproduced in the same direction of both axes.

The 1961-1990 map is the 1991-2020 map shifted by the TerraClimate anomaly, so the rise of the belt limits follows from the anomaly and the lapse rate by construction. It was measured to show how the anomaly translates into belt limits over real relief, not as an independent detection. The elevation of each limit between adjacent belts was estimated in blocks of 0.5° × 1° as the elevation that minimizes the pixels of the lower belt above it and of the upper belt below it (blocks with at least 20 pixels of each belt in both periods), and summarized by mountain system as the median over blocks. The expected rise was the mean temperature anomaly of each product over the montane points divided by 6 °C km⁻¹. Climate velocity of thermal biotemperature (Loarie et al., 2009) is in Appendix S4.

The share of the map and of the change that falls in savanna and grassland biomes (RESOLVE biomes 7 to 10; Dinerstein et al., 2017) was computed at 1 km, and the present land cover of the largest transition was sampled at 4,000 random pixels in ESA WorldCover 2021 (Zanaga et al., 2022).

### 2.6 Validation and uncertainty

Validation addressed the inputs, the national maps and vegetation structure. The Earth Engine port and the reclassification with other products are in Appendices S2 and S3.

(V1) Inputs. CHELSA temperature and precipitation were compared with station normals (3,020 and 3,459 stations), and monthly biotemperature with the hourly biotemperature of 2,731 stations reconstructed from daily extremes.

(V2) National maps. Areas per thermal class at the site, humidity province and zone were compared with the published areas of the national maps of Colombia (Espinal & Montenegro, 1963, areas in González M., 1965), Costa Rica (Bolaños & Watson, 1993, areas in Alpízar Vaglio, 2014), Guatemala (De la Cruz, 1982, areas in Melgar, 2003), Brazil (Tres et al., 2020) and Argentina (Derguy et al., 2019). The Brazilian map classifies municipalities with the climate of Alvares et al. (2013), mostly from stations of 1950 to 1990. Legends were harmonized to the thermal class at the site and the humidity province (Table S1). Agreement was the quantity agreement Σ min(pᵢ, qᵢ) of the two area distributions, which measures quantity and not location (Pontius & Millones, 2011). As references, the same measure was computed for three null maps (the continental distribution of the present map, all area in the dominant national class, and a uniform distribution over the national classes), and for the 1961-1990 map and the variants of section 2.7. No digital version of the national maps was available, so agreement in location could not be measured.

(V3) Vegetation structure. At 15,157 points with low human modification, tree cover, aboveground biomass (ESA Climate Change Initiative, CCI, and the Global Ecosystem Dynamics Investigation, GEDI), canopy height and net primary production were compared among zones. To test whether the zones add information beyond their inputs, the points were also partitioned by Köppen-Geiger classes from the same CHELSA normals (rules of Alvares et al., 2013), by quantile classes of biotemperature and precipitation with about as many classes as zones, by the hexagon alone, and by RESOLVE ecoregions and biomes. Each partition was scored by the cross-validated R² of the ranks of each variable predicted by the class mean, with 5 spatial folds of 2° blocks repeated 10 times.

(V4) Uncertainty. The V1 residuals were modelled with robust variograms (Cressie & Hawkins, 1980; temperature range 129 km, precipitation nearly uncorrelated) and propagated with Gaussian random fields in 1,000 realizations at the points and 100 over the map at about 4 km, with P multiplied by exp(ε − σ²/2) to preserve mean precipitation (Appendix S1). Interannual stability was the share of years from 1991 to 2020 in which the class rebuilt with the TerraClimate anomaly of the year matched the class of the normal.

### 2.7 Sensitivity

The main map was compared with variants: temperature ±0.5 °C, precipitation ±10%, Penman-Monteith PET from CHELSA instead of eq. 2, the critical temperature line instead of frost, frost thresholds of 0.1 and 1 day per year, hourly biotemperature and the hexagon assigned by the nearest centroid (Table S2).

All processing was done in Python and Google Earth Engine (Gorelick et al., 2017). Code, data, the interactive map and an Earth Engine application are available (see Data availability).

### 2.8 Interactive map and atlas

The maps and summaries were also built into a static website, in Spanish, Portuguese and English, that runs entirely in the browser and is served from the code repository through GitHub Pages (https://fcoliveira-utfpr.github.io/holdridge_latam/), so it needs no server and is rebuilt with each update of the repository. For display, the 1 km maps were reduced to about 3 km by the modal class and reprojected to Web Mercator as transparent images, one per layer, drawn with the Leaflet library over Esri and OpenStreetMap basemaps. To let a click return the exact zone, where the display palette gives the same colour to zones with the same thermal class and humidity province, two additional images not shown on the map carry the zone code of each period in their colour channels. For each country, each of the 370 first-level units and the whole domain, the 1 km grid was summarized in one pass: the area of each zone in both normals, the majority zone, the changed share by kind of change (as in Section 2.5), the area-weighted means of biotemperature, thermal biotemperature, precipitation, PET and PET ratio, and the elevation range. Coarser grids gave the monthly CHELSA temperature and precipitation for a climate diagram and the Monte Carlo probability of keeping the zone (about 4 km), and the trends of Section 2.4 (0.1°). The summaries are stored as small tables in the repository and read by the page. A single legend file gives the colours and the zone names in the three languages to the website, the atlas figures and the Earth Engine application.

### 2.9 Age of the national maps and inventory zones

The data of two national maps have a known period. The Brazilian map classifies municipalities with station normals of 1950 to 1990 (Alvares et al., 2013; Tres et al., 2020). The Argentine map takes precipitation from isohyets of 1921 to 1961 and temperature from a model fitted to 1986 to 2000 (Derguy et al., 2019), so its two axes have different ages. At the points of Section 2.5, each moving 30-year window of CRU TS (Section 2.4) was classified, and the national area shares were compared with the window shares by the quantity agreement of V2. Points were post-stratified inside each country by the zone of the 1991-2020 map (906 points in Brazil, 2,964 in Argentina and 452 in Colombia), and 95% intervals came from 300 bootstrap resamples. Each window was classified three times: with its temperature and precipitation, with its temperature only and with its precipitation only. In Argentina, the region and belt were also classified with the critical temperature line, as in Derguy et al. (2019). Quantity agreement is not additive in a bias: if the present map is warmer than a national map, any warmer climate lowers agreement and any cooler one raises it, whatever the age of the map. To separate the two, the 1991-2020 points were also classified with uniform temperature offsets of −1.5 to +0.5 °C (frost days interpolated as for the windows), and the agreement of each window was compared with that of the offset equal to the window's mean CRU TS temperature anomaly over the country's points. A window curve that departs from the offset curve, for example by peaking within the data period of the map, would carry information on its age. One that follows it carries only the mean temperature. The precipitation-only series keeps the temperature of 1991-2020, so its humidity provinces carry the warm bias of biotemperature through PET (eq. 2) but no change of it.

For inventories, the change between 1961-1990 and 1991-2020 was computed for the three levels of the Holdridge ecological zones of Audebert et al. (2024): level III is the full classification, level II represents each altitudinal belt by its latitudinal equivalent (the 38 hexagons), and level I joins the hexagons of each latitudinal row into rain and wet forest, moist forest, dry forest, shrubland and desert (27 classes; aggregation in the code of Audebert et al., 2024, repository phil-aud/ecological-zoning; Appendix S4). These zones are a proposal. The global ecological zones now used by FAO are not Holdridge zones. A level I change was thermal if the latitudinal row changed. The IPCC climate zones were computed at the points with the decision tree of the 2019 Refinement (IPCC, 2019, Fig. 3A.5.2, with its corrigendum): tropical if the mean annual temperature exceeds 18 °C with at most 7 frost days per year, then montane above 1,000 m, wet, moist or dry at 2,000 and 1,000 mm of annual precipitation; warm temperate above 10 °C and cool temperate above 0 °C, moist where precipitation exceeds PET; boreal or polar below. PET was the CHELSA Penman-Monteith PET of 1991-2020 scaled in 1961-1990 by the ratio of Holdridge PET (eq. 2). Holdridge PET alone was the alternative. A change was thermal if the temperature group changed (tropical, warm temperate, cool temperate, boreal, polar). As for the life zones, the 1961-1990 IPCC zone was rebuilt with the anomalies of TerraClimate, CRU TS, ERA5-Land and GPCC, and the share of the TerraClimate change that the three products without shared gauges reproduce with the same 1961-1990 zone was computed. This applies the IPCC rules to CHELSA at 1 km. The default IPCC map, made from CRU TS 1985-2015 at coarse resolution (IPCC, 2019), was not reproduced.

---

## 3 Results and discussion

### 3.1 Life-zone climates of Latin America in 1991-2020

The map contains 92 full zones (Figure 1). Tropical moist forest covers 31.1% of the area and tropical dry forest 16.0%, followed by warm temperate dry forest (6.5%), warm temperate moist forest (6.1%) and tropical premontane moist forest (5.1%). The tropical region occupies 70.1% of the area, the warm temperate region 20.9%, the subtropical region 5.8% and the cool temperate and boreal regions 3.2%. The basal belt covers 78.8%, the premontane belt 9.9% and the belts from lower montane to nival 11.3% together, almost all in the Andes, the Mexican highlands and the Central American cordilleras (Figure 3). By humidity province, humid (48.4%) and subhumid (28.4%) dominate (Figure 2a), and the arid to perarid provinces cover 3.4%, mainly on the Pacific coast of Peru and Chile and in northwestern Mexico.

The names of the zones are the names of the system and describe climate, not the present vegetation. A third of the domain (33.3%, 6.8 million km²) lies in the tropical and temperate savanna, grassland and shrubland biomes of RESOLVE (biomes 7 to 10), and 27.0% of the domain is a zone named "forest" inside those biomes, in the Cerrado, the Chaco, the Llanos and the Pampas. In these biomes fire, soils and herbivory keep open vegetation under climates that the diagram assigns to forest (Parr et al., 2014). The forest names should therefore not be read as a target vegetation for restoration in these biomes (Veldman et al., 2015).

Frost was decisive in the Southern Cone and in Mexico. Replacing it by the critical temperature line changes the zone of 18% of the domain, including 91% of Uruguay, 58% of Argentina and 50% of Mexico, where the subtropical region becomes warm temperate (Table S2). Lugo et al. (1999) described this ambiguity of the subtropical and warm temperate regions. Its practical weight is concentrated where frost is rare and irregular, as in Paraguay, where a threshold of 0.1 instead of 0.5 frost days per year changes 49% of the area. Both variants are published.

### 3.2 Validation

CHELSA reproduced the station temperature normals with a mean error of +0.21 °C, a mean absolute error of 1.0 °C and a Willmott index of 0.97, and precipitation with a median bias of +3.9%, which rises to +36% above 3,000 m (V1). The biotemperature from monthly normals exceeded the hourly biotemperature of the stations by 0.40 °C on average and by 0.77 °C in the class above 24 °C, because hours above 30 °C are hidden in months whose mean is below 30 °C. The hourly variant changes only 2.2% of the map (Table S2), so the monthly formulation was kept.

Quantity agreement of zone with the national life-zone maps was 80% in Colombia, 82% in Costa Rica, 76% in Brazil and 63% in Guatemala (V2; Figure 4), against at most 63%, 56%, 63% and 54% for the best null map in each country. Agreement of thermal class was 97%, 85%, 77% and 96%, and of humidity province 82%, 95%, 85% and 73%. The map exceeded every null reference except two: in Colombia the continental distribution matched the national humidity provinces slightly better (84% against 82%), and in Argentina a uniform distribution matched the regions better (61% against 60%). In Argentina the difference is the frost rule. With the critical temperature line, as in Derguy et al. (2019), agreement of region rose from 60% to 74% and of belt from 79% to 91%, while humidity was unchanged. In Brazil, Colombia, Costa Rica and Guatemala, the two rules gave the same thermal and humidity agreement within one point. The frost rule was kept because it follows Lugo et al. (1999) and agrees equally with four of the five maps, and the critical-line map is published as an alternative for the Southern Cone.

The present map is warmer than the national maps (tropical basal area 58% against 43% in Costa Rica, 78% against 55% in Brazil). The 1961-1990 map agreed better (Brazil zone 80%), but so did a map cooled uniformly by 0.5 °C, so two normals cannot separate the age of the national data from the warm bias of monthly biotemperature (Section 3.6). These comparisons test quantity only, and the Andean countries could not be compared.

In vegetation structure, the zones predicted the ranks of tree cover, canopy height and net primary production at natural sites better than any other partition (cross-validated R² 0.78, 0.62 and 0.65), and ecoregions predicted biomass slightly better (ESA CCI 0.75 against 0.72; GEDI 0.37 against 0.35; V3; Figure 4). Köppen-Geiger classes from the same normals were the weakest partition for every variable (R² 0.20 to 0.56). Quantile classes of biotemperature and precipitation came within 0.01 to 0.04 of the zones with more classes (81 to 99 against 72 to 81), and the hexagon alone lost 0.03 to 0.10. The zones thus add little information beyond their two inputs, as expected of a climate classification, but the region and belt add information to the hexagon, and the logarithmic limits of the diagram organize the inputs at least as efficiently as quantiles.

Under the propagated station error, the probability that a pixel keeps its zone was 0.64 on average, and 19.7% of the area had a probability below 0.5. At the weighted points, the probability was 0.95 for region, 0.90 for belt, 0.89 for thermal class and 0.72 for humidity province (V4; Figure 4). Lines of low probability over the Chaco and southern Brazil follow humidity and region limits that cross smooth climatic gradients (Figure S1; area shifts in Appendix S4). A point stayed in the class of its normal in 80% of the years from 1991 to 2020, and 42% of the area stayed in at least 90% of the years. These layers are published with the map.

### 3.3 Change between 1961-1990 and 1991-2020

Between the two normals, 11.8% of the area changed life-zone climate (2.4 million km²; Figure 5). In exclusive categories, 4.6% became warmer, 0.1% colder, 3.4% drier and 2.7% wetter without a thermal change, and 1.1% exchanged region and belt labels at the same thermal class and province, 85% of it within 0.5 °C of the crossed region limit. Ecuador (18.9%) and Mexico (18.8%) changed most, followed by Guatemala (14.4%), Peru (13.7%), Chile (13.2%) and Brazil (12.6%). Uruguay changed in 0.1% of its area. The largest transitions were tropical dry forest to tropical moist forest (250,000 km², wetter), tropical premontane moist forest to tropical dry forest (215,000 km², warmer, as the premontane belt is replaced by the basal belt) and tropical dry to very dry forest (156,000 km², drier).

At the weighted points, temperature alone explained 49% of the change (95% interval 40% to 58%), precipitation alone 43% (35% to 51%), both 6% (4% to 9%) and only their combination 3% (1% to 4%) (Q1; Figure 6). The two components are of similar size within their uncertainty. Temperature dominated in Mexico (83%), Chile (75%) and Venezuela (61%), precipitation in Ecuador (86%), Colombia (68%), Bolivia (63%) and Brazil (56%), and Peru and Argentina were evenly split. The thermal component includes the drying caused by warming through PET: about 97% of the area moved towards higher biotemperature in the diagram, the basal belt tended to move warmer and wetter and the montane belts warmer and drier. When the 1981-2024 trends are extrapolated, the first limit crossed is the humidity limit in 75% of the area, against 8% for the thermal limit, because warming raises R continuously while the thermal limits are a doubling of biotemperature apart.

The largest transition, tropical dry to moist forest, needs care. A third of it (32%, 79,000 km²) lies in savanna biomes, and 31.5% of all the change does. In this transition, ESA WorldCover 2021 shows tree cover in 62% of the area, grassland in 23% and cropland in 10%, and inside the savanna biomes tree cover falls to 43%, with 30% grassland and 20% cropland. A wetter class there means a wetter climate, not a case for forest or tree planting in open ecosystems (Veldman et al., 2015).

The changed share is smaller than the 18.3% of the global land that changed Holdridge zone between 1901-1920 and 1979-2013 in Elsen et al. (2022), but the intervals differ (30 years between normals here, 60 to 80 years there), and their classes are hexagons without regions and belts, which are coarser on the thermal axis and finer nowhere. For Latin America, their changed share was [PENDENTE: recorte latino-americano de Elsen et al. (2022)]. The present share is close to the 12.4% of global land that changed Köppen-Geiger class between the same normals in ERA5-Land (Romero & Martin, 2026).

### 3.4 Data uncertainty and early-century variability

The changed share depended on the product used for the anomalies: 10.9% with TerraClimate, 12.3% with CRU TS, 13.2% with GPCC precipitation and CRU TS temperature and 14.4% with ERA5-Land, at the weighted points (Q2; Figure 6). The three products differed little in mean warming (−0.37 to −0.41 °C from 1991-2020 back to 1961-1990) and more in precipitation. TerraClimate and CRU TS agreed on 78% of the TerraClimate change, as expected from their shared stations. Pairs without shared stations agreed on 65% to 68%. TerraClimate, ERA5-Land and GPCC reproduced 51% of the TerraClimate change in the same direction of both axes, which is about 6.0% of the area, and all four products 47%. Consistency was highest where the change is thermal (77% in Mexico for TerraClimate, CRU TS and ERA5-Land) and lowest where it is hydric (39% in Colombia).

The moving normals of a single product place this change against earlier variability (Figure 7). In CRU TS alone, windows ending from 1930 to 1960 were in another class than 1961-1990 in 8.1% to 8.8% of the area, mainly drier (4.1% to 5.0%), with at most 0.5% warmer. The change from 1961-1990 to 1991-2020 was 12.5% (10.5% to 14.6%) in CRU TS and 10.8% (9.3% to 12.8%) in TerraClimate, with 5.5% and 4.3% warmer. The comparison over equal intervals is the clearest: every pair of CRU TS windows 30 years apart that ends by 1990 differed in 6.4% to 8.7% of the area, with 0.2% to 2.4% warmer, 0.9% to 3.6% drier and 1.7% to 5.4% wetter. From 1990 to 2020 the difference was 12.5%, with 5.5% warmer, 5.9% drier and 1.9% wetter.

The difference between products sets the scale against which these figures are read. In the same window, CRU TS and TerraClimate assigned different classes to 6.5% of the area in windows ending from 1987 to 1990, of which 2.0% was thermal and 4.9% humidity (Figure 7b), and to 4.3% and 2.2% in windows ending in 2000 and 2010. The warmer change of 1990 to 2020 is more than twice the early spread and the thermal difference between products. The drier change exceeds the early spread by about two points but is of the same order as the humidity difference between products, and the wetter change stays inside the early range. Joining CRU TS before 1958 to TerraClimate afterwards would inflate the early change to 12.4% through the change of product (Figure 7a, dotted). The early windows rest on few stations in Ecuador, Costa Rica and parts of Peru and Colombia, where CRU TS relaxes towards its climatology.

Trends from 1981 to 2024 point in the same direction (Figure 8). Thermal biotemperature increased by 0.20 °C per decade in TerraClimate and 0.24 °C per decade in ERA5-Land, significantly in 88% and 95% of the area after false discovery rate control, with no significant decrease. Significant drying covered 12% of the area in TerraClimate and 44% in ERA5-Land: the products agree on the thermal trend everywhere and disagree on the extent of drying. After detrending, no change point remained in either product (p ≥ 0.31), so the series show a trend and not a step (Appendix S4).

The time of emergence gives the same picture at the points. By 2024, 17.3% of the area had left its 1961-1990 class at least once, and in 6.5% the class had emerged from the envelope of 1960 to 1990 (median year 2018), with the highest shares in Mexico (16%), Chile (13%) and Ecuador (12%).

### 3.5 Belt limits over real relief

In the Andes, the limits between adjacent belts rose by a median of 50 to 70 m between the two normals (basal to premontane 60 m, interquartile range 10 to 90 m; premontane to lower montane 70 m; lower montane to montane 62.5 m; montane to subalpine 55 m; subalpine to alpine and alpine to nival 50 m), with 77% to 93% of the blocks rising and 1% to 13% falling (Figure 9). Each limit rests on 175 to 408 blocks (Appendix S4). In Mexico and Central America, the basal to premontane and premontane to lower montane limits rose 95 and 87.5 m and the lower montane to montane limit 117.5 m. These rises are what the warming implies: the mean anomaly over the montane points divided by 6 °C km⁻¹ gives 46 to 72 m in the Andes and 92 to 130 m in Mexico and Central America across CRU TS, TerraClimate and ERA5-Land. Mexico rises more because its warming between the normals is larger in the anomaly field (0.69 °C in TerraClimate against 0.33 °C in the Andes). Since the 1961-1990 map is the present map shifted by that anomaly, the agreement is a check of the method over real relief and not an independent detection.

A rise of about 60 m between normals centred 30 years apart is about 2 m per year. Andean tree communities have moved upslope at 2.5 to 3.5 m per year in Peru (Feeley et al., 2011) and have thermophilized across the Andes (Duque et al., 2015; Fadrique et al., 2018), whereas the timberline of the eastern Andes of Peru moved by only 0.05 to 0.24 m per year over four decades (Lutz et al., 2013), held by the grassland above it (Rehm & Feeley, 2015), and many Andean species are not tracking warming (Farfán-Ríos et al., 2025). The belt limits are thus moving at about the pace of the faster tree communities and an order of magnitude faster than the timberline (and than the global median of 11 m per decade for species; Chen et al., 2011), so the vegetation of the upper belts is increasingly out of step with its climate.

The climate velocity of thermal biotemperature was an order of magnitude higher in the lowlands (8.7 km per decade) than in the montane belts (0.5 to 1.3 km per decade; Figure 9c; Appendix S4).

### 3.6 Can the windows date the national maps?

In Brazil, agreement with the national map was stable for windows ending from 1935 to 1990, 84% to 85% for the thermal class and 83% to 84% for the zone, and fell after 1990 to 77% and 76% for 1991-2020 (Figure 10a). In Argentina, the region and belt (temperature only, critical line) agreed at about 78% and 95% for windows ending up to 1970 and at 75% and 93% from 2000 onwards, a difference within the bootstrap interval (71% to 80% for the region in 1991-2020; Figure 10b), and in Colombia zone agreement rose from 72% to 80% after 2000. These curves do not date the maps. A uniform temperature offset equal to each window's mean anomaly reproduced the window curves within 0.3 to 1.3 points (root mean square; at most 1.7 points in Brazil, 2.4 in Argentina and 3.9 in the Colombian thermal class; dotted in Figure 10a,b), so the windows carry no information beyond their mean temperature, and before 1990 that temperature barely changed (the Brazilian windows were 0.7 to 0.8 °C cooler than 1991-2020). The offset curves place the national maps. Brazilian agreement kept rising with cooling, to 90% for the zone (87% to 93%) and 96% for the thermal class at −1.5 °C, the end of the tested range: the national map matches a climate cooler than any 30-year window since 1901, which points to method rather than age, for instance the warm bias of monthly biotemperature (+0.40 °C, +0.77 °C above 24 °C; Section 3.2) and the classification of whole municipalities. The Argentine region and belt matched best at −0.9 and −1.1 °C, with gains of 2 to 3 points over the present map that lie within the bootstrap interval. The Colombian map matched best the present temperature and lost agreement with any cooling, so the rise after 2000 is the windows approaching it. Precipitation alone moved humidity agreement within 2 to 3 points with no clear maximum (Brazil 85% to 88%, Argentina 80% to 84%). The national maps are thus cooler than the present map in Brazil and Argentina, by more than the warming since their data, and not in Colombia. Their disagreement with the present map is mostly method and data, and its age cannot be read from quantity agreement. The Costa Rican map was also drawn partly by tracing vegetation where stations were scarce (Harris, 1973).

The same change affects the zones used for greenhouse-gas inventories, by an amount that depends on how they are drawn (Figure 10c). Between the two normals, 11.8% of the area changed Holdridge zone, 10.8% changed hexagon (level II) and 9.4% changed level I class, half of it (4.7%) by a change of latitudinal row. The IPCC climate zones changed in 7.1% of the area (5.0% to 9.0%; 6.9% with Holdridge PET), but only 1.5% by temperature group. 5.6% changed moisture class, mainly between tropical moist and tropical wet or dry, which the decision tree separates by fixed annual precipitation of 1,000 and 2,000 mm (Figure S2). The change depended on the product (7.1% with TerraClimate, 7.4% with CRU TS, 8.9% with ERA5-Land and 10.5% with GPCC precipitation), and TerraClimate, ERA5-Land and GPCC reproduced 41% of the TerraClimate change with the same 1961-1990 zone (2.9% of the area): 77% of the thermal part but only 31% of the hydric part. In CRU TS, IPCC zones changed in 2.8% to 5.8% of the area between windows 30 years apart ending by 1990, with at most 1.1% by temperature group, and in 7.4% (1.6%) from 1990 to 2020. By country, the change ranged from 1% in Ecuador to 10% to 12% in Bolivia and Venezuela, with intervals too wide to rank most countries (Figure 10c). It was most reproducible in Mexico, where it is mostly thermal (5.5% of 6.8%) and 82% was reproduced by the three products, and least in Colombia and Venezuela (0% to 10%). Holdridge level I, whose rows are set by biotemperature, carries more of the thermal change that products reproduce than the IPCC zones, whose tropical classes respond only to precipitation, the component that products agree on least (Section 3.4). The general point is that a zone scheme registers the reproducible part of climate change only through limits drawn in temperature. Fixed precipitation thresholds in the tropics register mostly the uncertain part.

### 3.7 Limitations and intended use

The Holdridge system uses annual values and does not represent seasonality, fire or soils, which is why it names savannas as forests. The PET of eq. 2 depends only on biotemperature. Penman-Monteith PET changes the zone in 19.1% of the area. Station density limits the CHELSA precipitation in the high Andes (+36% bias above 3,000 m) and the early CRU TS windows. Raising the precipitation floor of eq. 4 from 1 to 30 mm lowered the changed share from 11.8% to 9.8%, through the humidity axis. The national maps were compared by areas only, because their digital versions were not available, and the Andean countries are not validated against national maps. Only the Brazilian and Argentine maps have a known period of data. The classes are climatic: a change of class marks a change of the climate assigned to a life zone, which vegetation may follow with a delay of decades, or not at all.

The maps are intended for regional and national assessment of bioclimatic exposure, for planning with classes rather than pixels, and for teaching. Users should read the class map with the probability, consistency and stability layers, and treat changes of humidity province as uncertain where products disagree. The least validated regions are the high Andes, the Amazon away from rivers and the Gran Chaco.

Class-change statistics mix a thermal signal that products reproduce with an uncertain hydric one. For maps used to stratify inventory factors, this argues for zones recomputed from current normals and published with the layers that separate the two signals: the kind of change, the consistency between products and the probability of keeping the class. Default soil carbon factors and other Tier 1 parameters are keyed to the climate zones (IPCC, 2019), so a zone that changes alters the factors applied to land whose use did not change. A recomputed map should therefore enter an inventory as a change of stratification, with the whole time series recalculated, as the IPCC requires when the stratification changes (IPCC, 2019), or be used to flag the strata whose climate has left their zone, rather than to switch factors from one year to the next. Reclassification on the hydric axis is warranted only where products agree. The IPCC already allows country-specific climate classifications at Tiers 2 and 3 (IPCC, 2019), and the FAO proposal is built on a climate series that can be recomputed (Audebert et al., 2024). The users are inventory agencies and national mapping institutes. The smaller countries, with fewer than 100 points, have no IPCC estimate here, but the 1 km map gives the life-zone and FAO level I change for every country and first-level unit in the atlas.

### 3.8 An updatable map

The website (Section 2.8) is the means to keep the map current. It shows the zones of both normals, their axes, the kind of change, the trends, the probability of keeping the zone and the climate velocity. A click returns the zone of a pixel in both normals and its axes, and a country or first-level unit opens a summary (area, majority zone, mean climate, changed share by kind, trends, probability and a climate diagram) that can be downloaded as CSV, with the view kept in the page address for citation. Because the pages are rebuilt from the repository, a new normal or a new product enters the site with the next run of the processing chain, and the displayed layers (about 3 km) point to the 1 km rasters for analysis.

---

## 4 Conclusions

1. The full Holdridge classification of continental Latin America at 1 km contains 92 zones. Frost determines the extent of the subtropical region in the Southern Cone and Mexico, and forest zones of the system cover 27% of the domain inside savanna and grassland biomes.
2. The map agrees in quantity with the national life-zone maps at 63% to 82% of zone area, above null references, and predicts vegetation structure better than Köppen-Geiger classes. The mean probability of keeping the zone under station error is 0.64.
3. Between 1961-1990 and 1991-2020, 11.8% of the area changed life-zone climate. Temperature alone explains about half of the change and precipitation alone about two fifths. Three climate products without shared rain gauges reproduce about half of it (≈6% of the area).
4. The warmer change exceeds both the variability of 30-year windows before 1990 and the difference between products. The drier change exceeds the early variability but not the difference between products. The signal that exceeds data uncertainty is therefore thermal.
5. Belt limits rose 50 to 70 m in the Andes and about 90 to 120 m in Mexico and Central America, as implied by the observed warming, at about the pace of the faster Andean tree communities and faster than the timberline.
6. Agreement with the national maps changes across 30-year windows only as a uniform temperature shift would, so it cannot date them. The Brazilian and Argentine maps match a climate cooler than the present map by more than the warming since their data, which points to method rather than age. Between the two normals, 9.4% of the area changed the proposed FAO level I Holdridge zone and 7.1% changed IPCC climate zone, mostly through precipitation thresholds whose change products reproduce in only a third of cases. Inventory zones should be recomputed from current normals with a consistency layer and entered as a change of stratification, with the time series recalculated.

---

## Acknowledgements

[INSERIR] CAPES, Fundação Araucária and UTFPR.

## Data availability

The 1 km maps of 1961-1990 and 1991-2020, with the critical-temperature-line variant, the variables, the trends and the validation tables are available in the GitHub release of the repository https://github.com/fcoliveira-utfpr/holdridge_latam [INSERIR DOI ZENODO]. Uncertainty layers are released with them: the Monte Carlo probability of keeping the zone as a raster at about 4 km, and, at the 10,000 design-weighted points, the Monte Carlo probability, the interannual stability, the number of products that change the class and the flag of change consistent across TerraClimate, CRU TS and ERA5-Land (`uncertainty_points_latam.csv`). Consistency and stability need the class rebuilt for each product or year and were computed only at the points. An interactive map and atlas in Spanish, Portuguese and English, with summaries for each country and first-level unit, are at https://fcoliveira-utfpr.github.io/holdridge_latam/, and an Earth Engine application with the point series at [INSERIR URL DO APP].

## Conflict of interest

The authors declare no conflict of interest.

## Use of AI tools

During the preparation of this work the authors used Claude (Anthropic) to develop analysis code, draft and edit the text and check the references. After using this tool, the authors reviewed and edited the content as needed and take full responsibility for the content of the publication. [INSERIR: confirmar a declaração]

---

## Figures

1. Life-zone climates of continental Latin America, 1991-2020, with the thermal class by humidity province legend. Hatched: savanna, grassland and shrubland biomes (RESOLVE 7 to 10), 33.3% of the area, of which 27.0% is a zone named forest. Dark grey: nival (`figuras/manuscript/fig1_zones.png`).
2. The Holdridge classification. (a) Holdridge diagram. Each hexagon is the intersection of three bands one doubling wide: log₂ biotemperature (rows, named by latitudinal region and altitudinal belt), log₂ annual precipitation P (limits on the right) and log₂ of the potential evapotranspiration ratio R (humidity provinces, lower limit of R below). Frost (at least 0.5 frost days per year), or the critical temperature line of about 17 °C in the variant of Holdridge (1967), divides the warm temperate row into warm temperate or lower montane and subtropical or premontane. Numbers: share of the area of continental Latin America in 1991-2020 (%), with all the belts of a thermal class counted in its hexagon. The white triangles between hexagons are transitional and are assigned by the rule of the library. Colours as in Figure 1. (b) Steps of the classification of a pixel (eq. 1 to 3) (`figuras/manuscript/fig2_holdridge.png`).
3. The axes of the classification, 1991-2020: (a) latitudinal region, (b) altitudinal belt, (c) thermal class and (d) humidity province, with the share of the area of each class (`figuras/manuscript/fig2_axes.png`).
4. Validation. (a) Quantity agreement with the national life-zone maps (blue) and with three null maps (grey: continental distribution, dominant class, uniform). (b) Cross-validated R² of the ranks of five vegetation variables at natural sites, by partition. (c) Probability that a pixel keeps its zone under station error (100 realizations, about 4 km; dark grey: nival) (`figuras/manuscript/fig3_validation.png`).
5. (a) Exclusive kind of change between 1961-1990 and 1991-2020, with the region and belt label exchange; black dots: points whose change is reproduced in the same direction by TerraClimate, CRU TS and ERA5-Land. (b) Exclusive categories by country; ticks: share consistent across the three products (countries with at least 100 points) (`figuras/manuscript/fig4_change.png`).
6. (a) Attribution of the change to temperature and precipitation by country (design-weighted; hatched: fewer than 100 points; in brackets: number of points and changed share). (b) Share of the TerraClimate change reproduced in the same direction by other products, singly and jointly (*CRU TS shares stations with TerraClimate). (c) Changed share with each product (`figuras/manuscript/fig8_attribution_consistency.png`).
7. (a) Share of the area in another class than each product's own 1961-1990 window, for moving 30-year windows of CRU TS and TerraClimate (bands: 95% bootstrap intervals; dotted: the former splice of the two products). (b) Share of the area classified differently by CRU TS and TerraClimate in the same window. (c) CRU TS: range of the change between windows 30 years apart for all pairs ending by 1990 (bars) and from 1961-1990 to 1991-2020 (dots) (`figuras/manuscript/fig7_moving_normals.png`).
8. Sen slopes 1981-2024 of thermal biotemperature (a, b) and log₂ annual precipitation (c, d) in TerraClimate and ERA5-Land at 0.1°; hatched: not significant after false discovery rate control (Mann-Kendall test with the Hamed-Rao correction, Benjamini-Hochberg q = 0.10) (`figuras/manuscript/fig6_trends.png`).
9. Belt limits. Rise of each limit between adjacent belts per 0.5° × 1° block (grey), median and interquartile range (black) and rise expected from the mean warming of each product over a lapse rate of 6 °C km⁻¹ (dashed), in (a) the Andes and (b) Mexico and Central America (B basal, P premontane, LM lower montane, M montane, SA subalpine, A alpine, N nival). (c) Climate velocity of thermal biotemperature, 1981-2024 (`figuras/manuscript/fig5_belts.png`).
10. Age of the national maps and inventory zones. (a, b) Quantity agreement of the national maps of Brazil (Tres et al., 2020) and Argentina (Derguy et al., 2019) with the classes of moving 30-year windows of CRU TS, by axis; P only: precipitation of the window with 1991-2020 temperature; T only: the reverse; Argentine region and belt with the critical temperature line; bands: 95% bootstrap intervals; shaded: period of the map's data; dotted: agreement of the 1991-2020 points shifted uniformly by the window's mean temperature anomaly. The window ending in 2020 is the present map by construction. (c) Area that changed class between 1961-1990 and 1991-2020 in FAO level I (left, from the 1 km map, no interval) and in the IPCC climate zones (right, hatched, from the design-weighted points with 95% interval), split into thermal and hydric change; diamonds: IPCC change reproduced with the same 1961-1990 zone by TerraClimate, ERA5-Land and GPCC; countries with at least 100 points (`figuras/manuscript/fig9_map_age.png`).

Supporting Information: Figure S1. Probability of keeping the zone over the Chaco and southern Brazil (a), proximity of log₂ R to a humidity limit (b) and zones (c): the lines of low probability follow class limits (`figuras/manuscript/figS_mc_limits.png`). Figure S2. (a) FAO level I Holdridge ecological zones in 1991-2020 (Audebert et al., 2024). (b) Change of level I class between 1961-1990 and 1991-2020, by latitudinal row (thermal) or within it (hydric). (c) Change of IPCC climate zone at the 10,000 points (`figuras/manuscript/figS_fao_ipcc_maps.png`).

---

## References

Abatzoglou, J. T., Dobrowski, S. Z., Parks, S. A., & Hegewisch, K. C. (2018). TerraClimate, a high-resolution global dataset of monthly climate and climatic water balance from 1958-2015. *Scientific Data*, 5, 170191. https://doi.org/10.1038/sdata.2017.191

Aldwaik, S. Z., & Pontius, R. G., Jr. (2012). Intensity analysis to unify measurements of size and stationarity of land changes by interval, category, and transition. *Landscape and Urban Planning*, 106, 103-114. https://doi.org/10.1016/j.landurbplan.2012.02.010

Alpízar Vaglio, E. (2014). *Zonificación agroecológica del café (Coffea arabica) y el cacao (Theobroma cacao) en Costa Rica, mediante el sistema de zonas de vida* [Master's thesis, Instituto Tecnológico de Costa Rica]. https://repositoriotec.tec.ac.cr/handle/2238/3930

Alvares, C. A., Stape, J. L., Sentelhas, P. C., de Moraes Gonçalves, J. L., & Sparovek, G. (2013). Köppen's climate classification map for Brazil. *Meteorologische Zeitschrift*, 22, 711-728. https://doi.org/10.1127/0941-2948/2013/0507

Audebert, P., Milne, E., Schiettecatte, L.-S., Dionisio, D., Sinitambirivoutin, M., Pais, C., Proença, C., & Bernoux, M. (2024). Ecological zoning for climate policy and global change studies. *Nature Sustainability*, 7, 1294-1303. https://doi.org/10.1038/s41893-024-01416-5

Beck, H. E., McVicar, T. R., Vergopolan, N., Berg, A., Lutsko, N. J., Dufour, A., Zeng, Z., Jiang, X., van Dijk, A. I. J. M., & Miralles, D. G. (2023). High-resolution (1 km) Köppen-Geiger maps for 1901-2099 based on constrained CMIP6 projections. *Scientific Data*, 10, 724. https://doi.org/10.1038/s41597-023-02549-6

Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society Series B*, 57, 289-300. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x

Birkel, C., Dehaspe, J., Chavarría-Palma, A., Venegas-Cordero, N., Capell, R., & Durán-Quesada, A. M. (2022). Projected climate change impacts on tropical life zones in Costa Rica. *Progress in Physical Geography: Earth and Environment*, 46(2), 180-200. https://doi.org/10.1177/03091333211047046

Bolaños, R. A., & Watson, V. (1993). *Mapa ecológico de Costa Rica (zonas de vida), según el sistema de clasificación de zonas de vida del mundo de L. R. Holdridge* [Map, 1:200,000]. Centro Científico Tropical.

Cañadas Cruz, L. (1983). *El mapa bioclimático y ecológico del Ecuador*. MAG-PRONAREG.

Chen, I.-C., Hill, J. K., Ohlemüller, R., Roy, D. B., & Thomas, C. D. (2011). Rapid range shifts of species associated with high levels of climate warming. *Science*, 333, 1024-1026. https://doi.org/10.1126/science.1206432

Cressie, N., & Hawkins, D. M. (1980). Robust estimation of the variogram. *Mathematical Geology*, 12, 115-125. https://doi.org/10.1007/BF01035243

De la Cruz, J. R. (1982). *Clasificación de zonas de vida de Guatemala a nivel de reconocimiento*. Instituto Nacional Forestal (INAFOR).

de Lima, R. F., de Oliveira Aparecido, L. E., Lorençone, J. A., Lorençone, P. A., Torsoni, G. B., da Silva Cabral Moraes, J. R., & de Meneses, K. C. (2022). Assessing life zone changes under climate change scenarios in Brazil. *Theoretical and Applied Climatology*, 149(3-4), 1687-1703. https://doi.org/10.1007/s00704-022-04133-1

Derguy, M. R., Frangi, J. L., Drozd, A. A., Arturi, M. F., & Martinuzzi, S. (2019). *Holdridge life zone map: Republic of Argentina* (General Technical Report IITF-GTR-51). USDA Forest Service, International Institute of Tropical Forestry. https://data.fs.usda.gov/research/pubs/iitf/iitf_gtr_51.pdf

Derguy, M. R., Martinuzzi, S., & Arturi, M. (2022). Bioclimatic changes in ecoregions of southern South America: trends and projections based on Holdridge life zones. *Austral Ecology*, 47(3), 580-589. https://doi.org/10.1111/aec.13142

Dinerstein, E., et al. (2017). An ecoregion-based approach to protecting half the terrestrial realm. *BioScience*, 67, 534-545. https://doi.org/10.1093/biosci/bix014

Duque, A., Stevenson, P. R., & Feeley, K. J. (2015). Thermophilization of adult and juvenile tree communities in the northern tropical Andes. *Proceedings of the National Academy of Sciences*, 112, 10744-10749. https://doi.org/10.1073/pnas.1506570112

Elsen, P. R., Saxon, E. C., Simmons, B. A., Ward, M., Williams, B. A., Grantham, H. S., Kark, S., Levin, N., Perez-Hammerle, K.-V., Reside, A. E., & Watson, J. E. M. (2022). Accelerated shifts in terrestrial life zones under rapid climate change. *Global Change Biology*, 28(3), 918-935. https://doi.org/10.1111/gcb.15962

Espinal, L. S., & Montenegro, E. (1963). *Formaciones vegetales de Colombia: memoria explicativa sobre el mapa ecológico*. Instituto Geográfico Agustín Codazzi.

Ewel, J. J., & Madriz, A. (1968). *Zonas de vida de Venezuela: memoria explicativa sobre el mapa ecológico*. Ministerio de Agricultura y Cría.

Fadrique, B., Báez, S., Duque, Á., et al. (2018). Widespread but heterogeneous responses of Andean forests to climate change. *Nature*, 564, 207-212. https://doi.org/10.1038/s41586-018-0715-9

Farfán-Ríos, W., Feeley, K. J., Myers, J. A., Tello, J. S., Sallo-Bravo, J., Malhi, Y., Phillips, O. L., Baker, T. R., et al. (2025). Amazonian and Andean tree communities are not tracking current climate warming. *Proceedings of the National Academy of Sciences*, 122(34), e2425619122. https://doi.org/10.1073/pnas.2425619122

Feeley, K. J., Silman, M. R., Bush, M. B., Farfán, W., Garcia Cabrera, K., Malhi, Y., Meir, P., Salinas Revilla, N., Raurau Quisiyupanqui, M. N., & Saatchi, S. (2011). Upslope migration of Andean trees. *Journal of Biogeography*, 38(4), 783-791. https://doi.org/10.1111/j.1365-2699.2010.02444.x

Funk, C., et al. (2015). The climate hazards infrared precipitation with stations, a new environmental record for monitoring extremes. *Scientific Data*, 2, 150066. https://doi.org/10.1038/sdata.2015.66

González M., A. (1965). Un punto de vista sobre la investigación agropecuaria en Colombia. *Acta Agronómica*, 15. https://revistas.unal.edu.co/index.php/acta_agronomica/article/view/48928

Gorelick, N., et al. (2017). Google Earth Engine: planetary-scale geospatial analysis for everyone. *Remote Sensing of Environment*, 202, 18-27. https://doi.org/10.1016/j.rse.2017.06.031

Hamed, K. H., & Rao, A. R. (1998). A modified Mann-Kendall trend test for autocorrelated data. *Journal of Hydrology*, 204, 182-196. https://doi.org/10.1016/S0022-1694(97)00125-X

Harris, I., Osborn, T. J., Jones, P., & Lister, D. (2020). Version 4 of the CRU TS monthly high-resolution gridded multivariate climate dataset. *Scientific Data*, 7, 109. https://doi.org/10.1038/s41597-020-0453-3

Harris, S. A. (1973). Comments on the application of the Holdridge system for classification of world life zones as applied to Costa Rica. *Arctic and Alpine Research*, 5(3, Pt. 2), A187-A191. https://doi.org/10.1080/00040851.1973.12003733

Hawkins, E., & Sutton, R. (2012). Time of emergence of climate signals. *Geophysical Research Letters*, 39, L01702. https://doi.org/10.1029/2011GL050087

Hawkins, E., Frame, D., Harrington, L., et al. (2020). Observed emergence of the climate change signal: from the familiar to the unknown. *Geophysical Research Letters*, 47, e2019GL086259. https://doi.org/10.1029/2019GL086259

Hijmans, R. J., et al. (2005). Very high resolution interpolated climate surfaces for global land areas. *International Journal of Climatology*, 25, 1965-1978. https://doi.org/10.1002/joc.1276

Holdridge, L. R. (1947). Determination of world plant formations from simple climatic data. *Science*, 105, 367-368. https://doi.org/10.1126/science.105.2727.367

Holdridge, L. R. (1967). *Life zone ecology*. Tropical Science Center.

INRENA. (1995). *Mapa ecológico del Perú: guía explicativa*. Instituto Nacional de Recursos Naturales.

IPCC. (2019). *2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories. Volume 4: Agriculture, Forestry and Other Land Use*, Chapter 3: Consistent representation of lands, including Section 3.3 and Annex 3A.5 (with the 1st corrigenda). IPCC.

Karger, D. N., et al. (2017). Climatologies at high resolution for the earth's land surface areas. *Scientific Data*, 4, 170122. https://doi.org/10.1038/sdata.2017.122

Khatun, K., Imbach, P., & Zamora, J. C. (2013). An assessment of climate change impacts on the tropical forests of Central America using the Holdridge Life Zone (HLZ) land classification system. *iForest*, 6(4), 183-189. https://doi.org/10.3832/ifor0743-006

Leemans, R. (1990). *Possible changes in natural vegetation patterns due to global warming* (IIASA Working Paper WP-90-008). International Institute for Applied Systems Analysis.

Loarie, S. R., et al. (2009). The velocity of climate change. *Nature*, 462, 1052-1055. https://doi.org/10.1038/nature08649

Lugo, A. E., Brown, S. L., Dodson, R., Smith, T. S., & Shugart, H. H. (1999). The Holdridge life zones of the conterminous United States in relation to ecosystem mapping. *Journal of Biogeography*, 26, 1025-1038. https://doi.org/10.1046/j.1365-2699.1999.00329.x

Lutz, D. A., Powell, R. L., & Silman, M. R. (2013). Four decades of Andean timberline migration and implications for biodiversity loss with climate change. *PLoS ONE*, 8, e74496. https://doi.org/10.1371/journal.pone.0074496

Melgar, W. (2003). *Estado de la diversidad biológica de los árboles y bosques de Guatemala* (Documentos de Trabajo: Recursos Genéticos Forestales FGR/53S). FAO. https://www.fao.org/4/j0605s/j0605s00.htm

Menne, M. J., Durre, I., Vose, R. S., Gleason, B. E., & Houston, T. G. (2012). An overview of the Global Historical Climatology Network-Daily database. *Journal of Atmospheric and Oceanic Technology*, 29, 897-910. https://doi.org/10.1175/JTECH-D-11-00103.1

Monserud, R. A., & Leemans, R. (1992). Comparing global vegetation maps with the Kappa statistic. *Ecological Modelling*, 62, 275-293. https://doi.org/10.1016/0304-3800(92)90003-W

Muñoz-Sabater, J., et al. (2021). ERA5-Land: a state-of-the-art global reanalysis dataset for land applications. *Earth System Science Data*, 13, 4349-4383. https://doi.org/10.5194/essd-13-4349-2021

Navarro, A., Lee, G., Martín, R., & Tapiador, F. J. (2024). Uncertainties in measuring precipitation hinders precise evaluation of loss of diversity in biomes and ecotones. *npj Climate and Atmospheric Science*, 7, 35. https://doi.org/10.1038/s41612-024-00581-w

Parr, C. L., Lehmann, C. E. R., Bond, W. J., Hoffmann, W. A., & Andersen, A. N. (2014). Tropical grassy biomes: misunderstood, neglected, and under threat. *Trends in Ecology & Evolution*, 29, 205-213. https://doi.org/10.1016/j.tree.2014.02.004

Pettitt, A. N. (1979). A non-parametric approach to the change-point problem. *Applied Statistics*, 28, 126-135. https://doi.org/10.2307/2346729

Pontius, R. G., Jr., & Millones, M. (2011). Death to Kappa: birth of quantity disagreement and allocation disagreement for accuracy assessment. *International Journal of Remote Sensing*, 32, 4407-4429. https://doi.org/10.1080/01431161.2011.552923

Rehm, E. M., & Feeley, K. J. (2015). The inability of tropical cloud forest species to invade grasslands above treeline during climate change: potential explanations and consequences. *Ecography*, 38, 1167-1175. https://doi.org/10.1111/ecog.01050

Romero, D., & Martin, G. (2026). How and where has the climate changed? *Climatic Change*, 179, 206. https://doi.org/10.1007/s10584-026-04303-4

Schneider, U., Hänsel, S., Finger, P., Rustemeier, E., & Ziese, M. (2022). *GPCC Full Data Monthly Product Version 2022 at 0.5°: monthly land-surface precipitation from rain-gauges built on GTS-based and historical data*. Global Precipitation Climatology Centre, Deutscher Wetterdienst. https://doi.org/10.5676/DWD_GPCC/FD_M_V2022_050

Sen, P. K. (1968). Estimates of the regression coefficient based on Kendall's tau. *Journal of the American Statistical Association*, 63, 1379-1389. https://doi.org/10.1080/01621459.1968.10480934

Tosi, J. A., Jr. (1960). *Zonas de vida natural en el Perú: memoria explicativa sobre el mapa ecológico del Perú* (Boletín Técnico 5). Instituto Interamericano de Ciencias Agrícolas, Zona Andina.

Tres, A., Tetto, A. F., Soares, R. V., Wendling, W. T., & Santos, G. H. (2020). Ecological life zones of Brazil. *Floresta*, 50(3), 1575-1584. https://doi.org/10.5380/rf.v50i3.64833

Veldman, J. W., Overbeck, G. E., Negreiros, D., et al. (2015). Where tree planting and forest expansion are bad for biodiversity and ecosystem services. *BioScience*, 65, 1011-1018. https://doi.org/10.1093/biosci/biv118

Wilks, D. S. (2016). "The stippling shows statistically significant grid points": how research results are routinely overstated and overinterpreted, and what to do about it. *Bulletin of the American Meteorological Society*, 97, 2263-2273. https://doi.org/10.1175/BAMS-D-15-00267.1

Zanaga, D., Van De Kerchove, R., Daems, D., et al. (2022). *ESA WorldCover 10 m 2021 v200*. Zenodo. https://doi.org/10.5281/zenodo.7254221

