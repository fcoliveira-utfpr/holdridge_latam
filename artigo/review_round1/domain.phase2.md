contract_role: domain

## Dimension Scores

### D1: methodology_rigor
score: not_assessed

### D2: domain_accuracy
score: block
trigger: "so that the main conclusions need substantive rewriting or reanalysis to be correct"
block_class: repairable

### D3: argumentative_coherence
score: not_assessed

### D4: cross_disciplinary_relevance
score: not_assessed

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

criteria_binding_unavailable

Reviewer identity (Card #3): tropical montane ecologist and Holdridge-system specialist (Andes, Central America; national life-zone maps of Peru, Colombia, Costa Rica, Guatemala and Argentina; upslope-shift literature). Calibration status: `NOT_CALIBRATED`. Overall domain view: the classification itself is implemented with care and the sensitivity work on the frost rule and on monthly vs hourly biotemperature is a real contribution. The core numbers survive. What does not yet hold, from the domain side, is the reading of those numbers: the title and conclusions present a change in bioclimatic class as an ecological shift of life zones, the belt ascent is corroborated only by a calculation that is circular with the method, the frost rule that drives 18% of the map is chosen without a domain argument, and the "validation against national maps" is an area comparison for four countries that excludes the Andean countries where change is largest. These are repairable by rewriting, one added comparison with observational literature, and possibly a change of default rule; hence block (repairable) on D2 rather than warn.

Reference date: `unknown` (the manuscript states no submission or version date; checked title block, header and Data availability). Coverage date: 2026-12-12 (review date).

### S1: Full hierarchy with regions and belts, not hexagons only
The manuscript maps hexagon, latitudinal region and altitudinal belt together and correctly explains that the "subtropical" label of the Colombian and Central American maps is the premontane belt of the original diagram. This is the distinction that coarse global applications (Leemans 1990 style) drop, and it is what makes the product comparable with the national maps.
**Evidence Anchor**: text: §1 para 2 "corresponds to the premontane belt of the original diagram"

### S2: Transparent sensitivity of the subtropical/warm temperate split
The quantification of how much of the map depends on the frost rule vs the critical temperature line (18% of the domain, 91% of Uruguay) and on the frost threshold (49% of Paraguay) is valuable to Holdridge users; it turns an ambiguity noted by Lugo et al. (1999) into a mapped quantity.
**Evidence Anchor**: text: §3.1 para 2 "Paraguay lies on the frost boundary: a threshold of 0.1 instead of 0.5 frost days per year changes 49% of its area"

### S3: Test of monthly vs hourly biotemperature against stations
Checking the monthly formulation against hourly biotemperature reconstructed at 2,731 stations, and showing the bias is concentrated above 24 °C, is a domain-relevant check rarely done and properly reported.
**Evidence Anchor**: text: §3.2 Inputs "because hours above 30 °C are hidden in months whose mean is below 30 °C (V2)"

### S4: Honest limits of the scheme for savannas
The manuscript states that fire and soil define the Cerrado, Chaco and Llanos savannas and lie outside the Holdridge criteria, which is the correct domain caveat for the weakest zone-biome associations.
**Evidence Anchor**: text: §3.2 Ecosystem function "Fire and soil define these savannas and are absent from the Holdridge criteria"

### W1: Bioclimatic re-labelling is presented as an ecological shift of life zones
What: the title ("observed shifts"), the Main conclusions and Conclusions 3-5 say that life zones "are shifting" and belts "rose". What was measured is a change of the climate class at a pixel between two normals (one of them reconstructed by the delta method). No vegetation, species or treeline evidence is shown to have moved. Some of the mapped change is pure threshold relabelling: in Figure 4 (middle panel) the long grey "other (region ↔ belt)" lines across southern Brazil (about 23-26° S) and in central Mexico are where the frost/region boundary moves and a pixel flips between "region in the basal belt" and "belt", with no change of hexagon; these lines are not discussed in §3.3. Similarly "tropical premontane moist forest lost 30% of its 1961-1990 area" reads as forest loss. Why it matters: GEB readers will read "life zones shifted" as an ecological claim, and the paper's own V6 shows zones are only partly coupled to vegetation (savannas). Fix: (a) consistently say "bioclimatic class" or "life-zone climate" change, and reserve "shift of life zones" for the climate envelope; state explicitly in §1 and §3.6 that vegetation lags and may not track the class; (b) quantify and report separately the area of change that is a region↔belt relabelling with unchanged hexagon, and the area within a small margin (e.g. ±0.25 °C biotemperature or ±0.1 log₂ unit) of the crossed limit, so readers see how much change is marginal; (c) reword the Main conclusions sentence and Conclusions 4-5 accordingly.
**Severity**: Major
**Evidence Anchor**: text: Abstract, Main conclusions "The life zones of Latin America are shifting at a rate that already exceeds early twentieth-century variability"
**Confidence**: 4 — Holdridge-system specialist; distinction between climate-class change and vegetation change is central to the montane-shift literature

### W2: Belt ascent is corroborated only circularly and is not compared with observed upslope shifts
What: the 36-65 m Andean and 81-108 m Mexican/Central American belt rises are said to "agree with the expected rise" from warming divided by a 6 °C km⁻¹ lapse rate. Because belts are defined from biotemperature with that same lapse rate, and the 1961-1990 field is CHELSA plus an additive TerraClimate anomaly, this agreement is nearly tautological; it checks arithmetic, not ecology. The Introduction and §3.3 cite none of the field evidence on upslope movement of trees, treelines and vegetation belts in the Andes (e.g. permanent-plot thermophilization in Peru and Colombia, the Chimborazo resurvey since Humboldt, Andean timberline studies, the global treeline meta-analysis), which reports rates and, importantly, lags of the vegetation behind the isotherms. Why it matters: H3 and Conclusion 4 are the montane headline; without the comparison the reader cannot tell whether the climatic belt rise is ahead of, matched by, or decoupled from observed vegetation. Fix: drop the lapse-rate agreement as corroboration (keep it as a consistency check), add a paragraph in §3.3 comparing the per-decade belt rise (12-22 m per decade) with published rates of upslope migration of Andean trees and timberline change, and discuss the expected lag (treelines often not advancing). Severity rests on the circularity of the only corroboration offered, not on a generic field norm; the cited observational literature exists (see Missing Key References).
**Severity**: Major
**Evidence Anchor**: text: §3.3 para 4 "These values agree with the expected rise for a warming of 0.3 to 0.45 °C"
**Confidence**: 4 — field experience with Andean montane forests and familiarity with the upslope-shift literature

### W3: The frost rule chosen as default is not justified against Holdridge's critical temperature line, although it decides 18% of the map
What: §2.3 separates warm temperate from subtropical (and lower montane from premontane) by at least 0.5 frost days per year from a newly calibrated frost-probability model; §3.1 shows that the critical temperature line changes the zone of 18% of the domain (91% of Uruguay, 58% of Argentina, 50% of Mexico), and §3.2 shows that agreement with the Argentine national map rises (region 60% to 74%, belt 79% to 91%) under the critical temperature line used by Derguy et al. (2019). Holdridge (1967) presents the critical temperature line as the operational boundary for this split; the manuscript gives no domain reason to prefer an annual frost-day threshold, and the 0.5-day value is the most sensitive choice in the paper (Paraguay 49% between 0.1 and 0.5). Why it matters: the extent of the subtropical vs warm temperate regions, and much of the Southern Cone and Mexico map, depends on an undeclared modelling preference; the only external evidence (Argentina) points the other way. Fix: give the ecological rationale for a frost-day criterion (e.g. frost sensitivity of tropical vs temperate vegetation) with sources, show agreement with all national maps under both rules (not only Argentina), and either justify the default or release both variants with the critical-temperature-line map as an equal product; state in the Abstract that this rule controls the Southern Cone map.
**Severity**: Major
**Evidence Anchor**: text: §3.1 para 2 "Replacing it by the critical temperature line changes the zone of 18% of the domain, including 91% of Uruguay"
**Confidence**: 3 — Holdridge specialist; exact wording of Holdridge (1967) on the frost line vs critical temperature line should be checked by the authors against the original

### W4: "Validated against national life-zone maps" overstates an area-only comparison that leaves out the Andean countries
What: V5 compares only area distributions (sum of minima) for Colombia, Costa Rica, Guatemala, Brazil and Argentina. Area agreement says nothing about whether a zone is in the right place (two maps with swapped locations can agree 100%), so H4 could not be tested, as the authors say. Peru, Ecuador, Venezuela and Bolivia, whose maps are cited in §1, are not compared, although Ecuador (18.9%) and Peru (13.7%) are among the countries that changed most and where products agree least (Peru 53-56%, Ecuador 43-57%). The statement that digital versions were not available should be rechecked: to my knowledge the Costa Rica life-zone map is distributed in national digital atlases and the Peruvian map has been digitized by national agencies [UNVERIFIED — search lead]. Why it matters: the title's central claim is this validation; as done, it validates area totals in the countries where the map is least uncertain. Fix: (a) obtain digital national maps for at least Costa Rica and Peru and report spatial agreement (overall agreement, allocation vs quantity disagreement, confusion by axis); (b) if that is impossible, rename the validation "area agreement with national map tables" in the title, Abstract and Conclusion 2, and state which countries and regions remain unvalidated; (c) explain how the national legends were harmonized (a supplementary crosswalk table per country).
**Severity**: Major
**Evidence Anchor**: text: §3.6 "The national maps were compared by areas because their digital versions were not available."
**Confidence**: 3 — familiar with the national maps; availability of specific digital versions not verified in this session

### W5: Loarie et al. (2009) velocity is misrepresented as a present-climate estimate
What: the global mean velocity of about 0.42 km per year in Loarie et al. (2009) refers to projected 21st-century temperature change (2050-2100 under a mid-range emissions scenario), not to the observed present climate; the manuscript also flags the number as unconfirmed. Comparing an observed 1981-2024 velocity of biotemperature with it as "present climate" is incorrect. Fix: state the period and scenario of the Loarie estimate, or compare with observed-period velocities (e.g. Burrows et al. 2011 for 1960-2009 terrestrial velocity), and remove the placeholder.
**Severity**: Minor
**Evidence Anchor**: text: §3.3 para 4 "above the global estimate of Loarie et al. (2009) for the present climate"
**Confidence**: 4 — the Loarie et al. figure is widely cited and its projected basis is well known in climate-velocity literature

### W6: Positioning omits the climate-classification shift, emergence and velocity literature, and understates Elsen et al. (2022)
What: the Introduction frames the gap only within Holdridge studies. It does not engage the larger literature on observed and projected shifts of climate classes (Köppen-Geiger at 1 km and its 20th-century changes; the pace of shifts in climate regions), on time of emergence (the concept used in §3.4), or on climate velocity beyond Loarie. It also says no prior work tested observed change against variability, while Elsen et al. (2022) quantified twentieth-century shifts of life zones globally, including this region; the incremental step (full hierarchy, national-map comparison, product consistency) should be stated relative to that study precisely. Fix: add one paragraph in §1 positioning against climate-classification shift studies and Elsen et al. (2022), and cite the origin of time of emergence in §2.4.
**Severity**: Minor
**Evidence Anchor**: absence: §1 paras 3-4 and §2.4 — expected citations to Köppen-Geiger shift studies, time-of-emergence origin and observed-period velocity work; checked §1, §2.4, §2.5, §3.3, §3.4, References
**Confidence**: 4 — standard background literature for climate-class change studies

### W7: The Brazilian national life-zone map used in V5 is not identified or cited
What: V5 reports agreement with a national map of Brazil (zone 76%, tropical basal area 55% to 78%), but §1 lists no Brazilian national Holdridge map and the References contain none (Lima et al. 2022 is a scenario study). Fix: cite the source of the Brazilian reference areas (author, year, scale, climate period) or remove Brazil from V5.
**Severity**: Minor
**Evidence Anchor**: absence: §2.6 V5 and References — expected a citation of the Brazilian national life-zone map used as reference; checked §1 para 2, §2.6, §3.2, Conclusions, References
**Confidence**: 4 — direct check of the reference list

### W8: "Drier" mixes precipitation decline with warming-driven increases of the PET ratio
What: §2.5 labels a pixel "drier" whenever the humidity province changes without a change of thermal class; because PET in eq. 2 is proportional to biotemperature, warming alone raises R and is counted as drying. The manuscript recognises this in §3.3 but the Abstract and Main conclusions still say change is "mainly along humidity limits in the lowlands", which a reader will read as rainfall change. Fix: report the humidity-province change split into the part due to P and the part due to BT (already available from the attribution runs), and phrase the conclusion as "humidity limits, largely through warming-driven PET" where that is the case.
**Severity**: Minor
**Evidence Anchor**: text: §3.3 para 2 "In Holdridge's diagram, a rise in biotemperature moves a site both to a warmer class and to a higher R"
**Confidence**: 4 — direct consequence of eq. 2 and eq. 3 in the Holdridge scheme

### W9: Attribution of the 0.5 frost-day threshold to Lugo et al. (1999) needs checking
What: the 0.5 frost days per year criterion is attributed to Lugo et al. (1999); I do not recall that paper defining a frost-day count threshold (it discusses the frost line and the critical temperature line qualitatively). If the threshold is the authors' operationalization, it should be stated as such. Fix: give the page of Lugo et al. (1999) or Holdridge (1967) supporting the threshold, or label it as an operational choice of this study.
**Severity**: Minor
**Evidence Anchor**: text: §2.3 para 3 "defined as at least 0.5 frost days per year (Lugo et al., 1999)"
**Confidence**: 2 — from memory of the source; not checked against the original in this session

### W10: Intended users, who bears the cost of the classified change, and who is left out are not stated
What (Card #3 item 5, stakeholder coverage): the manuscript never says who the maps are for (national agencies that maintain the life-zone maps, protected-area and forestry planning, Andean and Central American communities whose farming belts move) or what the classified change implies for them. The validation and discussion leave out the Andean countries where change and uncertainty are highest (see W4), and the product-consistency result shows that hydric change is least reliable precisely in Paraguay, Bolivia and the Chaco, where users would most want guidance. Fix: add a short paragraph in §1 or §3.6 naming intended uses and their limits (pixel-level change with probability below 0.5 should not be used for planning), and state which regions remain weakly validated.
**Severity**: Minor
**Evidence Anchor**: absence: §1 para 2, §3.6 and Data availability — expected a statement of intended users, uses and regions left unvalidated; checked §1, §3.2, §3.6, §4, Data availability
**Confidence**: 3 — field experience with national agencies using life-zone maps; user framing is partly outside a domain-accuracy remit

### Criterion-Bound Judgements
| Dimension / criterion | Criterion source | Judgement | Evidence anchors | Rationale | Uncertainty or scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| D2 scheme implementation | Card #3 item 1 | PARTLY_MEETS | W3, W9, S1 | Correct hierarchy and PET; default frost rule unjustified | Original Holdridge (1967) wording not checked here | yes, decides Southern Cone map |
| D2 national-map validation | Card #3 item 2 | PARTLY_MEETS | W4, W7 | Area-only, four countries, Andes excluded | Digital-map availability unverified | yes, title claim |
| D2 belt ascent vs observed shifts | Card #3 item 3 | DOES_NOT_MEET | W2 | Circular corroboration, no observational comparison | none identified | yes, H3 headline |
| D2 shift vs relabelling | Card #3 item 4 | DOES_NOT_MEET | W1, W8 | Ecological wording; relabelling not quantified | none identified | yes, main conclusion |
| Stakeholder coverage | Card #3 item 5 | PARTLY_MEETS | W10 | Users and gaps unstated | partly outside remit | no |

### Questions for Authors
1. In eq. 1 the correction term vanishes at the equator; how much of the 0.77 °C warm bias above 24 °C (V2) is in equatorial lowlands where no correction applies, and does that affect the tropical moist vs dry split in Amazonia?
2. How were national legend units that span two hexagons or use local names (e.g. "bosque muy húmedo subtropical") mapped onto the harmonized legend?
3. Which source and climate period underlie the Brazilian reference areas?

### Missing Key References
- Feeley et al. (2011), upslope migration of Andean trees — observed rates to compare with W2.
- Fadrique et al. (2018), heterogeneous responses of Andean forests to climate change — continental plot evidence of thermophilization.
- Morueta-Holme et al. (2015), upslope shifts on Chimborazo since Humboldt — long-term vegetation-belt rise in Ecuador.
- Duque, Stevenson & Feeley (2015), thermophilization of tree communities in the northern Andes (Colombia).
- Lutz, Powell & Silman (2013), four decades of Andean timberline migration — evidence of lag.
- Harsch et al. (2009), global meta-analysis of treeline advance.
- Beck et al. (2018), Köppen-Geiger maps at 1 km — closest analogue climate-classification product.
- Mahlstein, Daniel & Solomon (2013), pace of shifts in climate regions.
- Hawkins & Sutton (2012), time of emergence of climate signals — origin of the concept used in §3.4.
- Burrows et al. (2011), observed velocity of climate change — observed-period comparison for W5.
- Search lead [UNVERIFIED]: digital versions of the Costa Rica (Bolaños & Watson) and Peru (Tosi/ONERN) life-zone maps held by national atlases or environment ministries.

### Later Work the Authors May Want to Note
- None

~~~yaml suggested-references
- title: "Upslope migration of Andean trees"
  authors: ["Feeley, K. J.", "Silman, M. R.", "Bush, M. B."]
  year: "2011"
  doi: null
  arxiv_id: null
- title: "Widespread but heterogeneous responses of Andean forests to climate change"
  authors: ["Fadrique, B."]
  year: "2018"
  doi: null
  arxiv_id: null
- title: "Strong upslope shifts in Chimborazo's vegetation over two centuries since Humboldt"
  authors: ["Morueta-Holme, N."]
  year: "2015"
  doi: null
  arxiv_id: null
- title: "Thermophilization of adult and juvenile tree communities in the northern tropical Andes"
  authors: ["Duque, A.", "Stevenson, P. R.", "Feeley, K. J."]
  year: "2015"
  doi: null
  arxiv_id: null
- title: "Four decades of Andean timberline migration and implications for biodiversity loss with climate change"
  authors: ["Lutz, D. A.", "Powell, R. L.", "Silman, M. R."]
  year: "2013"
  doi: null
  arxiv_id: null
- title: "Are treelines advancing? A global meta-analysis of treeline response to climate warming"
  authors: ["Harsch, M. A.", "Hulme, P. E.", "McGlone, M. S.", "Duncan, R. P."]
  year: "2009"
  doi: null
  arxiv_id: null
- title: "Present and future Köppen-Geiger climate classification maps at 1-km resolution"
  authors: ["Beck, H. E."]
  year: "2018"
  doi: null
  arxiv_id: null
- title: "Pace of shifts in climate regions increases with global temperature"
  authors: ["Mahlstein, I.", "Daniel, J. S.", "Solomon, S."]
  year: "2013"
  doi: null
  arxiv_id: null
- title: "Time of emergence of climate signals"
  authors: ["Hawkins, E.", "Sutton, R."]
  year: "2012"
  doi: null
  arxiv_id: null
- title: "The pace of shifting climate in marine and terrestrial ecosystems"
  authors: ["Burrows, M. T."]
  year: "2011"
  doi: null
  arxiv_id: null
~~~
