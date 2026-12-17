contract_role: eic
## Dimension Scores

### D1: methodology_rigor
score: not_assessed

### D2: domain_accuracy
score: not_assessed

### D3: argumentative_coherence
score: not_assessed

### D4: cross_disciplinary_relevance
score: not_assessed

### D5: writing_and_structure
score: warn
trigger: "inconsistent numbers or terminology between sections, an abstract that under- or over-states results"

### D6: venue_fit_and_contribution
score: warn
trigger: "the significance for the broader readership is asserted rather than shown"

## Review Body

criteria_binding_unavailable

Reviewer identity: Senior Associate Editor of Global Ecology and Biogeography, biogeographer working on macroecological climate and vegetation classifications (Reviewer Configuration Card #1). The venue is judged from its readership viewpoint only; no claim of alignment with formal journal criteria is made.

Overall signal for the synthesizer: Minor Revision. Confidence: 4. Calibration status: `NOT_CALIBRATED`.

Summary. The round-1 revision turned a regional map report into a paper with a general question (thermal versus hydric change in a climate classification) and a defensible answer: the robust part is thermal. That framing suits this readership. The new Q3 adds two things: a moving-window test of how old the national maps are, and a translation of the change into the FAO and IPCC zones used in inventories. The second part is the more transferable; it shows that how a zone scheme is drawn decides how much "robust" change it registers. The first is interesting but rests on two countries and is phrased more strongly in the Conclusions than in §3.6. The manuscript is now dense. Section 3.6 alone carries more than twenty numbers, and the abstract's Results paragraph has grown to the point where its last sentence joins three unrelated findings. These are fixable problems of composition, not of substance, so D5 and D6 are warns.

### S1: The title question is answered, and the answer is general
The thermal and hydric split, set against product disagreement and early-century variability, gives a transferable result that GEB readers working with any climate classification can use.
**Evidence Anchor**: text: Abstract "The robust part of the observed change in Holdridge life-zone climate is thermal."

### S2: Q3 links the result to zone schemes used outside ecology
Showing that the IPCC zones register less of the thermal change than Holdridge level I because of their fixed precipitation thresholds is a new and useful observation.
**Evidence Anchor**: text: §3.6 "Holdridge level I, whose rows are set by biotemperature, carries more of the robust thermal change than the IPCC zones"

### S3: Construction effects are now stated rather than hidden
The belt-ascent result is explicitly described as a consequence of the anomaly field, which removes the main circularity concern of round 1.
**Evidence Anchor**: text: §2.5 "It was measured to show how the anomaly translates into belt limits over real relief, not as an independent detection."

### W1: The abstract's Results paragraph overloads its last sentence
**Problem**: The last sentence of the Results joins the Brazilian window result, FAO level I and the IPCC zones with a semicolon, without saying what the reader should take from them. The Argentine result, which is null, is absent, which makes the Brazilian one look general.
**Evidence Anchor**: text: Abstract "Agreement with the Brazilian national map was stable for windows ending up to 1990 and then fell by 8 points;"
**Why it matters**: The abstract is the only part many GEB readers will see; Q3 should read as a finding with its scope, not a list.
**Suggestion**: Split into two sentences: one on the national maps (Brazil fell by 8 points; Argentina showed no change beyond the bootstrap interval), one on inventory zones (FAO level I 9.4%, IPCC 7.1%, thermal 1.5%).
**Severity**: Minor
**Confidence**: 5 — direct reading

### W2: Conclusion 6 states the age result more strongly than §3.6
**Problem**: Section 3.6 ends by saying the disagreement with the present map is "mostly method and data, not age". Conclusion 6 opens with a general statement that the national maps describe the climate of their data. The two messages pull in different directions.
**Evidence Anchor**: text: §4 item 6 "The national maps describe the climate of their data: in Brazil, agreement with the national map was stable"
**Why it matters**: A reader of the Conclusions alone would take away the opposite of the qualified result in the text.
**Suggestion**: Reword Conclusion 6 to match §3.6: in Brazil the climate has moved away from the map's data period by an amount visible in the agreement; elsewhere the disagreement is mainly method and data.
**Severity**: Major
**Confidence**: 4 — comparison of two passages of the manuscript

### W3: The general significance of Q3 is asserted rather than shown
**Problem**: The Introduction motivates Q3 by the use of national and inventory maps, but the Discussion does not say what a reader outside Latin America should conclude, for example that any fixed-threshold zone scheme will register mainly hydric change in the tropics.
**Evidence Anchor**: text: §1 "(Q3) How far has the climate moved from that of the national maps and from the zones used to stratify greenhouse-gas inventories?"
**Why it matters**: GEB readers will ask what transfers beyond the case study.
**Suggestion**: Add one or two sentences in §3.6 generalising the FAO/IPCC comparison: the share of robust (thermal) change a scheme registers depends on whether its thermal limits are in biotemperature or fixed temperature, and on whether its tropical classes are split by fixed precipitation.
**Severity**: Minor
**Confidence**: 4 — editorial judgement

### W4: Density of §3.6 and of Figure 9c
**Problem**: Section 3.6 has two paragraphs with more than twenty percentages; Figure 9c mixes a whole-map estimate (FAO, left bars) and a point estimate with intervals (IPCC, right bars) in one panel, which invites a direct comparison the estimators do not support.
**Evidence Anchor**: figure: Figure 9c (fig9_map_age.png), paired bars per country, FAO level I solid without interval and IPCC hatched with 95% interval
**Why it matters**: The figure is the main visual of Q3, and readers will compare bar heights directly.
**Suggestion**: Move the per-country percentages of §3.6 paragraph 2 to the figure and a table in the SI; note in the caption that the FAO bars come from the 1 km map and the IPCC bars from the weighted points.
**Severity**: Minor
**Confidence**: 4 — reading of figure and caption

### W5: Placeholders and journal template remain
**Problem**: Co-authors, the library DOI, the Zenodo DOI, the app URL and a pending Elsen et al. figure are still placeholders.
**Evidence Anchor**: text: §3.3 "For Latin America, their changed share was [PENDENTE: recorte latino-americano de Elsen et al. (2022)]."
**Why it matters**: The paper cannot be submitted with unresolved placeholders.
**Suggestion**: Fill or delete each placeholder; if the Latin American subset of Elsen et al. (2022) cannot be computed, remove the sentence.
**Severity**: Minor
**Confidence**: 5 — direct reading

Questions for authors: Is the website section (§2.8, §3.8) needed in the main text, or could it move to the SI with one sentence kept in Data availability?
