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
trigger: "excessive or uncomposed figures"

### D6: venue_fit_and_contribution
score: warn
trigger: "the general question is underdeveloped"

## Review Body

criteria_binding_unavailable

Reviewer identity: senior biogeographer with editorial experience on continental vegetation and bioclimatic mapping papers (Reviewer Configuration Card #1). Target venue: Global Ecology and Biogeography (GEB), judged from its readership viewpoint only; no claim of alignment with the journal's formal criteria is made.

Overall signal for the synthesizer: Major Revision. Confidence: 4 (bioclimatic classification products and their editorial handling are within my competence; the frost model, trend statistics and Monte Carlo design are outside my remit and were not judged). Calibration status: `NOT_CALIBRATED`.

Summary assessment. The manuscript delivers the first continental, 1 km map of the full Holdridge hierarchy (hexagon, latitudinal region, altitudinal belt) for Latin America, validates it along an unusually wide set of lines (stations, four climate products, area agreement with five national life-zone maps, vegetation function, Monte Carlo, interannual stability), and then analyses observed change since 1961 (attribution, belt ascent, trends, moving normals, product consistency). The product and the national-map validation are genuinely new and useful. For GEB, however, the paper currently reads as a regional data product plus an inventory of change statistics. The general lessons a reader outside Latin America could take away (the coupling of biotemperature and the PET ratio in the Holdridge diagram, the non-monotonic corrected biotemperature under warming, and the size of observational precipitation uncertainty relative to the change signal) exist in the results but are not framed as the paper's question. The novelty relative to the global 1 km life-zone change study of Elsen et al. (2022) is asserted rather than shown. Structurally, the abstract's headline conclusion does not match the attribution results, Figure 8 does not show what §3.5 cites it for, Figure 3 is not composed, and there are numeric inconsistencies. None of these threatens the core contribution; all require rewriting and figure work rather than new data.

### S1: First full-hierarchy continental Holdridge map with altitudinal belts
The product resolves region and belt at 1 km, which global Holdridge products at 0.5 degrees and the hexagon-only global studies do not; Figure 2 shows the belt and region axes clearly, and the frost versus critical-temperature-line comparison (§3.1) gives the long-standing subtropical / warm-temperate ambiguity a quantified practical weight.
**Evidence Anchor**: figure: Figure 2 — four panels (latitudinal region, altitudinal belt, thermal class, humidity province) with area shares in the legends

### S2: Validation against national life-zone maps built with the same system
Using the national maps as an in-system reference is original, and showing that the 1961-1990 map agrees better with them than the 1991-2020 map is a neat consistency check of both the product and the change signal.
**Evidence Anchor**: text: §3.2 "The 1961-1990 map agrees better with the national maps than the 1991-2020 map"

### S3: Separation of change signal from observational data uncertainty
Rebuilding the earlier normal from three products and reporting a consistent fraction (7.3% versus 11.8% raw) is the kind of honesty about observational uncertainty that a broad readership values, and it extends Navarro et al. (2024) from projections to observations.
**Evidence Anchor**: text: §3.5 "The consistent change is therefore about 7.3% of Latin America, against 11.8% of raw change."

### S4: Open, reusable release
Maps, variables, trends, validation tables, a trilingual atlas and an Earth Engine application with a verified port (100% agreement at 10,000 points) make the product directly reusable by the community.
**Evidence Anchor**: text: Data availability "An interactive map and atlas in Spanish, Portuguese and English, with summaries for each country and first-level unit"

### W1: The general biogeographic question is not framed for a GEB readership
What: the Introduction motivates the paper by three regional gaps (no continental map, national maps unused, regional shifts not decomposed) and five hypotheses whose thresholds are regional (e.g. H1 "at least 10%"). The transferable findings are buried in Results: (a) in the Holdridge diagram warming moves a site both to a warmer class and to a higher PET ratio, so "thermal" attribution partly contains drying (§3.3); (b) corrected biotemperature falls with warming in the hottest lowlands (§3.4); (c) observational precipitation uncertainty removes about 40% of the raw change signal (§3.5). Where: §1 para 4 and the Abstract Aim. Why it matters: a reader outside Latin America is told what was mapped, not what general question about life-zone change the continent answers. Fix: reframe the Aim and hypotheses around one or two general questions (e.g. how much of observed life-zone change is thermal versus hydric once the diagram's built-in coupling is accounted for, and how much survives observational uncertainty), use Latin America as the test bed, and move the purely descriptive hypotheses (H1) to Results.
**Severity**: Major
**Evidence Anchor**: text: §1 para 4 "A continental map of the full classification at the resolution of the national maps does not exist."
**Confidence**: 4 — editorial judgement of fit with macroecology readership

### W2: Novelty over the global 1 km study is asserted, not demonstrated
What: the Introduction states that global studies at about 1 km already quantified twentieth-century life-zone change (Elsen et al., 2022), and then claims that none tested observed change pixel by pixel against variability and data uncertainty. Results never compare this paper's change estimates for Latin America with the global estimates, so the reader cannot see what the regional, full-hierarchy analysis adds or corrects. Where: §3.3 to §3.6. Fix: add a short paragraph and, ideally, one table comparing the Latin American subset of the global estimate with the present raw and consistent change (and stating what the belts and the product-consistency test change in the conclusion).
**Severity**: Major
**Evidence Anchor**: absence: §3.3–§3.6 and §4 — expected a quantitative comparison of the observed change with the global 1 km estimate of Elsen et al. (2022); checked Abstract, §1, §3.1–§3.6, §4
**Confidence**: 4 — direct reading of the manuscript; content of Elsen et al. not re-verified

### W3: Abstract main conclusion does not match the attribution results
What: the Abstract concludes that zones shift mainly along humidity limits in the lowlands and thermal limits in the mountains, while §3.3 reports that temperature also dominates in dry lowlands and that H2 is supported only in part; the Abstract also says change "already exceeds early twentieth-century variability", whereas §3.4 shows the early-century windows already differed by about 15% (mostly hydric) against 20.6% now, with overlapping product spread in Figure 7. Where: Abstract Main conclusions, §3.3 para 2, §3.4 para 2, §4 item 5. Fix: rewrite the main conclusion to state what the results support (temperature-dominated recent change, partly through the coupled PET ratio; recent change differs in kind more clearly than in size), and make the conclusions answer H1 to H5 explicitly.
**Severity**: Major
**Evidence Anchor**: text: Abstract "mainly along humidity limits in the lowlands and thermal limits in the mountains"; §3.3 "but also in the dry lowlands of Mexico and Venezuela"
**Confidence**: 4 — internal consistency check between sections

### W4: Figure 8 does not show what the text cites it for
What: §3.5 cites Figure 8 for the three-product consistency of change, and the figure list captions it "Attribution and consistency of change across products", but the supplied file (r11) shows a direction rose, vectors in Holdridge space and time to the next zone limit. Neither attribution (50% / 35% / 13%) nor product consistency (97% / 67% / 62%) is shown in any figure, although both are headline results in the Abstract. Fix: either build the attribution-and-consistency figure the caption promises, or recaption r11 and cite it from §3.3 para 3 (where its content is discussed) and add a separate panel for §3.5.
**Severity**: Major
**Evidence Anchor**: figure: Figure 8 (r11 file) — panels show direction of change, point vectors and time to next limit, not attribution or three-product consistency
**Confidence**: 5 — direct comparison of figure and caption

### W5: Figure 3 is not composed and the validation figures are heavy
What: Figure 3 is three separate exploratory files; the national-map panel (r06) is a dense 11-by-15 heat-map of variants that mixes sensitivity analysis (V8) with validation (V5). The composite also omits station validation (V1) and product agreement (V4), which the caption promises. Fix: compose one validation figure with the four panels named in the caption (national maps by axis, climate products, ecosystem function, Monte Carlo probability), simplify r06 to the main map and the 1961-1990 map, and move the variant matrix to Supporting Information.
**Severity**: Minor
**Evidence Anchor**: figure: Figure 3 — listed as three separate files r06, r07 and v06 marked for final preparation
**Confidence**: 5 — direct inspection of the figure files

### W6: Too many analyses for one research article
What: the paper carries ten validation lines (V1 to V10, with no V7), intensity analysis, attribution, belt ascent, climate velocity, Mann-Kendall trends, Pettitt change points, moving normals, time of emergence and three-product consistency in about 5,800 words and eight figures; several (Pettitt, velocity, intensity analysis) are reported in one or two sentences without interpretation. Methods also say "Six validation lines" while labelling V8 to V10. Fix: keep in the main text the analyses that answer the reframed question (W1), move the rest to Supporting Information, and renumber the validation lines consecutively.
**Severity**: Minor
**Evidence Anchor**: text: §2.6 "Six validation lines were used."
**Confidence**: 4 — editorial judgement of length and focus

### W7: Area shares of the altitudinal belts do not add up
What: §3.1 gives 13.2% for the belts from lower montane to nival, but Figure 2 lists 3.7 + 4.4 + 2.0 + 0.7 + 0.4 = 11.2%, and 79.1 + 9.7 + 13.2 exceeds 100%. Fix: correct to 11.2% (or reconcile with the source table) and check every area share against the figures.
**Severity**: Minor
**Evidence Anchor**: text: §3.1 "the belts from lower montane to nival 13.2% together"
**Confidence**: 5 — arithmetic on reported values

### W8: H4 is stated as a hypothesis but cannot be tested with the data used
What: H4 predicts higher agreement in humid than in dry and transitional zones, but agreement with national maps is computed from area tables, so the hypothesis cannot be assessed. Fix: either digitise one or two national maps (Costa Rica, Colombia) to obtain location agreement by humidity class, or drop H4 and present the national-map comparison as quantity agreement only.
**Severity**: Minor
**Evidence Anchor**: text: §3.2 "H4 could not be tested formally, because the published tables give areas and not locations"
**Confidence**: 5 — direct statement in the manuscript

### W9: Ecological implications for the readership are not discussed
What: Results and discussion stay at the level of the classification; there is no discussion of what the shifts mean for biodiversity, ecotones, montane endemism or conservation planning, nor of how the belt ascent compares with observed species or treeline shifts in the Andes. Fix: add a short Discussion subsection linking belt ascent and lowland drying to documented biotic responses, which is what GEB readers will look for.
**Severity**: Minor
**Evidence Anchor**: absence: §3 and §4 — expected discussion of biotic or conservation implications of the life-zone shifts; checked §1, §3.1–§3.6, §4
**Confidence**: 4 — editorial judgement of readership expectations

### W10: Article type undecided and submission placeholders remain
What: the header names two article types; several references and one key comparison value are unconfirmed (Lima et al. authors, Loarie et al. global velocity, volumes, DOIs, co-authors, data DOI and URLs). Fix: choose one article type and resolve all bracketed placeholders before submission; the Loarie comparison in §3.3 should be checked because it supports a claim.
**Severity**: Minor
**Evidence Anchor**: text: §3.3 "about 4 km per decade [CONFIRMAR DADO]"
**Confidence**: 5 — direct reading

### W11: Change category "other (region / belt)" in Figure 4 is not defined in the text
What: Figure 4 shows a grey category for region-belt changes, prominent in southern Brazil, Mexico and Patagonia, but §2.5 defines only warmer, colder, drier and wetter. Fix: define the category in §2.5 and report its area in §3.3.
**Severity**: Minor
**Evidence Anchor**: figure: Figure 4 centre panel — legend item "other (region ↔ belt)" not described in Methods or Results
**Confidence**: 5 — direct comparison of figure and text

Questions for the authors: (1) Which single general question should a reader outside Latin America take from the paper? (2) How do the present raw and consistent change fractions compare with the Latin American subset of Elsen et al. (2022)? (3) Is the 15% early-century departure from 1961-1990 larger or smaller than the product spread in those windows?
