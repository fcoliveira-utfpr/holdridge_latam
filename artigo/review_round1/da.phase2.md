contract_role: da
## Dimension Scores

### D1: methodology_rigor
score: not_assessed

### D2: domain_accuracy
score: not_assessed

### D3: argumentative_coherence
score: block
trigger: "so the headline claim does not follow as stated but could be repaired by reanalysis or substantial rewording"
block_class: repairable

### D4: cross_disciplinary_relevance
score: not_assessed

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

criteria_binding_unavailable

Calibration status: NOT_CALIBRATED (seat report).

**Genuine strengths (brief).** The paper is unusually candid about its own weak points: it reports that pre-1960 moving normals already differed from 1961-1990 in about 15% of the area, that only 62% of mapped change is reproduced in direction by three products, that the point sample over-represents boundaries, and that the national maps could only be compared by area. The frost calibration with leave-one-out cross-validation and the explicit Monte Carlo of station error are real contributions. The adversarial problem is not concealment; it is that the headline conclusions are stated more strongly than these disclosed results allow.

**Strongest counter-argument.** A sceptic would say the paper has demonstrated one robust thing and dressed it as several. The robust thing is that a gridded warming of roughly 0.3 to 0.45 degrees C, imposed on CHELSA through a coarse delta, moves the thermal limits of the Holdridge diagram: about 4.6% of the area becomes warmer, montane belts rise by roughly the warming divided by the lapse rate, and this thermal component is absent from the early-century windows. Everything else is weaker than the abstract implies. The larger, hydric part of the 1961-1990 to 1991-2020 change (drier 5.5%, wetter 2.8%) is of the same order as the hydric departures that the paper's own moving normals show before 1960 (drier about 6%, wetter about 5%), is where the three products disagree, and is the part that H5 concedes is not robust. Yet the Main conclusion says life zones are shifting beyond early twentieth-century variability "mainly along humidity limits in the lowlands", attributing the exceedance to precisely the component that does not exceed it. The consistent change (7.3%) falls below the 10% threshold the authors set for H1, the moving-normal and emergence percentages are point-sample shares inflated by boundary over-representation yet are reported as shares of area, the belt ascent is close to a restatement of the imposed temperature anomaly, and the "validation against national maps" is a quantity-only comparison that the paper's own V4 shows to be blind to the dominant error component (allocation). On this reading the paper is a careful thermal-signal mapping plus a classification product of moderate, area-level fidelity, not evidence that Latin American life zones are shifting beyond historical variability along humidity limits.

**Ignored alternative explanations and paths.**
1. Multidecadal hydroclimate variability (for example Pacific and Atlantic decadal modes) as the driver of the hydric reclassifications, rather than a secular trend; the pre-1960 windows already show hydric departures of the same order, and the 1961-1990 reference sits in a particular phase.
2. Data inhomogeneity: the switch from CRU TS to TerraClimate at 1957, the fall of station counts in recent CRU years, and TerraClimate's own dependence on CRU anomalies can create apparent zone departures without any climate change.
3. A boundary-proximity explanation for the 11.8%: pixels near hexagon limits flip under small anomalies; with zone-retention probability averaging 0.64 under station error, the raw change fraction partly measures how much of the map sits near a limit, not how much climate moved.
4. Pixel-level allocation validation against digitised extracts of even one national map (for example a georeferenced scan of part of Costa Rica or Colombia) as an alternative to area-only quantity agreement.
5. A null benchmark for quantity agreement (for example a map with the same zone frequencies shuffled, or a naive temperature-only classification) to show that 63-82% is informative rather than a consequence of a few dominant classes.

**Missing stakeholder perspectives.**
- National life-zone map authors and institutes whose legends were harmonised by the authors; the harmonisation rules decide the agreement numbers but are not reported as a reviewable table.
- Subnational planners and conservation agencies who will consume the per-unit atlas figures (370 units) and who bear the cost if pixel-level or small-unit change figures are less reliable than presented.
- Caribbean and island territories excluded by design; acceptable for the stated continental scope but worth naming, since Holdridge mapping has a strong Antillean tradition.

**Minor points (not band-table items).** The abstract speaks of a "rate" while the evidence in Figure 7 is a departure magnitude from a reference whose pre- and post-1990 slopes are partly set by window overlap with the reference; the claim in §3.3 that no Andean latitude band has a 95% interval below zero should be checked against Figure 5, where several premontane and lower montane points between about 15 and 27 degrees S have negative central estimates; Penman-Monteith PET changes the zone in 19.1% of the area, larger than the 11.8% change signal, which deserves a sentence on whether the change fraction is PET-formulation dependent.

**Observations (non-defects).** The finding that the corrected biotemperature decreases with warming in the hottest lowlands is a useful, citable property of the system. The frost-rule sensitivity (91% of Uruguay changing under the critical temperature line) is itself a strong argument that the subtropical and warm temperate split is convention-dependent, which the paper could foreground as a result rather than a caveat.

#### CRITICAL
| # | Dimension | Issue Description | Evidence Anchor | Confidence | Field-Norm Boundary | Evidence-Crossing Rationale |
|---|-----------|-------------------|-----------------|------------|---------------------|-----------------------------|
| C1 | D3 | The paper's single Main conclusion is contradicted by its own moving-normal evidence. It states that life zones shift beyond early twentieth-century variability mainly along humidity limits in the lowlands, but §3.4 and Figure 7 show that the hydric departures before 1960 (drier about 6%, wetter about 5%) are of the same order as the present ones (drier 9.3%, wetter 3.6% in the 2024 window), and §3.4 itself says the present change differs in kind because it is thermal. The exceedance is supported only for the thermal component; the conclusion assigns it to the component that does not exceed. Uncorrected, the headline claim is false as worded; repairable only by restating the conclusion around the thermal signal. | text: Abstract, Main conclusions "mainly along humidity limits in the lowlands and thermal limits in the mountains" versus §3.4 "differs from it in kind, since it is driven by temperature" | 4 - internal comparison of the paper's own reported percentages and Figure 7 | n/a (internal-evidence finding) | n/a |

#### MAJOR
| # | Dimension | Issue Description | Evidence Anchor | Confidence | Field-Norm Boundary | Evidence-Crossing Rationale |
|---|-----------|-------------------|-----------------|------------|---------------------|-----------------------------|
| M1 | D3 | The moving-normal and emergence results (about 15% before 1960, 20.6% in 2024, 12.9% emerged) are reported as shares of area, but they come from 10,000 points stratified by zone that over-represent boundaries. The curve for the window ending 2020 reads about 17 to 18%, matching the 17.5% point share, not the 11.8% mapped change for the same pair of normals, so the absolute figures in Conclusion 5 are inflated by roughly half. | figure: Figure 7 (atlas/en/fig_normales.png), left panel, black any-change curve at window end 2020 near 17-18% versus 11.8% mapped change in §3.3 | 4 - read from figure and cross-checked with §3.6 point-share statement | n/a (internal-evidence finding) | n/a |
| M2 | D3 | H1 is declared supported by the raw 11.8%, while the paper's own signal-versus-noise analysis gives a consistent change of 7.3%, below the 10% threshold the authors set for H1; the threshold itself is not justified. The hypothesis test is passed only by using the measure the paper elsewhere shows to be partly data noise. | text: §3.3 "11.8% of the area changed zone (2.4 million km²; Figure 4), which supports H1" and §3.5 "The consistent change is therefore about 7.3% of Latin America" | 5 - direct comparison of stated numbers with stated H1 threshold | n/a (internal-evidence finding) | n/a |
| M3 | D3 | The belt-ascent result (H3) is close to circular. The 1961-1990 normal is CHELSA plus a 0.1 degree temperature anomaly, so isotherms, and hence belt limits, shift by about the anomaly divided by the lapse rate by construction; agreement with the expected lapse-rate rise is presented as corroboration. The bootstrap over longitude blocks captures spatial sampling only, not uncertainty in the imposed anomaly in station-poor high Andes, so "rose detectably" overstates what is an implied, not observed, ascent. | text: §3.3 "These values agree with the expected rise for a warming of 0.3 to 0.45 °C under a lapse rate" | 4 - follows from the stated delta-method construction in §2.4 and §2.5 | n/a (internal-evidence finding) | n/a |
| M4 | D3 | The title-level claim of validation against national life-zone maps rests on quantity agreement (sum of minima of area distributions), which cannot detect misallocation; the paper's own V4 shows allocation is the dominant disagreement component. No null benchmark shows that 63-82% exceeds what matching class frequencies alone would give. The validation supports area fidelity, not map validity. | text: §2.6 "agreement was the sum of the minima of the two area distributions" and §3.2 "almost all of the humidity disagreement was allocation (18 to 21 points) rather than quantity (3 to 6 points)" | 4 - metric definition and the paper's own decomposition | n/a (internal-evidence finding) | n/a |
| M5 | D3 | The inference that better agreement of the 1961-1990 map with the national maps is consistent with the age of their data is non-identifiable: the T minus 0.5 degree C variant of the 1991-2020 map gives essentially the same gains, so a warm bias of the classification explains the pattern equally well, and it cannot serve as support for either the change signal or the map. | figure: Figure 3, panel r06_v05_agreement_variants.png, rows 1961-1990 versus T -0.5 °C (BRA zone 80 vs 80, CRI thermal 89 vs 90, GTM zone 66 vs 65) | 4 - read directly from the heatmap values | n/a (internal-evidence finding) | n/a |
| M6 | D3 | The consistency test treats three rebuilt 1961-1990 normals as independent confirmation, but all three share the CHELSA 1991-2020 baseline and the delta construction, and TerraClimate anomalies are themselves derived from CRU TS, so two of the three products share a station base. The 62% consistent fraction, and the 7.3% consistent change built on it, overstate independent agreement. | text: §2.5 "A change was called consistent when the three products changed the zone in the same direction of both axes." | 3 - relies on the documented construction of TerraClimate (Abatzoglou et al., 2018) plus §2.4 | n/a (product-provenance fact, not a field norm) | n/a |
| M7 | D3 | Country-level attribution and consistency percentages that carry the H2 verdict (Guatemala 100%, Costa Rica 89%, Paraguay 81%, Paraguay 16% consistent) come from a 10,000-point sample; small countries may contribute only a handful of changed points, yet no counts or intervals are reported, so these national shares, which atlas users will read as findings, are unsupported. | text: §3.3 "Temperature dominated in Guatemala (100%), Costa Rica (89%), Venezuela (73%)" | 4 - arithmetic from stated sample size, area and changed-point share | n/a (internal-evidence finding) | n/a |
| M8 | D3 | Conclusion 2 misreports the Monte Carlo result: 0.64 is the mean probability that a pixel keeps its zone (with 19% of the area below 0.5), not the share of area that is stable. The misstatement inflates map reliability for the 1 km and per-unit users who bear the cost of misclassification, a premise on which the product claim depends. | text: §4 "its zone is stable under station error in 64% of the area" versus §3.2 "the probability that a pixel keeps its zone was 0.64 on average" | 5 - direct textual comparison | n/a (internal-evidence finding) | n/a |
