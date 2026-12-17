# Draft: Q3, age of the national maps and inventory zones (for insertion in manuscript_v2.md)

Status: draft of 17/12/2026, not yet inserted. Numbers from v05c_window_agreement.csv, p05c_fao_levels_latam.csv
and p05d_ipcc_change.csv (Release dados-v0.1). Insertion points are given in brackets.

---

## [1 Introduction: after the paragraph on the national maps (line 37), one sentence; then Q3 after Q2]

[end of the paragraph on national maps]
These maps were drawn from climate data of the mid-twentieth century, and most remain the reference in their
countries; the Argentine map, the most recent, was described by its authors as a tool that "should be reevaluated
periodically" (Derguy et al., 2019).

[after Q2]
(Q3) How far has the climate moved from that of the national maps and from the zones used to stratify
greenhouse-gas inventories? The Intergovernmental Panel on Climate Change (IPCC) stratifies default (Tier 1)
emission and stock change factors of agriculture, forestry and other land use by climate zones and by the global
ecological zones of the Food and Agriculture Organization (FAO), a static dataset compiled from different national
sources (IPCC, 2019; Audebert et al., 2024), and an aggregation of the Holdridge zones has been proposed to replace
it (Audebert et al., 2024).

---

## [2 Material and methods: new subsection 2.9, after 2.8]

### 2.9 Age of the national maps and inventory zones

The data of two national maps have a known period. The Brazilian map classifies municipalities with station
normals of 1950 to 1990 (Alvares et al., 2013; Tres et al., 2020). The Argentine map takes precipitation from
isohyets of 1921 to 1961 and temperature from a model fitted to 1986 to 2000 (Derguy et al., 2019), so its two axes
have different ages. At the points of Section 2.5, each moving 30-year window of CRU TS (Section 2.4) was classified,
and the national area shares were compared with the window shares by the quantity agreement of V2. Points were
post-stratified inside each country by the zone of the 1991-2020 map (906 points in Brazil, 2,964 in Argentina and
452 in Colombia), and 95% intervals came from 300 bootstrap resamples. Each window was classified three times: with
its temperature and precipitation, with its temperature only and with its precipitation only. The warm bias of
monthly biotemperature (V1) is the same in every window, so it shifts the level of agreement but not its change
between windows; the precipitation-only series is free of it. In Argentina, the region and belt were also classified
with the critical temperature line, as in Derguy et al. (2019).

For inventories, the change between 1961-1990 and 1991-2020 was computed for the three levels of the Holdridge
ecological zones of Audebert et al. (2024): level III is the full classification, level II represents each
altitudinal belt by its latitudinal equivalent (the 38 hexagons), and level I joins the hexagons of each latitudinal
row into rain and wet forest, moist forest, dry forest, shrubland and desert (27 classes; aggregation of their code).
A level I change was thermal if the latitudinal row changed. The IPCC climate zones were computed at the points with
the decision tree of the 2019 Refinement (IPCC, 2019, Fig. 3A.5.2, with its corrigendum): tropical if the mean annual
temperature exceeds 18 °C with at most 7 frost days per year, then montane above 1,000 m, wet, moist or dry at 2,000
and 1,000 mm of annual precipitation; warm temperate above 10 °C and cool temperate above 0 °C, moist where
precipitation exceeds PET; boreal or polar below. PET was the CHELSA Penman-Monteith PET of 1991-2020 scaled in
1961-1990 by the ratio of Holdridge PET (eq. 2); Holdridge PET alone was the alternative. A change was thermal if
the temperature group changed (tropical, warm temperate, cool temperate, boreal, polar).

---

## [3 Results and discussion: new section 3.6 before Limitations (which becomes 3.7)]

### 3.6 How old is the climate of the national maps?

In Brazil, agreement with the national map was stable for every window ending from 1935 to 1990: 84% to 85% for the
thermal class and 83% to 84% for the zone (Figure 9a). It fell after 1990, to 79% for windows ending in 2010 and 77%
and 76% for 1991-2020. The level of agreement includes the warm bias and the differences of method, but these are
the same in every window; the fall of 8 points is the part of the disagreement that the change of climate since the
period of the map's data has added. In Argentina, the region and belt (temperature only, critical line) agreed at
about 78% and 95% for windows ending up to 1970 and at 75% and 93% from 2000 onwards (Figure 9b). The temperature of
the Argentine map comes from 1986 to 2000, so the better agreement with earlier, cooler windows points to the warm
bias rather than to the age of the map, but the difference of 2 to 3 points lies within the bootstrap interval
(71% to 80% for the region in 1991-2020). Precipitation alone moved humidity agreement within 2 to 3 points with no
clear maximum (Brazil 85% to 88%, Argentina 80% to 84%); the Argentine maximum, for the window ending in 1955, falls
within the period of its isohyets but not outside the noise. In Colombia, zone agreement rose from 72% for windows
ending up to 1990 to 80% after 2000, against what the age of the map would predict; this was not a lack of stations,
which CRU TS has in Colombia as in Brazil since 1951. The national maps thus describe a climate that has moved away
from them where warming is strong and the map is precise enough to show it, as in Brazil, but their disagreement with
the present map is mostly method and data, not age. Part of it may also be vegetation: where stations were scarce,
the early maps were drawn partly by tracing vegetation (Harris, 1973).

The same change affects the zones used for greenhouse-gas inventories, by an amount that depends on how they are
drawn (Figure 9c). Between the two normals, 11.8% of the area changed Holdridge zone, 10.8% changed hexagon (level II)
and 9.4% changed level I class, half of it (4.7%) by a change of latitudinal row. The IPCC climate zones changed in
7.1% of the area (5.0% to 9.0%; 6.9% with Holdridge PET), but only 1.5% by temperature group; 5.6% changed moisture
class, mainly between tropical moist and tropical wet or dry, which the decision tree separates by fixed annual
precipitation of 1,000 and 2,000 mm (Figure S2). In CRU TS, IPCC zones changed in 2.8% to 5.8% of the area between
windows 30 years apart ending by 1990, with at most 1.1% by temperature group, and in 7.4% (1.6%) from 1990 to 2020.
Mexico had the largest thermal change of IPCC zone (5.5%) and Brazil the largest change overall (9.6%, 8.4% hydric).
Holdridge level I, whose rows are set by biotemperature, carries more of the robust thermal change than the IPCC
zones, whose tropical classes respond only to precipitation, the component that products agree on least
(Section 3.4).

---

## [3 Results and discussion: paragraph added to the end of 3.7 Limitations and intended use]

Class-change statistics mix a robust thermal signal with an uncertain hydric one. For any official use of life-zone
or ecological-zone maps, whether land classification, ecological zoning or the stratification of inventory factors,
this argues for maps that are recomputed on a fixed cycle from current normals and published with the layers that
separate the two signals: the kind of change, the consistency between products and the probability of keeping the
class. The IPCC already allows country-specific climate classifications updated with local data at Tiers 2 and 3
(IPCC, 2019), and the FAO proposal is built on a climate series that can be recomputed (Audebert et al., 2024).

---

## [3.8 Interactive map and atlas: replaces 3.7, shorter, framed as the update mechanism]

### 3.8 An updatable map

The website (Section 2.8) is the means to keep the map current. It shows the zones of both normals, their axes, the
kind of change, the trends, the probability of keeping the zone and the climate velocity; a click returns the zone of
a pixel in both normals and its axes, and a country or first-level unit opens a summary (area, majority zone, mean
climate, changed share by kind, trends, probability and a climate diagram) that can be downloaded as CSV, with the
view kept in the page address for citation. Because the pages are rebuilt from the repository, a new normal or a new
product enters the site with the next run of the processing chain, and the displayed layers (about 3 km) point to the
1 km rasters for analysis.

---

## [4 Conclusions: new item 5]

5. The national maps describe the climate of their data: in Brazil, agreement with the national map was stable for
   windows ending up to 1990 and has since fallen by 8 points. Between the two normals, 9.4% of the area changed FAO
   level I Holdridge ecological zone and 7.1% changed IPCC climate zone, mostly through the precipitation thresholds
   of the latter, so maps used to stratify inventory factors should be recomputed on a cycle and published with their
   uncertainty.

---

## [Figures]

9. Age of the national maps and inventory zones. (a, b) Quantity agreement of the national maps of Brazil (Tres et
   al., 2020) and Argentina (Derguy et al., 2019) with the classes of moving 30-year windows of CRU TS, by axis; P
   only: precipitation of the window with 1991-2020 temperature; T only: the reverse; Argentine region and belt with
   the critical temperature line; bands: 95% bootstrap intervals; shaded: period of the map's data. (c) Area that
   changed class between 1961-1990 and 1991-2020 in FAO level I (left, whole map) and in the IPCC climate zones
   (right, hatched, design-weighted points with 95% interval), split into thermal and hydric change; countries with at
   least 100 points (`figuras/manuscript/fig9_map_age.png`).

Supporting Information: Figure S2. (a) FAO level I Holdridge ecological zones in 1991-2020 (Audebert et al., 2024).
(b) Change of level I class between 1961-1990 and 1991-2020, by latitudinal row (thermal) or within it (hydric).
(c) Change of IPCC climate zone at the 10,000 points (`figuras/manuscript/figS_fao_ipcc_maps.png`).

---

## [References to add]

Audebert, P., Milne, E., Schiettecatte, L.-S., Dionisio, D., Sinitambirivoutin, M., Pais, C., Proença, C., &
Bernoux, M. (2024). Ecological zoning for climate policy and global change studies. *Nature Sustainability*, 7,
1294-1303. https://doi.org/10.1038/s41893-024-01416-5

Harris, S. A. (1973). Comments on the application of the Holdridge system for classification of world life zones as
applied to Costa Rica. *Arctic and Alpine Research*, 5(3, Pt. 2), A187-A191.
https://doi.org/10.1080/00040851.1973.12003733

IPCC (2019). *2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories*, Vol. 4, Ch. 3,
Annex 3A.5. IPCC, Switzerland. (with the 1st corrigenda)
