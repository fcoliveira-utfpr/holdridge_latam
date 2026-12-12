contract_role: methodology

## Dimension Scores

### D1: methodology_rigor
score: block
trigger: "A headline quantitative claim rests on an analysis whose uncertainty, validation or sensitivity is not quantified, or whose reference data are not independent of the inputs"
block_class: repairable

### D2: domain_accuracy
score: not_assessed

### D3: argumentative_coherence
score: warn
trigger: "Some claims overreach modestly, some numbers are reported inconsistently"

### D4: cross_disciplinary_relevance
score: not_assessed

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

criteria_binding_unavailable

Reviewer identity (Card #2): spatial statistician and climatologist, gridded-climate validation, trend detection, delta-method downscaling. Paradigm: quantitative geospatial classification and change detection. Calibration status: `NOT_CALIBRATED`.

Summary. The map production chain (CHELSA normals, an explicit biotemperature formula, a station-calibrated frost model, a Python/Earth Engine parity test) is described in enough detail to reproduce, and the trend design follows current good practice. The numbers I could cross-check (V5 against the agreement heat map, area shares, per-decade conversions, 0.62 x 11.8% = 7.3%) agree. The weak part is the change analysis. Several headline results come from designs whose uncertainty or independence the manuscript does not establish. The "three-product" consistency test uses products that are not independent. The moving-normals series splices CRU TS onto TerraClimate exactly where the early and recent periods are compared. The moving-normals and attribution shares come from a boundary-heavy point sample that appears not to be area-weighted. The Monte Carlo error model shifts class areas systematically. The belt-ascent estimate is largely fixed by how the 1961-1990 normal is built. None of these alone invalidates the map, but together they leave the change claims (H1, H3, H5 and the main conclusion) under-supported until they are re-analysed. That is why D1 is a repairable block. D3 is a warn because a few claims overreach and a few numbers are inconsistent. The core argument holds together otherwise.

### S1: Validation numbers are internally consistent and traceable
Every V5 value quoted in the Abstract and in §3.2 (Colombia 97/82/80, Costa Rica 85/95/82, Guatemala 96/73/63, Brazil 77/85/76, the 1961-1990 rows and the Argentine frost-rule rows) matches the agreement heat map cell by cell.
**Evidence Anchor**: figure: Figure 3 panel r06_v05_agreement_variants.png, rows main 1991-2020, 1961-1990 and frost critical line

### S2: Trend testing follows current good practice for gridded fields
Serial-correlation-corrected Mann-Kendall, Sen slopes and Benjamini-Hochberg FDR control (citing Wilks 2016) avoid the usual overstatement of per-pixel significance.
**Evidence Anchor**: text: §2.4 "Mann-Kendall test with the Hamed-Rao correction for serial correlation"

### S3: Implementation verified across platforms
The Earth Engine port was tested against the reference implementation at 10,000 points. Reproducibility checks of this kind are rare in this literature.
**Evidence Anchor**: text: §3.2 "The Earth Engine and Python implementations agreed at 100% of the 10,000 points for zone, region and belt (V3)."

### S4: Classification-rule sensitivity is reported, not hidden
The frost rule, the frost threshold, PET formulation, hourly biotemperature and hexagon assignment are all varied, and their area effects are reported, including the large ones.
**Evidence Anchor**: text: §3.1 "Replacing it by the critical temperature line changes the zone of 18% of the domain"

### S5: Raw change is separated from a data-uncertainty-filtered change
Reporting a consistent change fraction next to the raw fraction is the right design idea, even though its execution needs work (W1).
**Evidence Anchor**: text: §3.5 "The consistent change is therefore about 7.3% of Latin America, against 11.8% of raw change."

### S6: Honest statement of untestable hypotheses
The authors say plainly that H4 cannot be tested with area-only reference data instead of forcing a verdict.
**Evidence Anchor**: text: §3.2 "H4 could not be tested formally, because the published tables give areas and not locations"

### S7: Spatial dependence handled in the functional validation
Effect sizes (epsilon squared) are reported with spatial block bootstrap intervals rather than naive p-values.
**Evidence Anchor**: text: §2.6 "by Kruskal-Wallis ε² with a spatial block bootstrap"

### W1: The "three-product" consistency test uses products that are not independent
**Problem**: The 1961-1990 normal is rebuilt from TerraClimate, ERA5-Land and CRU TS, and a change is called consistent when all three agree. TerraClimate's monthly anomalies are themselves derived mainly from CRU TS (plus JRA-55), so agreement between TerraClimate and CRU TS is partly built in. ERA5-Land precipitation is not constrained by gauges. In effect the test has about two semi-independent sources, not three. That probably makes the 62% "consistent" share (and the 7.3% consistent change) too optimistic for temperature. It also makes the precipitation result hard to interpret.
**Evidence Anchor**: text: §2.5 "A change was called consistent when the three products changed the zone in the same direction of both axes."
**Why it matters**: H5 and the 7.3% headline figure rest on this test.
**Suggestion**: State the dependence of TerraClimate on CRU TS. Add at least one station-based product that is independent for precipitation (e.g. GPCC Full Data, or CHIRPS from 1981 for a shorter-baseline check) and one more temperature source (e.g. Berkeley Earth). Report the consistent fraction for each pair of products, not only for all three.
**Severity**: Major
**Confidence**: 4 — core expertise: provenance of gridded climate products

### W2: Moving normals splice CRU TS onto TerraClimate exactly where early and recent change are compared
**Problem**: Windows ending before about 1960 use CRU TS anomalies at 0.5 degrees. The 1961-1990 reference and all later windows use TerraClimate. So the about 15% early difference from 1961-1990 combines real interdecadal variability with the CRU-versus-TerraClimate difference. Section 3.5 shows that this product difference is itself large for precipitation, and the early difference is almost all hydric. The main conclusion compares this mixed quantity with a TerraClimate-only recent difference and calls the recent change larger and different in kind. Also, two single epoch differences are not a measure of "variability". No distribution of 30-year-to-30-year differences is estimated.
**Evidence Anchor**: text: §2.4 "with CRU TS anomalies (0.5°) until 1957 and TerraClimate afterwards, both relative to their own 1991-2020 normal"
**Why it matters**: This underpins the main conclusion in the Abstract and conclusion 5.
**Suggestion**: Run the whole 1930-2024 series with CRU TS alone (and, after 1958, with TerraClimate alone) and show both curves. Quantify the CRU-TerraClimate difference over the overlap years 1958-1990 as a noise floor. Express early variability as the spread of pairwise differences between non-overlapping early windows. Restrict the main-conclusion wording to what survives.
**Severity**: Major
**Confidence**: 4 — core expertise: homogeneity of long gridded series

### W3: Point-sample shares reported as area shares (Figure 7 and attribution)
**Problem**: The moving normals, time of emergence, attribution and consistency analyses use 10,000 points stratified by zone, and these over-represent zone boundaries (17.5% of points changed versus 11.8% of the map, §3.6). Figure 7 labels its y-axis as "area" percent. Yet the black curve at the window ending 2020 (that is, 1991-2020 versus 1961-1990) reads about 17-18%, not the map's 11.8%. So the 20.6% (2024 window), the about 15% early difference and the 12.9% emergence figure appear to be unweighted point shares that overstate area by roughly 1.5 times. They are not comparable with the 11.8% map figure, yet conclusion 5 puts them side by side. The Methods do not say whether the attribution shares (50/35/13%) and the 62% consistency share are area-weighted. Section 3.6 calls them "shares of the mapped change", which is ambiguous.
**Evidence Anchor**: figure: Figure 7 (atlas/en/fig_normales.png), left panel, black any-change curve at the window ending 2020 at about 17-18% versus 11.8% in Figure 4 for the same pair of normals
**Why it matters**: Several headline percentages in §3.3-3.5 and the conclusions may be biased in size, and the reader cannot tell which are.
**Suggestion**: Weight each point by the inverse of its stratum sampling probability (area of the zone stratum divided by the points drawn). Report weighted shares with bootstrap intervals. Check that the weighted window ending 2020 reproduces the 11.8% map value.
**Severity**: Major
**Confidence**: 4 — inferred from the figure value matching the stated 17.5% point share; author code not inspected

### W4: Monte Carlo error model shifts class areas, so P(same zone) mixes bias with dispersion
**Problem**: In the Monte Carlo area panels, the map area lies outside the 95% interval of the simulations for several classes. T7 is lower in the simulations and T6 higher. Perhumid is much higher in the simulations and humid lower. Mean-zero perturbations should leave areas roughly unbiased. Two mechanisms would explain the shift. First, if ln P is perturbed with N(0, 0.25), mean precipitation rises by exp(0.25²/2) - 1 ≈ 3.2%. Second, the non-linear biotemperature correction above 24 °C lowers expected biotemperature under symmetric temperature noise. Either way, the reported keep-zone probability (0.64) and the "19% of area below 0.5" combine a systematic shift with genuine uncertainty. The ln P field also has no spatial structure at about 4 km, so the noise is independent from pixel to pixel. That inflates per-pixel instability, and its relation to the station-scale residual variance (which includes representativeness error) is not shown.
**Evidence Anchor**: figure: Figure 3 panel r07_v09_monte_carlo.png, right-hand area bars, map area outside the Monte Carlo 95% CI for T7, T6, perhumid and humid
**Why it matters**: Map uncertainty is a headline validation result (conclusion 2), and it is interpreted as a lower bound on certainty.
**Suggestion**: Use mean-preserving multiplicative noise for precipitation (mean of ln P perturbation = -σ²/2). Report the area bias separately from dispersion. Justify the spatial structure of the ln P field at map resolution, or remove the nugget part attributable to representativeness, and show the sensitivity of P(same zone) to that choice.
**Severity**: Major
**Confidence**: 4 — core expertise: geostatistical simulation; mechanism partly inferred

### W5: Validation against national maps is quantity-only, without a baseline, yet presented as agreement
**Problem**: Agreement with the national maps is the sum of minima of two area distributions. Two maps can reach 100% on this measure with no spatial overlap at all. There is no reference value showing what a naive or coarse map would score (for example the 0.5-degree global Holdridge map, a map with zones shuffled within each country, or the WorldClim-based reclassification of V4). So 63-82% cannot be judged as good or poor. The same heat map shows that the nearest-centroid hexagon rule or a uniform -0.5 °C shift change agreement by 4-17 points. That makes the improvement of the 1961-1990 map over the 1991-2020 map (3-4 points) too small to support the reading that the national maps reflect older data. Conclusion 2 drops the word "quantity" and states the map "agrees with the national life-zone maps".
**Evidence Anchor**: text: §2.6 "agreement was the sum of the minima of the two area distributions"
**Why it matters**: Validation against the national maps is in the title and is presented as the main validation within the system itself.
**Suggestion**: Report quantity agreement for one or more null or reference maps. Where any national map is available as a scanned image, georeference it for at least one country and compute allocation agreement (Pontius quantity/allocation split), even on a sample. Keep "quantity agreement" in the conclusions. Give the 1961-1990 versus 1991-2020 difference with an uncertainty (e.g. from the V9 realizations) before interpreting it.
**Severity**: Major
**Confidence**: 4 — core expertise: map comparison statistics

### W6: Belt ascent is largely set by how the 1961-1990 normal is built, and its intervals ignore input uncertainty
**Problem**: The 1961-1990 normal is CHELSA plus a smooth 0.1-degree TerraClimate anomaly. A belt's elevation shift is therefore close to the anomaly divided by the lapse rate implicit in CHELSA. Its agreement with the 0.3-0.45 °C over 6 °C/km expectation is close to an identity, not an independent confirmation of H3. The median elevation of a belt also responds to hypsometry: area gained and lost at the two edges at different slopes can move the median without the limits moving the same amount. The block bootstrap with 0.5-degree longitude blocks inside 1-degree latitude bands probably resamples only a few blocks across the narrow Andes, which understates the intervals. The intervals carry no uncertainty from the anomaly product. Mexico/Central America (108 m) implies about 0.65 °C, outside the stated expectation, and this is not discussed.
**Evidence Anchor**: text: §3.3 "agree with the expected rise for a warming of 0.3 to 0.45 °C under a lapse rate of 6 °C km⁻¹" and §2.5 "blocks of 0.5° of longitude (500 replicates)"
**Why it matters**: H3 and conclusion 4 are presented as detected observed ascent.
**Suggestion**: Present the ascent as a consequence of the anomaly field and say what independent information it adds. Estimate limit elevations directly (e.g. the elevation where the belt boundary is crossed along each slope transect) rather than belt medians. Report how many blocks each band contains. Add product spread (TerraClimate, ERA5-Land, CRU TS anomalies) to the intervals. Explain the larger Mexican value.
**Severity**: Major
**Confidence**: 4 — core expertise: delta-method downscaling

### W7: Delta-method choices for 1961-1990 are not tested
**Problem**: The precipitation ratio uses a 10 mm floor and a clip to [0.25, 4]. Both can create or suppress humidity-province changes in arid and seasonal regions, where much of the "drier" change sits. Frost in 1961-1990 reuses the 1991-2020 bias field, but the text does not say where the 1961-1990 minimum temperature comes from.
**Evidence Anchor**: equation: eq. 4, the 10 mm floor and the clip bounds 0.25 and 4
**Why it matters**: The change fraction in arid and seasonal zones could be partly an artefact of these constants.
**Suggestion**: Report the change fraction for floors of 1, 10 and 30 mm and without clipping. State the source of the 1961-1990 minimum temperature.
**Severity**: Minor
**Confidence**: 4 — core expertise: delta-method downscaling

### W8: Diagonal banding in the Monte Carlo probability and entropy maps
**Problem**: Straight diagonal stripes cross Paraguay, southern Brazil and northern Argentina in both V9 maps. That pattern is typical of an artefact in the random-field generator (e.g. too few turning bands, or tile seams), not of climate error structure.
**Evidence Anchor**: figure: Figure 3 panel r07_v09_monte_carlo.png, left and middle maps, diagonal bands over Paraguay, southern Brazil and northern Argentina
**Why it matters**: The probabilities are locally distorted, and the frost-boundary region is where the paper's own sensitivity analysis is most fragile.
**Suggestion**: Find and fix the generator artefact (check the field's empirical variogram in several directions), then regenerate the map statistics.
**Severity**: Minor
**Confidence**: 3 — visual inference; generator not inspected

### W9: Some reported numbers are internally inconsistent
**Problem**: (a) Belt shares sum to 102.0% (79.1 + 9.7 + 13.2). (b) Section 2.5 defines the change categories as mutually exclusive (thermal first, otherwise humidity), but §3.3 says they overlap, and the shares sum to 13.0% against 11.8%. (c) Conclusion 2 turns a mean keep-zone probability of 0.64 into "stable ... in 64% of the area".
**Evidence Anchor**: text: §3.1 "the basal belt covers 79.1%, the premontane belt 9.7% and the belts from lower montane to nival 13.2% together"; §3.3 "(the thermal and humidity categories overlap)"; §4 "its zone is stable under station error in 64% of the area"
**Why it matters**: Readers cannot reconcile the figures, and conclusion 2 misreports a statistic.
**Suggestion**: Recompute the belt shares. Align the definition of change categories in §2.5 with the reporting in §3.3. Rephrase conclusion 2 as a mean probability, or report the area with a probability of at least 0.5.
**Severity**: Minor
**Confidence**: 5 — direct arithmetic on reported values

### W10: Frost cross-validation accuracy lacks a no-information baseline
**Problem**: 89.7% correct frost/no-frost classification (97.6% in Brazil) cannot be judged without the share of frost-free stations. If most stations are frost-free, a constant classifier scores similarly.
**Evidence Anchor**: text: §2.3 "the frost/no-frost classification was correct at 89.7% of the stations"
**Why it matters**: The frost rule changes up to 18% of the domain, so its skill matters.
**Suggestion**: Report class prevalence and balanced accuracy or kappa, restricted to stations near the 0.5 days per year threshold.
**Severity**: Minor
**Confidence**: 4 — standard classification-skill reporting

### W11: Trend inference relies on a single product with uneven station support
**Problem**: All 1981-2024 trends use TerraClimate only, and the authors note weaker trends where stations are sparse. A Pettitt change point on a series that already has a monotonic trend will usually be "significant" and does not show a step change.
**Evidence Anchor**: text: §3.4 "the share of significant cells was small in Bolivia, Ecuador and Peru, where TerraClimate has fewer stations"
**Why it matters**: The 88% significant area and the 2008 and 2011 change points may partly reflect the product or the test.
**Suggestion**: Repeat the trend maps with ERA5-Land, and report the agreement of significant cells. Apply Pettitt to the detrended series, or drop the change-point claim.
**Severity**: Minor
**Confidence**: 4 — core expertise: trend detection

### W12: Climate-velocity comparison is not like-for-like
**Problem**: The 5.6 km per decade median velocity is compared with Loarie et al. (2009), whose estimate is global, for a future scenario, and on a different grid. Velocity depends strongly on the resolution of the spatial gradient.
**Evidence Anchor**: text: §3.3 "above the global estimate of Loarie et al. (2009) for the present climate"
**Why it matters**: The comparison suggests faster-than-global shifts without a common basis.
**Suggestion**: Compute velocity at the resolution of the reference, or drop the comparison. State the grid on which the gradient was taken.
**Severity**: Minor
**Confidence**: 3 — adjacent expertise

### W13: Figure 8 does not show what §3.5 cites it for
**Problem**: Section 3.5 cites Figure 8 for the 97%/67%/62% consistency shares. The file listed for Figure 8 shows the direction rose, Holdridge-space vectors and time to the next limit. No figure in the set displays the product-consistency result.
**Evidence Anchor**: text: Figures list, item 8 "Attribution and consistency of change across products"
**Why it matters**: The H5 result cannot be checked visually.
**Suggestion**: Add a consistency panel (by country and by kind of change). Move r11 to its own figure or to the supplement, with a matching caption.
**Severity**: Minor
**Confidence**: 5 — direct comparison of caption and figure

Questions for authors: Is the 1961-1990 Tmin delta taken from TerraClimate? Are the attribution and consistency shares area-weighted? How many 0.5-degree blocks fall in a typical Andean 1-degree band?

Methodological fallacies check. Circularity, partial: belt ascent versus expected lapse-rate rise (W6). Dependent "independent" replicates (W1). Sampling-weight neglect (W3). No p-hacking pattern detected; multiple testing is controlled.

## Arithmetic Receipts

no_recomputable_statistics: Checked Abstract, §2.3-2.6, §3.1-3.6 and Conclusions. The only p-values are two Pettitt change-point p values reported without a test statistic or df (§3.4). Other statistics are agreement percentages, kappa, Kruskal-Wallis epsilon squared, Spearman rho, Cramér's V, Sen slopes and bootstrap intervals, with no t, F, chi-square or z with df, and no means of discrete-scale data. No p_from_test_statistic, grim, grimmer or n_from_df procedure applies.
