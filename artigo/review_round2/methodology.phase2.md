contract_role: methodology

## Dimension Scores

### D1: methodology_rigor
score: block
trigger: "A headline quantitative claim rests on an analysis whose uncertainty, validation or sensitivity is not quantified, or whose reference data are not independent of the inputs, so that the result could be an artefact of method choice and must be re-analysed before acceptance."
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

Reviewer identity (Card #2): climate-data scientist, gridded precipitation and temperature products, detection against internal variability, bootstrap inference on spatial samples. Calibration status: `NOT_CALIBRATED`.

Summary. The round-1 problems with the change analysis were addressed well: points are design-weighted, the splice was removed, products without shared stations are separated, and the belt ascent is presented as a construction. The remaining problem is in the new Q3 design. The window-agreement analysis rests on the premise that the warm bias of the map is constant across windows and therefore cancels in the change of agreement. That premise does not hold for quantity agreement, which is a non-linear function of the two area distributions: when a map is warmer than the reference, any further warming lowers agreement, and when it is cooler, warming raises it. The fall in Brazil and the rise in Colombia are what one expects from the sign of the relative bias, whatever the age of the map. Because the abstract and Conclusion 6 report the Brazilian fall as the climate change added since the map's data period, D1 is a repairable block: one re-analysis (below) would settle it. The IPCC analysis is sound in outline, but its hydric part is not set against product disagreement, as the Holdridge change is, and one country statement contradicts Figure 9c. D3 is a warn.

### S1: Design-weighted point estimates with intervals
Attribution, product consistency and the IPCC shares are now weighted and carry 95% bootstrap intervals, and the weighted changed share is checked against the map (10.9% against 11.8%).
**Evidence Anchor**: text: §2.5 "each point was weighted by the area it represents within its cell (a ratio estimator; Appendix S1)"

### S2: Equal-interval comparison inside one product
Comparing the 1990 to 2020 change with all CRU TS pairs 30 years apart ending by 1990 is the right reference for variability and removes the splice artefact.
**Evidence Anchor**: text: §3.4 "every pair of CRU TS windows 30 years apart that ends by 1990 differed in 6.4% to 8.7% of the area"

### S3: Same noise reference applied to the IPCC zones
The IPCC zone change is placed against the same CRU TS equal-interval spread, separately for the thermal part.
**Evidence Anchor**: text: §3.6 "In CRU TS, IPCC zones changed in 2.8% to 5.8% of the area between windows 30 years apart ending by 1990"

### S4: Separate T-only and P-only classifications
Classifying each window with only its temperature or only its precipitation is a clean way to see which axis drives the change in agreement.
**Evidence Anchor**: text: §2.9 "with its temperature and precipitation, with its temperature only and with its precipitation only"

### W1: A constant bias does not cancel in the change of quantity agreement
**Problem**: Quantity agreement Σ min(pᵢ, qᵢ) is not additive in the bias. If the present map is warmer than the national map, every warmer window lowers agreement and every cooler window raises it; if it is cooler, the reverse. The direction and size of the change of agreement across windows therefore depend on the sign and size of the relative bias, not only on the change of climate since the map's data period. The manuscript itself shows the two signs: Brazil falls after 1990 and Colombia rises. In round 1, a map cooled uniformly by 0.5 °C gave the same gain as the 1961-1990 map, which already showed that the two explanations cannot be separated with this metric.
**Evidence Anchor**: text: §2.9 "so it shifts the level of agreement but not its change between windows"
**Why it matters**: The abstract and Conclusion 6 report the 8-point fall in Brazil as the part of the disagreement added by climate change since the map's data period. Under the alternative, the same fall means only that the national map is cooler than the present climate, for any reason.
**Suggestion**: Compute agreement against a uniform temperature offset (for example −1.0 to +0.5 °C in steps of 0.1 °C, applied to the 1991-2020 map) and plot it against the mean CRU TS temperature anomaly of each window. If the window curve lies on the offset curve, the windows add nothing beyond "the national map is cooler than today". A window curve that peaks inside the data period, beyond the offset curve, would support an age signal. Report the result for Brazil, Argentina and Colombia, and reword §2.9, §3.6, the abstract and Conclusion 6 to match.
**Severity**: Critical
**Confidence**: 4 — follows from the definition of the metric and from the opposite signs reported for Brazil and Colombia

### W2: The windows before 1990 cannot date the map
**Problem**: In CRU TS, windows ending from 1930 to 1990 differ from 1961-1990 by at most 0.5% warmer area (Figure 6a). Agreement can therefore only be flat across them, whatever the data period of the map. Flat agreement from 1935 to 1990 does not show that the map belongs to that period; it shows that the climate did not move much before 1990.
**Evidence Anchor**: text: §3.6 "In Brazil, agreement with the national map was stable for every window ending from 1935 to 1990"
**Why it matters**: The design has no power to locate the data period of a map within 1930 to 1990, which is the period of all national maps but the Argentine temperature.
**Suggestion**: State this limit in §2.9 and §3.6; restrict the claim to "the national map is closer to the pre-1990 climate than to the present one".
**Severity**: Major
**Confidence**: 4 — read from Figure 6a and Figure 9a

### W3: The humidity series is not free of the warm bias
**Problem**: The humidity province depends on R = PET/P, and PET follows biotemperature (eq. 2). The P-only classification uses the 1991-2020 temperature, so its humidity provinces carry the same warm bias as the map.
**Evidence Anchor**: text: §2.9 "the precipitation-only series is free of it"
**Why it matters**: The P-only curves are used to argue that the humidity axis shows no age signal; that reading is affected by the same bias interaction as W1.
**Suggestion**: Replace "free of it" by "has a constant temperature"; note that the bias enters through PET.
**Severity**: Minor
**Confidence**: 5 — follows from eq. 2 and eq. 3

### W4: The hydric IPCC change is not set against product disagreement
**Problem**: For the Holdridge change, the hydric part is compared with the difference between CRU TS and TerraClimate and with the three-product consistency. For the IPCC zones, which change mostly by moisture class (5.6% of 7.1%), only the CRU TS window spread is given. No product consistency is reported.
**Evidence Anchor**: text: §3.6 "5.6% changed moisture class, mainly between tropical moist and tropical wet or dry"
**Why it matters**: Conclusion 6 recommends recomputing inventory zones on the basis of a change that is mostly hydric, the component the paper elsewhere calls uncertain.
**Suggestion**: Report the IPCC change with each product's anomaly (TerraClimate, CRU TS, ERA5-Land, GPCC) and the share reproduced by the three products without shared gauges, as in §3.4.
**Severity**: Major
**Confidence**: 4 — absence verified in §2.9 and §3.6

### W5: Country statement contradicts Figure 9c
**Problem**: The text says Brazil had the largest IPCC change overall (9.6%), but Figure 9c shows Venezuela at about 12% and Bolivia at about 10%. The Venezuelan interval spans roughly 0% to 27%.
**Evidence Anchor**: text: §3.6 "Brazil the largest change overall (9.6%, 8.4% hydric)"
**Why it matters**: A direct inconsistency between text and figure; the wide intervals also mean no country ranking is supported.
**Suggestion**: Report country values with intervals and drop rankings where intervals overlap; or say "the largest among countries with an interval narrower than X".
**Severity**: Major
**Confidence**: 5 — direct comparison of text and Figure 9c

### W6: FAO and IPCC estimates come from different estimators
**Problem**: FAO level I change (9.4%) is computed from the whole 1 km map without interval; IPCC change (7.1%, 5.0 to 9.0) from weighted points. The paired bars in Figure 9c compare them directly.
**Evidence Anchor**: text: Figures, item 9 "FAO level I (left, whole map) and in the IPCC climate zones (right, hatched, design-weighted points with 95% interval)"
**Why it matters**: The weighted point share of Holdridge change was 10.9% against 11.8% on the map, so the estimator alone can shift the comparison by about one point.
**Suggestion**: Compute FAO level I at the same weighted points (with interval) and report it next to the map value.
**Severity**: Minor
**Confidence**: 4 — from §2.5 and the caption

### W7: The Colombian rise is reported but not explained
**Problem**: Zone agreement in Colombia rose from 72% to 80% after 2000. The text rules out station scarcity but gives no explanation; under W1 it is expected if the present map is cooler or drier than the national map on the relevant axis.
**Evidence Anchor**: text: §3.6 "In Colombia, zone agreement rose from 72% for windows ending up to 1990 to 80% after 2000"
**Why it matters**: The rise is the strongest internal evidence that the metric tracks relative bias rather than age.
**Suggestion**: Report the Colombian T-only and P-only series and state which axis drives the rise; give the station counts in the SI, since the text asserts them.
**Severity**: Minor
**Confidence**: 3 — inference from the metric; Colombian axis series not shown

Questions for authors: Does the bootstrap resample points only, or also the national area table? Is the 2020 window identical to the map by construction (CRU TS anomaly relative to its own 1991-2020 normal)? If so, say so in the caption of Figure 9.

Methodological fallacies check. Non-identifiability of age versus bias in quantity agreement (W1). Low-power reference period (W2). No p-hacking pattern detected.

## Arithmetic Receipts

no_recomputable_statistics: Checked Abstract, §2.9, §3.4, §3.6 and §4. Statistics are area shares, quantity agreement percentages and bootstrap intervals; there are no t, F, chi-square or z statistics with df and no means of discrete-scale data. Additive identities were checked by hand: 1.5% + 5.6% = 7.1% (IPCC), 4.7% + 4.7% = 9.4% (FAO level I), 84% − 76% = 8 points (Brazil zone). No p_from_test_statistic, grim, grimmer or n_from_df procedure applies.
