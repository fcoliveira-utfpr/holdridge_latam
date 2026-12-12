# Editorial Decision Package

## Calibration Resolution

`calibration_status: NOT_CALIBRATED`

Current runtime boundary: this package is not upgraded from a candidate or prose-named profile. `PROFILE_MEASURED` remains unavailable until a closed profile artifact and replay validator bind the exact target fields to the actual completed-panel `execution_topology_sha256`.

## Mechanical Synthesis (sprint contract reviewer/reviewer_full/v2)

Criteria binding: all five cards disclose `criteria_binding_unavailable`. The target journal (Global Ecology and Biogeography) was confirmed by the author, but no criteria manifest was resolved, so this package makes no claim of alignment with the journal's formal criteria.

Step 1, role-scoped scoring matrix (assessed eligible seats only):

| Dimension | Priority | Eligible seats | Assessed scores | Worst |
|---|---|---|---|---|
| D1 methodology_rigor | mandatory | methodology | methodology=block (repairable) | block |
| D2 domain_accuracy | mandatory | domain | domain=block (repairable) | block |
| D3 argumentative_coherence | mandatory | da, methodology | da=block (repairable), methodology=warn | block |
| D4 cross_disciplinary_relevance | high | perspective | perspective=warn | warn |
| D5 writing_and_structure | normal | eic | eic=warn | warn |
| D6 venue_fit_and_contribution | mandatory | eic | eic=warn | warn |

Step 2, failure conditions:
- F1 (any mandatory dimension has a fatal block): no fatal block on D1, D2, D3 or D6. Not fired.
- F2 (any mandatory dimension scores 'block', quantifier any): D1, D2 and D3 each have an assessed block. Fired.
- F3 (two or more mandatory dimensions score 'warn' or worse, quantifier majority): D1 (n=1, owner block), D2 (n=1, owner block), D3 (n=2, both seats warn or worse), D6 (n=1, owner warn) all hold. Fired.
- F4 (any high-priority dimension scores 'block'): D4 is warn. Not fired.
- F5 (any dimension scores 'warn' or worse): fired.
- F0 (every dimension scores 'pass'): not fired.

Step 3, precedence: the highest-severity fired condition is F2 (severity 90), action major revision.

dimension_verdicts: [D1=block, D2=block, D3=block, D4=warn, D5=warn, D6=warn]
fired_conditions: [F2, F3, F5]
da_critical_adjudications: [C1=VALIDATED]
editorial_decision=major_revision

## Review Panel Provenance (#540/#740)

Artifact: `provenance.json` (`review-panel-provenance/1.0`, replay-validated PASS; `execution_topology_sha256` ad26ca82216010e9ee1892fb6e43b08702eefecce51bc36d2c2b11ab7d8b3b07).

| Axis | Value |
|---|---|
| role_separated | true |
| fresh_context (scope `within_panel_attempt_only`) | true |
| blind_to_peer_outputs | true |
| model_family_distinct | false |
| provider_distinct | false |
| human_distinct | false |

Correlated-error disclosure: all model-executed review seats used one model family; role separation does not remove correlated-error risk. No independence claim is computed from personas.

## Part 1: Editorial Decision Letter

Dear Author(s),

Thank you for submitting your manuscript titled "Holdridge life zones of continental Latin America at 1 km, validated against national life-zone maps, and their observed shifts since 1961" for consideration in Global Ecology and Biogeography. Your manuscript has been reviewed through five role-separated review seats, including a Journal-Fit Reviewer role. Their execution provenance is reported above and is not reduced to a binary independence claim.

### Decision: Major Revision

### Consensus Analysis

#### Points of Agreement (Consensus)
- [CONSENSUS-3] The validation against national maps is an area (quantity) comparison without a null or reference baseline and cannot test location; the title and Conclusion 2 present it as validation of the map (EIC W8, R1 W5, R2 W4; R3 silent; DA M4 reports the same sub-claim) — SC-7
- [CONSENSUS-3] The comparison of climate velocity with Loarie et al. (2009) is not like-for-like and its value is unconfirmed (EIC W10, R1 W12, R2 W5; R3 silent) — SC-23

#### Below the Consensus Bar (#1100)
- [CORROBORATED] EIC, R2 — The Abstract main conclusion says change runs mainly along humidity limits in the lowlands, which contradicts the attribution results and reads as rainfall change — SC-1
  - DA-corroborated: the DA reports the same sub-claim (C1). The DA is not an independent seat and does not change the count.
- [CORROBORATED] EIC, R1 — The claim that change exceeds early twentieth-century variability is not supported as made: early windows differ by about 15%, and the moving normals splice CRU TS onto TerraClimate in 1957 — SC-2
  - DA-corroborated: the DA reports the same sub-claim (C1).
- [CORROBORATED] R1, R2 — The belt ascent agrees with warming divided by the lapse rate largely by construction of the 1961-1990 normal; intervals ignore input-product uncertainty — SC-5
  - DA-corroborated: the DA reports the same sub-claim (M3).
- [CORROBORATED] EIC, R2 — The belt ascent and lowland change are not compared with observed upslope shifts of trees, treelines or vegetation, nor discussed for their biotic implications — SC-6
- [CORROBORATED] R2, R3 — The title and conclusions present a change of bioclimatic class as an ecological shift of life zones — SC-9
- [CORROBORATED] EIC, R1 — Area shares of the altitudinal belts do not add up (79.1 + 9.7 + 13.2 > 100; Figure 2 gives 11.2%) — SC-15
- [CORROBORATED] R1, R3 — Diagonal banding in the Monte Carlo probability and entropy maps — SC-17
- [CORROBORATED] R2, R3 — Intended users, uses, and regions left weakly validated are not stated — SC-30b
- [SINGLE-REVIEWER] R1 — Point-sample shares (moving normals, emergence, attribution, consistency) are reported as area shares without design weights — SC-3
  - DA-corroborated: the DA reports the same sub-claim (M1).
- [SINGLE-REVIEWER] R1 — The three-product consistency test uses products that are not independent (TerraClimate anomalies derive from CRU TS) — SC-4
  - DA-corroborated: the DA reports the same sub-claim (M6).
- [SINGLE-REVIEWER] R1 — Conclusion 2 turns a mean keep-zone probability of 0.64 into "stable in 64% of the area" — SC-14
  - DA-corroborated: the DA reports the same sub-claim (M8).
- [SINGLE-REVIEWER] R1 — Change categories defined as exclusive in §2.5 but reported as overlapping in §3.3 — SC-16
- [SINGLE-REVIEWER] EIC — The general biogeographic question is not framed for the journal's readership — SC-19
- [SINGLE-REVIEWER] EIC — Figure 3 is not composed and the validation figure mixes sensitivity with validation — SC-12
- [SINGLE-REVIEWER] EIC — Too many analyses for one article; "Six validation lines" versus V1 to V10 — SC-20
- [SINGLE-REVIEWER] EIC — Article type undecided and bracketed placeholders remain — SC-36
- [SINGLE-REVIEWER] R2 — The 0.5 frost-day rule, which decides 18% of the map, is not justified against the critical temperature line — SC-21
- [SINGLE-REVIEWER] R2 — The Andean countries (Peru, Ecuador, Bolivia, Venezuela) are left out of the national-map comparison — SC-8
- [SINGLE-REVIEWER] R2 — Attribution of the 0.5 frost-day threshold to Lugo et al. (1999) needs a page or must be labelled as an operational choice — SC-22
- [SINGLE-REVIEWER] R2 — The Brazilian national map used in V5 is not cited — SC-24
- [SINGLE-REVIEWER] R2 — Positioning omits climate-classification shift, time-of-emergence and observed-velocity literature — SC-26
- [SINGLE-REVIEWER] R1 — The 10 mm floor and the clip in eq. 4 are untested; source of 1961-1990 minimum temperature not stated — SC-27
- [SINGLE-REVIEWER] R1 — Frost cross-validation accuracy has no no-information baseline — SC-28
- [SINGLE-REVIEWER] R1 — Trends from TerraClimate only; Pettitt applied to a trending series — SC-29
- [SINGLE-REVIEWER] R3 — Uncertainty layers (V9 probability, consistency mask, V10 stability) are not released and there is no guidance on scale of use — SC-30a
- [SINGLE-REVIEWER] R3 — Savannas carry forest zone names; the dry-to-moist forest transition can be misread for the Cerrado, Chaco and Llanos — SC-31
- [SINGLE-REVIEWER] R3 — The functional validation has no benchmark against alternative classifications or binned continuous climate — SC-32
- [SINGLE-REVIEWER] R3 — Some per-province medians in the functional figure rest on few sites — SC-33

#### Points of Disagreement
- **Region-belt relabelling along classification thresholds (SC-10)**: R2 raises it as part of a Major finding (W1) and asks for the relabelling and near-threshold area to be quantified; EIC (W11) and R3 (W6) rate it Minor and ask for a definition and caption explanation.
  - **Editor's Resolution**: should fix, with the R2 remedy. The grey category is visible over large areas in Figure 4 and is undefined in Methods; quantifying it is a small computation, and it affects how the 11.8% is read. Severity is left as each seat transported it.
- **Figure 8 caption does not match its file (SC-11)**: EIC (W4) rates it Major because no figure shows the attribution or consistency results that are headline results; R1 (W13) rates it Minor.
  - **Editor's Resolution**: must fix. The evidence favours the Major reading: H5 and the attribution split appear in the Abstract and have no figure.
- **Monte Carlo areas outside their own intervals (SC-13)**: R1 (W4) rates it Major and identifies a non-mean-preserving precipitation perturbation as a likely cause; R3 (W7) rates it Minor and asks only for intervals next to headline areas.
  - **Editor's Resolution**: must fix, deferring to R1 on a methodology question (expertise principle). Reporting intervals (R3 remedy) follows once the error model is corrected.
- **Novelty over Elsen et al. (2022) (SC-18)**: EIC (W2) rates the missing quantitative comparison Major; R2 (W6) rates the positioning gap Minor.
  - **Editor's Resolution**: must fix, deferring to EIC on contribution relative to the venue's readership.

### Devil's Advocate CRITICAL issues

- **C1** (DA, D3): the Abstract main conclusion attributes the exceedance of early twentieth-century variability to humidity limits, while §3.4 and Figure 7 show hydric departures before 1960 of the same order as the present ones and the manuscript itself says present change differs in kind because it is thermal.
  - Corroboration: EIC W3 (Major) and R2 W8 (Minor) raise the same mismatch; R1 W2 (Major) independently undermines the comparison with early windows (product splice).
  - Journal-Fit Reviewer assessment: the EIC card reaches the same conclusion from the text (W3) and recommends rewriting the main conclusion around what the results support.
  - Adjudication: VALIDATED. Required author response: restate the main conclusion around the thermal signal, or show with a single-product series and weighted shares that the hydric component exceeds early variability.

### Devil's Advocate MAJOR issues (for author response)
- M1 point-sample shares reported as area shares (corroborates SC-3); M3 belt ascent near-circular (corroborates SC-5); M4 quantity-only validation without a null benchmark (corroborates SC-7); M6 non-independent products (corroborates SC-4); M8 Conclusion 2 misreports the Monte Carlo statistic (corroborates SC-14).
- M2 (DA only): H1 is declared supported by the raw 11.8% while the consistent change is 7.3%, below the 10% threshold set for H1.
- M5 (DA only, related to R1 W5): the better agreement of the 1961-1990 map with the national maps is matched by the T -0.5 °C variant, so it cannot separate an old-data reading from a warm bias.
- M7 (DA only, related to R1 W3): country-level attribution and consistency shares (Guatemala 100%, Paraguay 16%) have no point counts or intervals.
These DA-only rows do not create roadmap items by themselves; the author should answer them in the response letter.

### Decision Rationale

The mechanical synthesis fires F2 (a mandatory dimension scores block) through three repairable blocks: methodology rigour (R1), domain accuracy (R2) and argumentative coherence (DA). No block is fatal, and every seat states that the map product itself is carefully built and openly validated. The strengths named across the panel are consistent: the first continental map of the full Holdridge hierarchy at 1 km, the in-system comparison with national maps, the reporting of a consistent change next to the raw change, the sensitivity analyses of the frost rule and biotemperature, the Python and Earth Engine parity test, and the multilingual open release.

The problems sit in the change analysis and in how its results are worded. The main conclusion of the Abstract does not match the attribution and moving-normal results (DA C1, validated, with EIC and R2 support). Several headline percentages come from a boundary-heavy point sample reported as area (R1, DA), from a consistency test whose products are not independent (R1, DA), and from a belt-ascent estimate that largely restates the imposed anomaly (R1, R2, DA). The national-map validation that the title advertises is an area comparison without a baseline and without the Andean countries (EIC, R1, R2, DA). For the journal's readership, the general question and the novelty over the global 1 km study need to be shown (EIC), and the step from bioclimatic class to ecological shift needs to be worded and bounded (R2, R3).

All of these are repairable with reanalysis of data the authors already hold (design weights, single-product moving normals, a mean-preserving error model, a null map, threshold-proximity areas) and with rewriting. A re-review is required after revision.

### Blocking Issues (0–3, immutable source order)

| Transport ref | Blocking issue | Source reviewer(s) | Evidence anchor | Resolving roadmap item |
|---------------|----------------|--------------------|-----------------|------------------------|
| R1 | Main conclusion contradicts attribution and moving-normal results | DA, EIC, R2 | text: Abstract, Main conclusions "mainly along humidity limits in the lowlands and thermal limits in the mountains" | REV-1 |
| R3 | Point-sample shares reported as area shares | R1 (DA-corroborated) | figure: Figure 7 left panel, any-change curve at window end 2020 near 17-18% versus 11.8% mapped | REV-3 |
| R7 | National-map validation is quantity-only without baseline | EIC, R1, R2 (DA-corroborated) | text: §2.6 "agreement was the sum of the minima of the two area distributions" | REV-7 |

---

## Part 2: Revision Roadmap

The Sub-Claim(s) column carries the Step 1b `sub_claim_id`. Items are in immutable source order (sub-claim order); severity, obligation and cost do not determine order. The machine-readable `revision-roadmap/1.1` JSON core was not emitted in this run (see Limits); this Markdown roadmap is the record.

### Required Revisions (Must Fix)

| Transport ref | Revision Item | Sub-Claim(s) | Severity | Evidence Anchor | Confidence | Source | Obligation class | Cost scope | Bounded consequence |
|---|---|---|---|---|---|---|---|---|---|
| R1 | Rewrite the Abstract main conclusion and Conclusion 5 around what the results support (thermal signal; humidity change largely through warming-driven PET), and state the comparison with early windows only as far as a single-product, weighted analysis supports it | SC-1, SC-2 | critical (DA C1); major (EIC W3, R1 W2); minor (R2 W8) | text: Abstract, Main conclusions "mainly along humidity limits in the lowlands and thermal limits in the mountains" | 4 | DA, EIC, R1, R2 | must_fix | section: Abstract, §3.3, §3.4, §4 | headline_claim_unsupported: Abstract main conclusion |
| R2 | Run the moving normals with CRU TS alone (and TerraClimate alone after 1958), quantify the product difference over 1958-1990 as a noise floor, and express early variability as a spread of pairwise window differences | SC-2 | major | text: §2.4 "with CRU TS anomalies (0.5°) until 1957 and TerraClimate afterwards" | 4 | R1 | must_fix | re_analysis: §2.4, §3.4, Figure 7 | headline_claim_unsupported: Conclusion 5 |
| R3 | Weight point-sample results by inverse stratum sampling probability; report weighted shares with bootstrap intervals; check that the window ending 2020 reproduces 11.8% | SC-3 | major | figure: Figure 7 left panel, any-change curve at window end 2020 near 17-18% versus 11.8% mapped | 4 | R1 (DA M1) | must_fix | re_analysis: §2.5, §3.3-3.5, Figure 7 | estimate_biased: moving-normal, emergence, attribution and consistency shares |
| R4 | State the dependence of TerraClimate on CRU TS; add an independent precipitation and temperature source; report consistency per product pair | SC-4 | major | text: §2.5 "A change was called consistent when the three products changed the zone in the same direction of both axes." | 4 | R1 (DA M6) | must_fix | re_analysis: §2.5, §3.5 | estimate_biased: consistent-change fraction (H5) |
| R5 | Present the belt ascent as a consequence of the anomaly field, estimate limit elevations directly, report blocks per band, add product spread to intervals, explain the larger Mexican value | SC-5 | major | text: §3.3 "These values agree with the expected rise for a warming of 0.3 to 0.45 °C" | 4 | R1, R2 (DA M3) | must_fix | re_analysis: §2.5, §3.3, Figure 5 | headline_claim_unsupported: H3 and Conclusion 4 |
| R6 | Compare belt rise with published rates of upslope migration of Andean trees and timberlines, discuss lags and biotic implications | SC-6 | major (R2 W2); minor (EIC W9) | absence: §3 and §4 — expected discussion of biotic or conservation implications of the life-zone shifts; checked §1, §3.1–§3.6, §4 | 4 | R2, EIC | must_fix | section: §3.3, §3.6 | literature_gap: observed upslope shifts |
| R7 | Report quantity agreement for null or reference maps; obtain at least one national map (Costa Rica or Peru) for location agreement with quantity/allocation split; keep "quantity agreement" in title, Abstract and Conclusion 2; add the legend crosswalk | SC-7, SC-8 | major (R1 W5, R2 W4); minor (EIC W8) | text: §2.6 "agreement was the sum of the minima of the two area distributions" | 4 | R1, R2, EIC (DA M4) | must_fix | re_analysis: §2.6 V5, §3.2, title | validation_claim_overstated: national-map validation |
| R8 | Use "bioclimatic class" or "life-zone climate" for change; state that vegetation lags and may not track the class | SC-9 | major | text: Abstract, Main conclusions "The life zones of Latin America are shifting at a rate that already exceeds early twentieth-century variability" | 4 | R2, R3 | must_fix | section: title, Abstract, §3.3, §3.6, §4 | headline_claim_unsupported: ecological shift wording |
| R9 | Build the attribution-and-consistency figure the caption promises, or recaption r11 and add a panel for §3.5 | SC-11 | major (EIC W4); minor (R1 W13) | figure: Figure 8 (r11 file) — panels show direction of change, point vectors and time to next limit, not attribution or three-product consistency | 5 | EIC, R1 | must_fix | section: Figure 8, §3.5 | figure_text_mismatch: Figure 8 |
| R10 | Use a mean-preserving precipitation perturbation, report area bias separately from dispersion, justify the spatial structure of the ln P field, then report intervals next to headline areas | SC-13 | major (R1 W4); minor (R3 W7) | figure: Figure 3 panel r07_v09_monte_carlo.png, right-hand area bars, map area outside the Monte Carlo 95% CI for T7, T6, perhumid and humid | 4 | R1, R3 | must_fix | re_analysis: §2.6 V9, §3.1, §3.2 | estimate_biased: Monte Carlo keep-zone probability |
| R11 | Add a quantitative comparison with the Latin American subset of Elsen et al. (2022) and position against climate-class shift studies | SC-18 | major (EIC W2); minor (R2 W6) | absence: §3.3–§3.6 and §4 — expected a quantitative comparison of the observed change with the global 1 km estimate of Elsen et al. (2022); checked Abstract, §1, §3.1–§3.6, §4 | 4 | EIC, R2 | must_fix | section: §1, §3.3 | novelty_not_demonstrated: contribution over global study |
| R12 | Reframe the Aim and hypotheses around one or two general questions, with Latin America as the test bed | SC-19 | major | text: §1 para 4 "A continental map of the full classification at the resolution of the national maps does not exist." | 4 | EIC | must_fix | section: Abstract Aim, §1 | venue_fit_weak: general question |
| R13 | Justify the frost-day criterion against the critical temperature line with sources, show agreement under both rules for all national maps, and release both variants or justify the default | SC-21 | major | text: §3.1 para 2 "Replacing it by the critical temperature line changes the zone of 18% of the domain, including 91% of Uruguay" | 3 | R2 | must_fix | section: §2.3, §3.1, §3.2 | method_choice_unjustified: frost rule |
| R14 | Release probability, entropy, consistency and stability layers and add an intended-use and limits paragraph; hatch consistent change in Figure 4 | SC-30a | major | text: Data availability "The 1 km maps (1961-1990 and 1991-2020), variables, trends and validation tables are available in the GitHub release" | 4 | R3 | must_fix | section: Data availability, Figure 4 | misuse_risk: pixel-level change |
| R15 | Report the share of map and change in savanna and grassland biomes, mark it in Figures 1 and 4, and add the savanna-forest caveat with sources | SC-31 | major | text: §3.2, Ecosystem function "Fire and soil define these savannas and are absent from the Holdridge criteria." | 4 | R3 | must_fix | re_analysis: §3.2, §3.6, Figures 1 and 4 | misuse_risk: forest labels in grassy biomes |
| R16 | Benchmark the functional ε² against Köppen-Geiger at 1 km, ecoregions and binned BT and P with the same number of classes | SC-32 | major | text: §3.2, Ecosystem function "Zones separated the observed vegetation at natural sites with Kruskal-Wallis ε² of 0.78 for tree cover" | 3 | R3 | must_fix | re_analysis: §2.6 V6, §3.2 | validation_claim_overstated: functional meaning |

### Suggested Revisions (Should Fix)

| Transport ref | Revision Item | Sub-Claim(s) | Severity | Evidence Anchor | Confidence | Source | Obligation class | Cost scope | Bounded consequence |
|---|---|---|---|---|---|---|---|---|---|
| S1 | Define the "other (region ↔ belt)" category; report the relabelling area and the area within a small margin of the crossed limit; explain threshold lines in captions | SC-10 | major (R2 W1); minor (EIC W11, R3 W6) | figure: Figure 4 centre panel — legend item "other (region ↔ belt)" not described in Methods or Results | 4 | R2, EIC, R3 | should_fix | sentence: §2.5, §3.3, Figure 4 caption | interpretation_risk: threshold relabelling |
| S2 | Compose Figure 3 as one validation figure; move the variant matrix to Supporting Information | SC-12 | minor | figure: Figure 3 — listed as three separate files r06, r07 and v06 marked for final preparation | 5 | EIC | should_fix | section: Figure 3 | presentation: validation figure |
| S3 | Rephrase Conclusion 2 as a mean probability or report the area with probability at least 0.5 | SC-14 | minor | text: §4 "its zone is stable under station error in 64% of the area" | 5 | R1 (DA M8) | should_fix | sentence: §4 | statistic_misreported: Conclusion 2 |
| S4 | Correct belt shares (11.2%) and check every area share against the figures | SC-15 | minor | text: §3.1 "the belts from lower montane to nival 13.2% together" | 5 | EIC, R1 | should_fix | sentence: §3.1 | number_inconsistent: belt shares |
| S5 | Align the definition of change categories in §2.5 with §3.3 | SC-16 | minor | text: §3.3 "(the thermal and humidity categories overlap)" | 5 | R1 | should_fix | sentence: §2.5, §3.3 | number_inconsistent: change categories |
| S6 | Find and fix the random-field banding, then regenerate V9 statistics | SC-17 | minor | figure: Figure 3 panel r07_v09_monte_carlo.png, left and middle maps, diagonal bands over Paraguay, southern Brazil and northern Argentina | 3 | R1, R3 | should_fix | re_analysis: §2.6 V9 | artefact: Monte Carlo maps |
| S7 | Move analyses not answering the reframed question to Supporting Information; renumber validation lines | SC-20 | minor | text: §2.6 "Six validation lines were used." | 4 | EIC | should_fix | section: §2.6, §3 | presentation: scope |
| S8 | State the period and scenario of Loarie et al. (2009) or compare with observed-period velocities at a common resolution; remove the placeholder | SC-23 | minor | text: §3.3 para 4 "above the global estimate of Loarie et al. (2009) for the present climate" | 4 | R2, R1, EIC | should_fix | sentence: §3.3 | comparison_invalid: climate velocity |
| S9 | Give the page for the 0.5 frost-day threshold or label it an operational choice | SC-22 | minor | text: §2.3 para 3 "defined as at least 0.5 frost days per year (Lugo et al., 1999)" | 2 | R2 | should_fix | sentence: §2.3 | citation_support_unclear: frost threshold |
| S10 | Cite the Brazilian national map used in V5 or remove Brazil from V5 | SC-24 | minor | absence: §2.6 V5 and References — expected a citation of the Brazilian national life-zone map used as reference; checked §1 para 2, §2.6, §3.2, Conclusions, References | 4 | R2 | should_fix | sentence: §2.6, References | citation_missing: Brazilian map |
| S11 | Add climate-classification shift, time-of-emergence and observed-velocity literature | SC-26 | minor | absence: §1 paras 3-4 and §2.4 — expected citations to Köppen-Geiger shift studies, time-of-emergence origin and observed-period velocity work; checked §1, §2.4, §2.5, §3.3, §3.4, References | 4 | R2 | should_fix | section: §1, §2.4 | literature_gap: positioning |
| S12 | Report change fraction for floors of 1, 10 and 30 mm and without clipping; state the source of 1961-1990 minimum temperature | SC-27 | minor | equation: eq. 4, the 10 mm floor and the clip bounds 0.25 and 4 | 4 | R1 | should_fix | re_analysis: §2.4 | sensitivity_untested: delta method |
| S13 | Report class prevalence and balanced accuracy or kappa for frost cross-validation | SC-28 | minor | text: §2.3 "the frost/no-frost classification was correct at 89.7% of the stations" | 4 | R1 | should_fix | sentence: §2.3 | skill_unbenchmarked: frost model |
| S14 | Repeat trend maps with ERA5-Land; apply Pettitt to detrended series or drop the change-point claim | SC-29 | minor | text: §3.4 "the share of significant cells was small in Bolivia, Ecuador and Peru, where TerraClimate has fewer stations" | 4 | R1 | should_fix | re_analysis: §3.4 | single_source: trends |
| S15 | Name intended users, uses and limits, and the regions left weakly validated | SC-30b | minor | absence: §1 Introduction and §4 Conclusions — expected a statement of intended users and applications of the maps; checked §1, §3.6, §4, Data availability | 4 | R2, R3 | should_fix | section: §1, §3.6 | stakeholder_gap: users and coverage |
| S16 | Print n per point in the functional figure and suppress medians below a stated threshold | SC-33 | minor | figure: Fig 3, v06 NPP panel — subtropical median at humidity province 2 near 1.8 kg C m⁻² yr⁻¹ with narrow IQR | 3 | R3 | should_fix | section: Figure 3 | estimate_fragile: small-n medians |
| S17 | Choose one article type and resolve all bracketed placeholders | SC-36 | minor | text: §3.3 "about 4 km per decade [CONFIRMAR DADO]" | 5 | EIC | consider | sentence: header, References | submission_readiness: placeholders |

### Source-Traceability Checklist

- [ ] R1 — obligation `must_fix`: rewrite the main conclusion (SC-1, SC-2; DA C1)
- [ ] R2 — obligation `must_fix`: single-product moving normals and noise floor (SC-2)
- [ ] R3 — obligation `must_fix`: design weights for point-sample results (SC-3)
- [ ] R4 — obligation `must_fix`: product independence in the consistency test (SC-4)
- [ ] R5 — obligation `must_fix`: belt-ascent estimation and uncertainty (SC-5)
- [ ] R6 — obligation `must_fix`: comparison with observed upslope shifts (SC-6)
- [ ] R7 — obligation `must_fix`: national-map validation baseline and location test (SC-7, SC-8)
- [ ] R8 — obligation `must_fix`: bioclimatic-class wording (SC-9)
- [ ] R9 — obligation `must_fix`: Figure 8 (SC-11)
- [ ] R10 — obligation `must_fix`: Monte Carlo error model (SC-13)
- [ ] R11 — obligation `must_fix`: comparison with Elsen et al. (2022) (SC-18)
- [ ] R12 — obligation `must_fix`: general question for the readership (SC-19)
- [ ] R13 — obligation `must_fix`: frost rule justification (SC-21)
- [ ] R14 — obligation `must_fix`: uncertainty layers and intended use (SC-30a)
- [ ] R15 — obligation `must_fix`: savanna caveat and shares (SC-31)
- [ ] R16 — obligation `must_fix`: functional benchmark (SC-32)
- [ ] S1 to S16 — obligation `should_fix`; S17 — obligation `consider`

### Response Letter Template
Respond to every item (R1 to R16, S1 to S17, and the DA MAJOR rows M2, M5, M7) using `templates/revision_response_template.md` (Reviewer comment, Author response, Change made with location).

---

## Part 3: Reviewer Report Summary (Appendix)

### Journal-Fit Review Report Summary
- Recommendation: Major Revision | Confidence: 4
- Key Point: a genuinely new full-hierarchy product with an original national-map validation, but the general question and the novelty over the global 1 km study are not shown for the journal's readership.

### Reviewer 1 (Methodology) Summary
- Recommendation: D1 block (repairable), D3 warn | Confidence: 4
- Key Point: the map chain is reproducible, but several change results rest on non-independent products, a product splice, unweighted point shares, a biased error model and a near-circular belt-ascent check.

### Reviewer 2 (Domain) Summary
- Recommendation: D2 block (repairable) | Confidence: 4
- Key Point: the Holdridge implementation is careful, but climate-class change is worded as ecological shift, the belt ascent lacks observational comparison, and the frost rule and area-only validation are not justified.

### Reviewer 3 (Perspective) Summary
- Recommendation: D4 warn | Confidence: 4
- Key Point: the products are close to usable by agencies, but uncertainty layers, intended-use guidance, the savanna caveat and a functional benchmark are missing.

### Devil's Advocate Summary
- Recommendation: N/A — findings only
- Key Challenge: the robust result is a thermal signal; the main conclusion assigns the exceedance of early-century variability to the hydric component, which does not exceed it (C1, validated).

## Attachment: Suggested-Reference Check (advisory, #1001)

Suggested-reference check (script output, not a reviewer finding; #1001)
Seats read: R2, R3 (complete).

| Seat | # | Reference | Result |
|---|---|---|---|
| R2 | 1 | Feeley, K. J. et al. (2011) "Upslope migration of Andean trees" | Found in an index |
| R2 | 2 | Fadrique, B. (2018) "Widespread but heterogeneous responses of Andean forests to climate change" | Found in an index |
| R2 | 3 | Morueta-Holme, N. (2015) "Strong upslope shifts in Chimborazo's vegetation over two centuries since Humboldt" | Found in an index |
| R2 | 4 | Duque, A. et al. (2015) "Thermophilization of adult and juvenile tree communities in the northern tropical Andes" | Found in an index |
| R2 | 5 | Lutz, D. A. et al. (2013) "Four decades of Andean timberline migration and implications for biodiversity loss with climate change" | Found in an index |
| R2 | 6 | Harsch, M. A. et al. (2009) "Are treelines advancing? A global meta-analysis of treeline response to climate warming" | Found in an index |
| R2 | 7 | Beck, H. E. (2018) "Present and future Köppen-Geiger climate classification maps at 1-km resolution" | Found in an index |
| R2 | 8 | Mahlstein, I. et al. (2013) "Pace of shifts in climate regions increases with global temperature" | Found in an index |
| R2 | 9 | Hawkins, E. et al. (2012) "Time of emergence of climate signals" | Found in an index |
| R2 | 10 | Burrows, M. T. (2011) "The pace of shifting climate in marine and terrestrial ecosystems" | Found in an index |
| R3 | 1 | Staver, A. C. et al. (2011) "The global extent and determinants of savanna and forest as alternative biome states" doi:10.1126/science.1210465 | Found in an index |
| R3 | 2 | Hirota, M. et al. (2011) "Global resilience of tropical forest and savanna to critical transitions" | Found in an index |
| R3 | 3 | Veldman, J. W. (2015) "Tyranny of trees in grassy biomes" | Found in an index |
| R3 | 4 | Beck, H. E. et al. (2018) "Present and future Köppen-Geiger climate classification maps at 1-km resolution" doi:10.1038/sdata.2018.214 | Found in an index |
| R3 | 5 | Souza, C. M., Jr. (2020) "Reconstructing three decades of land use and land cover changes in Brazilian biomes with Landsat archive and Earth Engine" | Found in an index |

"Found" means an index holds a record with this DOI or arXiv ID and title, or with this title. It does not show that the work supports the recommendation, or that the authors and year are right.

## Attachment: Reviewer Claim Check (advisory, #1002)

The judge answered 51 of 51 findings from 5 reviewers: it marked 1 as contradicted, and 25 cannot be checked from the manuscript alone.

The judge marked these findings as contradicted by the manuscript. The script checked only the words of each quote: that they occur in the manuscript, or, for words the finding quotes, that they do not. The judge gave the locations, and the script did not check them. Read each quote to decide:
- Journal-Fit Reviewer · W5: Figure 3 is not composed and the validation figures are heavy
  > “Validation: agreement with national maps by axis, climate products, ecosystem function and Monte Carlo probability” (Figures list, item 3 (Figure 3 caption))

The author decides what to do with each row. This check does not change the decision, the consensus counts, or the Revision Roadmap. The judge is the session model; as this judge, the #1002 contrast test passed Claude Opus 5.5 and Claude Fable 5.1 (gpt-6-astra and Gemini 4 Argon passed it in part one, through other transports); other models are untested.

Note: the judge subagent was given file-read access to load prompt.md (three read/write tool calls) instead of a tool-less call with the prompt inline; it read no other file.

## Attachment: Acronym Check (advisory, #849)

### Acronym check (advisory; no reply needed)
Coverage: body, English abstract (partial)
Not in this input: Chinese abstract.

| Scope | Line | Rule | Acronym | Uses |
|---|---|---|---|---|
| Body | 3 | Not defined | AFILIA | 1 |
| Body | 3 | Not defined | ES | 1 |
| Body | 37 | Not defined | CMIP6 | 2 |
| Body | 49 | Not defined | CHELSA | 11 |
| Body | 49 | Not defined | GADM | 1 |
| Body | 53 | Not defined | CHIRPS | 2 |
| Body | 53 | Not defined | CRU | 5 |
| Body | 53 | Not defined | ERA5 | 5 |
| Body | 53 | Not defined | GHCN | 2 |
| Body | 53 | Not defined | GLO | 1 |
| Body | 53 | Not defined | GSOD | 2 |
| Body | 53 | Not defined | INMET | 2 |
| Body | 53 | Not defined | TS | 5 |
| Body | 53 | Not defined | WMO | 1 |
| Body | 57 | Not defined | DA | 1 |
| Body | 59 | Not defined | BT | 3 |
| Body | 63 | Not defined | PET | 7 |
| Body | 71 | Not defined | SMN | 1 |
| Body | 95 | Not defined | CCI | 2 |
| Body | 95 | Not defined | ESA | 2 |
| Body | 95 | Not defined | GEDI | 2 |
| Body | 133 | Not defined | DADO | 1 |
| Body | 137 | Not defined | FDR | 1 |
| Body | 163 | Not defined | CAPES | 1 |
| Body | 163 | Not defined | UTFPR | 1 |
| Body | 167 | Not defined | APP | 1 |
| Body | 167 | Not defined | DO | 1 |
| Body | 167 | Not defined | GITHUB | 1 |
| Body | 167 | Not defined | PAGES | 1 |
| Body | 167 | Not defined | ZENODO | 1 |
| Body | 175 | Not defined | FIGURA | 2 |
| Body | 175 | Not defined | FINAL | 2 |
| EN abstract | 21 | Not defined | CHELSA | 2 |
| EN abstract | 21 | Not defined | CRU | 1 |
| EN abstract | 21 | Not defined | ERA5 | 1 |
| EN abstract | 21 | Not defined | TS | 1 |
