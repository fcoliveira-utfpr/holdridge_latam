## Contract Paraphrase

D1 (methodology_rigor): From a methodology standpoint, this dimension asks whether the study design can actually answer the questions posed, whether input data are handled transparently (sources, resolution, periods, preprocessing, bias correction, resampling), whether quantitative results carry the uncertainty, reference baselines and validation statistics the field expects for gridded climate classification and change detection, and whether the description, code and data availability are sufficient for an independent group to reproduce the main products and numbers.

D2 (domain_accuracy): This dimension is owned by the domain seat. It concerns whether claims match current evidence in the field, whether earlier work is represented correctly, and whether domain terminology and reported results are free of factual error. I do not score it, although methodological errors I find may bear on it.

D3 (argumentative_coherence): For methodology, this dimension asks whether the inferential chain from the analyses to the headline claims holds: whether each conclusion is supported by the evidence actually produced, whether the same quantities are reported consistently across sections, whether causal or attribution language exceeds what the design allows, and whether any premise the core claims rely on (including assumptions about which areas, users or data products the results hold for) is left unsupported.

D4 (cross_disciplinary_relevance): Owned by the perspective seat. It concerns whether framing, definitions and implications are accessible to adjacent-field readers and whether interdisciplinary claims are substantiated. Not scored by me.

D5 (writing_and_structure): Owned by the editor seat. It concerns organisation, clarity, figure and table quality and venue conventions. Not scored by me, though I may note figure problems that affect interpretation of results.

D6 (venue_fit_and_contribution): Owned by the editor seat. It concerns fit with the configured venue and the originality and significance of the contribution. Not scored by me, and I make no venue-alignment claim.

## Scoring Plan

### D1: methodology_rigor
dimension_id: D1
what_to_look_for: Clear design per research question; documented data sources, periods, resolution and preprocessing; validation against independent reference data with appropriate agreement metrics and chance-corrected or baseline comparisons; uncertainty quantified for headline estimates (input-ensemble spread, resampling or Monte Carlo, spatial autocorrelation handled); sensitivity to classification thresholds and dataset choice; reproducible code and data access.
what_triggers_block: A headline quantitative claim rests on an analysis whose uncertainty, validation or sensitivity is not quantified, or whose reference data are not independent of the inputs, so that the result could be an artefact of method choice and must be re-analysed before acceptance.
what_triggers_warn: Methods are broadly adequate but some steps are under-described, some estimates lack uncertainty or baselines, or some sensitivity checks are missing, so that reproduction or interpretation is harder without changing the core conclusions.
what_triggers_fatal: The core design cannot answer the stated question at all, or the central result is shown to be produced by a methodological error or circular validation that no re-analysis within this study could fix.

### D3: argumentative_coherence
dimension_id: D3
what_to_look_for: Each headline conclusion traceable to a specific analysis and number; consistent values for the same quantity across abstract, results, figures and discussion; language about change, attribution or detection matched to the design; stated scope of validity (regions, periods, datasets) matching the evidence; limitations that address the premises the main claims need.
what_triggers_block: A core conclusion is stated more strongly than the evidence produced supports, or contradicts numbers elsewhere in the manuscript, or depends on an unsupported premise, requiring substantial rewriting or new analysis.
what_triggers_warn: Some claims overreach modestly, some numbers are reported inconsistently, or some scope limits and premises are left implicit, without undermining the central argument.
what_triggers_fatal: The central thesis is internally contradictory or rests entirely on a premise that the manuscript's own evidence refutes.

criteria_binding_unavailable

[CONTRACT-ACKNOWLEDGED]
