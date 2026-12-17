contract_role: perspective

## Dimension Scores

### D1: methodology_rigor
score: not_assessed

### D2: domain_accuracy
score: not_assessed

### D3: argumentative_coherence
score: not_assessed

### D4: cross_disciplinary_relevance
score: warn
trigger: "implications for practitioners or policy are stated only generically"

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

criteria_binding_unavailable

Reviewer identity (Card #4): specialist in AFOLU greenhouse-gas inventories and IPCC methodology (Tier 1 to Tier 3 stratification, default factors by climate and ecological zone), with experience advising Latin American inventory agencies. Calibration status: `NOT_CALIBRATED`.

Summary. It is useful to see the IPCC climate zones and the proposed FAO Holdridge zones recomputed from observed normals, with the thermal part separated. The finding that the IPCC zones change mainly through fixed precipitation thresholds is of direct interest to inventory compilers. The policy recommendation, however, is generic and in one respect conflicts with inventory good practice. Inventories must be consistent over time: a zone map that changes between submissions changes default factors for the same land and creates emissions or removals that are an artefact of the map, unless the whole series is recalculated. The paper does not mention this, does not say which factors depend on which zone, and does not say who would carry the cost of recomputation. The caveats on the hydric signal elsewhere in the paper are good guidance, but Conclusion 6 does not carry them. D4 is a warn.

### S1: Inventory zones computed with their own rules
The IPCC decision tree is implemented with its thresholds and the corrigendum, rather than approximated by Holdridge classes.
**Evidence Anchor**: text: §2.9 "computed at the points with the decision tree of the 2019 Refinement (IPCC, 2019, Fig. 3A.5.2, with its corrigendum)"

### S2: Thermal and hydric parts are separated for inventory zones too
Separating the change by temperature group lets an inventory compiler see that only 1.5% of the area changed temperature group.
**Evidence Anchor**: text: §3.6 "The IPCC climate zones changed in 7.1% of the area (5.0% to 9.0%; 6.9% with Holdridge PET), but only 1.5% by temperature group"

### S3: Country-specific classifications are acknowledged
The text notes that IPCC already allows country-specific classifications at higher tiers.
**Evidence Anchor**: text: §3.7 "The IPCC already allows country-specific climate classifications updated with local data at Tiers 2 and 3 (IPCC, 2019)"

### W1: Recomputing zones on a cycle conflicts with time-series consistency unless handled
**Problem**: IPCC good practice requires that the inventory time series be estimated consistently (IPCC 2006, Vol. 1, Ch. 5). If the zone map is recomputed, default factors (for example soil organic carbon reference stocks and biomass growth rates) change for land whose use did not change, and the change appears as emissions or removals unless all years are recalculated with the new map, or the zone is held fixed and only the factors are updated.
**Evidence Anchor**: text: §4 item 6 "so maps used to stratify inventory factors should be recomputed on a cycle and published with their uncertainty"
**Why it matters**: Compilers following the recommendation literally would introduce artefacts into reported emissions.
**Suggestion**: Add a sentence: recomputed zones must be applied with recalculation of the whole time series, or used to flag strata where default factors no longer match the climate, rather than to switch factors from one year to the next.
**Severity**: Major
**Confidence**: 4 — standard inventory good practice

### W2: The inventory consequence of a zone change is left implicit
**Problem**: The text gives the area that changes zone but not what changes in the inventory: which default factors depend on the climate zone, and by how much they differ between the zones that are swapped (tropical moist to tropical wet or dry).
**Evidence Anchor**: absence: §3.6 and §3.7 — expected a statement of which Tier 1 factors depend on the zones that changed and the size of the difference; checked §1, §2.9, §3.6, §3.7, §4 item 6 and Figure 9c caption
**Why it matters**: 7.1% of area is not an inventory consequence; a change between zones with similar factors matters little.
**Suggestion**: Give one example with numbers from the IPCC tables, for instance the ratio of default soil organic carbon reference stocks or of above-ground biomass of natural forest between tropical moist and tropical dry zones, applied to the area that changed.
**Severity**: Major
**Confidence**: 4 — inventory practice

### W3: The recommendation rests on the uncertain component
**Problem**: Most of the IPCC change is in moisture class, which the paper elsewhere asks users to treat as uncertain where products disagree. Conclusion 6 nonetheless asks for recomputation without that caveat.
**Evidence Anchor**: text: §3.7 "treat changes of humidity province as uncertain where products disagree"
**Why it matters**: Agencies would reclassify on the basis of a signal the paper itself does not consider robust.
**Suggestion**: In Conclusion 6 and §3.7, recommend recomputation together with a consistency layer for the inventory zones and reclassification only where products agree.
**Severity**: Major
**Confidence**: 4 — comparison of §3.7 and §4 item 6

### W4: Who bears the cost, and who is left out
**Problem**: The text assumes national inventory and mapping agencies can recompute and publish maps with uncertainty layers on a cycle. Smaller countries (all of Central America except Mexico) have fewer than 100 points and no country estimate in Figure 9c, so the paper gives them no evidence on their own zones, and they are also the agencies with least capacity.
**Evidence Anchor**: text: Figures, item 9 "split into thermal and hydric change; countries with at least 100 points"
**Why it matters**: The recommendation is addressed to all users, but the evidence covers ten countries.
**Suggestion**: State that the 1 km map gives the FAO level I change for every country and first-level unit (it is in the atlas), and report the IPCC change for small countries from the map or a denser sample; name the intended users (inventory agencies, mapping institutes) and what the published layers save them.
**Severity**: Minor
**Confidence**: 3 — capacity differences are general knowledge; the paper does not discuss users

### W5: The 7.1% is not the change of the IPCC default map
**Problem**: The IPCC default climate zone map uses CRU TS 1985 to 2015 at coarse resolution; the paper applies the decision tree to CHELSA at 1 km. Readers may take 7.1% as the change of the map they use.
**Evidence Anchor**: absence: §2.9 — expected a statement that the IPCC default map is not reproduced and how its data differ; checked §2.9, §3.6, §3.7 and Figure S2 caption
**Why it matters**: Compilers using the default map will not see this change in it.
**Suggestion**: Add one sentence on the data of the default map and that the computed zones are an application of the rules to finer data.
**Severity**: Minor
**Confidence**: 4 — the default map's data are documented in the 2019 Refinement

### W6: The FAO Holdridge zones are a proposal, not the zones in use
**Problem**: Conclusion 6 reports change in "FAO level I Holdridge ecological zone" as if it were the stratification now used for inventories; the zones currently used are the 2010 Global Ecological Zones.
**Evidence Anchor**: text: §4 item 6 "9.4% of the area changed FAO level I Holdridge ecological zone"
**Why it matters**: The inventory reader will think the zones in use have changed by 9.4%.
**Suggestion**: Say "the proposed FAO Holdridge ecological zones (level I)".
**Severity**: Minor
**Confidence**: 4 — §1 itself calls the Holdridge aggregation a proposal

~~~yaml suggested-references
- title: "2006 IPCC Guidelines for National Greenhouse Gas Inventories, Volume 1, Chapter 5: Time Series Consistency"
  authors: ["IPCC"]
  year: "2006"
  doi: null
  arxiv_id: null
~~~
