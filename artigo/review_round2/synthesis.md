# Editorial Decision Package

## Calibration Resolution

`calibration_status: NOT_CALIBRATED`

Current runtime boundary: this package is not upgraded from a candidate or prose-named profile. `PROFILE_MEASURED` remains unavailable until a closed profile artifact and replay validator bind the exact target fields to the actual completed-panel `execution_topology_sha256`.

## Mechanical Synthesis (sprint contract reviewer/reviewer_full/v2)

Criteria binding: all five cards disclose `criteria_binding_unavailable`. The target journal (Global Ecology and Biogeography) was confirmed by the author, but no criteria manifest was resolved, so this package makes no claim of alignment with the journal's formal criteria.

Phase 1 plans: the five paper-blind Phase 1 plans of round 1 were reused unchanged for yardstick continuity; they passed `check_phase_conformance.py --phase1-only` against this manuscript.

Step 1, role-scoped scoring matrix (assessed eligible seats only):

| Dimension | Priority | Eligible seats | Assessed scores | Worst |
|---|---|---|---|---|
| D1 methodology_rigor | mandatory | methodology | methodology=block (repairable) | block |
| D2 domain_accuracy | mandatory | domain | domain=warn | warn |
| D3 argumentative_coherence | mandatory | da, methodology | da=block (repairable), methodology=warn | block |
| D4 cross_disciplinary_relevance | high | perspective | perspective=warn | warn |
| D5 writing_and_structure | normal | eic | eic=warn | warn |
| D6 venue_fit_and_contribution | mandatory | eic | eic=warn | warn |

Step 2, failure conditions:
- F1 (any mandatory dimension has a fatal block): no fatal block on D1, D2, D3 or D6. Not fired.
- F2 (any mandatory dimension scores 'block', quantifier any): D1 and D3 each have an assessed block. Fired.
- F3 (two or more mandatory dimensions score 'warn' or worse, quantifier majority): D1 (n=1, block), D2 (n=1, warn), D3 (n=2, both warn or worse), D6 (n=1, warn) all hold. Fired.
- F4 (any high-priority dimension scores 'block'): D4 is warn. Not fired.
- F5 (any dimension scores 'warn' or worse): fired.
- F0 (every dimension scores 'pass'): not fired.

Step 3, precedence: the highest-severity fired condition is F2 (severity 90), action major revision.

dimension_verdicts: [D1=block, D2=warn, D3=block, D4=warn, D5=warn, D6=warn]
fired_conditions: [F2, F3, F5]
da_critical_adjudications: [C1=VALIDATED]
editorial_decision=major_revision

## Review Panel Provenance (#540/#740)

Artifact: `provenance.json` (`review-panel-provenance/1.0`, replay-validated PASS; `execution_topology_sha256` 85bea8832c228d181befacf4a5e88e0a893a0462fea70a28c3dd9ea745a7916c).

| Axis | Value |
|---|---|
| role_separated | true |
| fresh_context (scope `within_panel_attempt_only`) | false |
| blind_to_peer_outputs | false |
| model_family_distinct | false |
| provider_distinct | false |
| human_distinct | false |

Correlated-error disclosure: all model-executed review seats used one model family; role separation does not remove correlated-error risk. In this round the five seats were run inline, one after another, in the main session: later seats could see earlier reports, so no seat was blind to peer outputs and corroboration counts below are weaker evidence than in round 1. No independence claim is computed from personas.

## Part 1: Editorial Decision Letter

Dear Author(s),

Thank you for the revised manuscript titled "Thermal or hydric? Partitioning the observed change in Holdridge life-zone climates of continental Latin America", submitted for consideration in Global Ecology and Biogeography. It was reviewed through five role-separated review seats, including a Journal-Fit Reviewer role. Their execution provenance is reported above and is not reduced to a binary independence claim.

### Decision: Major Revision

The decision is mechanical (F2): two mandatory dimensions carry repairable blocks, both on the new Q3 material. The parts revised after round 1 (Q1 and Q2) drew no block.

### Consensus Analysis

#### Points of Agreement (Consensus)
- None of the sub-claims reached the consensus bar of three seats.

#### Below the Consensus Bar (#1100)
- [CORROBORATED] R1, EIC — The fall of Brazilian agreement after 1990 cannot be read as the change of climate since the map's data period: a constant relative bias does not cancel in quantity agreement, the pre-1990 windows cannot date the map, and Conclusion 6 states the result more strongly than §3.6 — SC-1
  - DA-corroborated: the DA reports the same sub-claim (C1, M4). The DA is not an independent seat and does not change the count.
- [CORROBORATED] R1, R3 — The recommendation to recompute inventory zones rests on a change that is mostly hydric, with no product-consistency test for the IPCC zones — SC-2
  - DA-corroborated: the DA reports the same sub-claim (M1).
- [CORROBORATED] R1, EIC — FAO level I (whole map, no interval) and IPCC (weighted points, interval) are paired in Figure 9c as if comparable; §3.6 is dense — SC-11
- [SINGLE-REVIEWER] R3 — Recomputing zones on a cycle conflicts with inventory time-series consistency; who bears the cost and which countries are left out is not stated — SC-3
  - DA-corroborated: the DA reports the same sub-claim (M5).
- [SINGLE-REVIEWER] R1 — Brazil is named as the country with the largest IPCC change, but Figure 9c shows Venezuela and Bolivia higher, with overlapping intervals — SC-4
  - DA-corroborated: the DA reports the same sub-claim (M3).
- [SINGLE-REVIEWER] EIC — The abstract reports only the Brazilian result and joins three findings in one sentence — SC-5
  - DA-corroborated: the DA reports the same sub-claim (M2).
- [SINGLE-REVIEWER] R3 — The inventory consequence of a zone change (which factors, by how much) is left implicit — SC-6
- [SINGLE-REVIEWER] R2 — The national maps are not all mid-twentieth century; later editions exist — SC-7
- [SINGLE-REVIEWER] R2 — Official uses of life-zone maps are invoked without sources — SC-8
- [SINGLE-REVIEWER] R2 — Harris (1973) is generalised beyond Costa Rica — SC-9
- [SINGLE-REVIEWER] R1 — The precipitation-only series still carries the warm bias through PET — SC-10
- [SINGLE-REVIEWER] R1 — The Colombian rise of agreement is not explained — SC-12
- [SINGLE-REVIEWER] EIC — The general significance of Q3 beyond Latin America is asserted rather than shown — SC-13
- [SINGLE-REVIEWER] EIC — Placeholders remain — SC-14
- [SINGLE-REVIEWER] R2 — Method differences of the Argentine map besides the frost rule are not stated — SC-15
- [SINGLE-REVIEWER] R2 — The level I aggregation is cited to the paper but taken from the code — SC-16
- [SINGLE-REVIEWER] R3 — The computed IPCC change is not the change of the IPCC default map — SC-17
- [SINGLE-REVIEWER] R3 — The FAO Holdridge zones are a proposal, not the zones in use — SC-18

#### Points of Disagreement
- **Strength of the national-map age result (SC-1)**: R1 rates the non-identifiability Critical and asks for a reanalysis with uniform temperature offsets; EIC rates the mismatch between Conclusion 6 and §3.6 Major and asks only for rewording.
  - **Editor's Resolution**: must fix, with the R1 remedy, deferring to R1 on a methodology question (expertise principle). The offset curve is a small computation with data the authors hold, and it decides whether any age claim survives; the wording then follows the result.

### Devil's Advocate CRITICAL issues

- **C1** (DA, D3): §3.6 calls the 8-point fall of Brazilian agreement the disagreement added by climate change since the map's data period, while §3.2 says age cannot be separated from the warm bias; a relative bias explains the Brazilian fall and the Colombian rise equally well.
  - Corroboration: R1 W1 (Critical) and W2 (Major) reach the same conclusion from the definition of the metric; EIC W2 (Major) finds Conclusion 6 stronger than §3.6.
  - Journal-Fit Reviewer assessment: the EIC card reads Conclusion 6 as stating the opposite of the qualified text (W2) and recommends rewording to match §3.6.
  - Adjudication: VALIDATED. Required author response: compute agreement against uniform temperature offsets and compare it with the window curves, then restate the Abstract, §2.9, §3.6 and Conclusion 6 to what that comparison supports.

### Devil's Advocate MAJOR issues (for author response)
- M1 recommendation rests on the hydric component (corroborates SC-2); M2 abstract selects Brazil (corroborates SC-5); M3 Brazil ranking (corroborates SC-4); M4 "mostly method and data" is a residual attribution (corroborates SC-1); M5 who bears the cost of recomputation (corroborates SC-3).
These rows do not create roadmap items by themselves; the author should answer them in the response letter.

### Decision Rationale

The mechanical synthesis fires F2 through two repairable blocks, both on Q3: methodology rigour (R1) and argumentative coherence (DA). Every seat acknowledges that the round-1 problems were addressed: the main conclusion now follows the attribution and moving-normal results, point shares are weighted, the splice is gone, products without shared gauges are separated, and the belt ascent is labelled a construction.

The new problems are two. First, the window-agreement design cannot separate the age of a national map from the relative bias of the present map, because quantity agreement responds to a constant bias differently as the climate warms; the manuscript says as much in §3.2 but reads the Brazilian fall as age in §3.6, the Abstract and Conclusion 6 (R1, EIC, DA C1). Second, the inventory recommendation rests on the hydric component that the paper otherwise treats as uncertain, does not address inventory time-series consistency, and leaves the consequence for default factors implicit (R1, R3, DA). Smaller issues are of precision: one country ranking contradicts Figure 9c, the premise that the national maps are mid-century is inaccurate, and official uses are unsourced (R1, R2).

All of these are repairable with one small reanalysis (offset curve; IPCC zones with each product) and rewriting. Q1 and Q2 stand. A re-review of Q3 is required after revision.

### Blocking Issues (0–3, immutable source order)

| Transport ref | Blocking issue | Source reviewer(s) | Evidence anchor | Resolving roadmap item |
|---------------|----------------|--------------------|-----------------|------------------------|
| R1 | Map age not separable from relative bias in quantity agreement | R1, EIC (DA-corroborated) | text: §2.9 "so it shifts the level of agreement but not its change between windows" | REV-1 |
| R2 | Inventory recommendation rests on the uncertain hydric component | R1, R3 (DA-corroborated) | text: §4 item 6 "mostly through the precipitation thresholds of the latter, so maps used to stratify inventory factors should be recomputed on a cycle" | REV-2 |

---

## Part 2: Revision Roadmap

### Required Revisions (Must Fix)

| Transport ref | Revision Item | Sub-Claim(s) | Severity | Evidence Anchor | Confidence | Source | Obligation class | Cost scope | Bounded consequence |
|---|---|---|---|---|---|---|---|---|---|
| R1 | Compute quantity agreement against uniform temperature offsets of the 1991-2020 map and compare with the window curves (Brazil, Argentina, Colombia); state that pre-1990 windows cannot date a map; reword §2.9, §3.6, the Abstract and Conclusion 6 to what the comparison supports | SC-1 | critical (DA C1, R1 W1); major (R1 W2, EIC W2) | text: §2.9 "so it shifts the level of agreement but not its change between windows" | 4 | R1, EIC (DA C1, M4) | must_fix | re_analysis: §2.9, §3.6, Figure 9a,b, Abstract, §4 | headline_claim_unsupported: age of the national maps |
| R2 | Report the IPCC zone change with each product's anomaly and the share reproduced by products without shared gauges; recommend recomputation together with a consistency layer and reclassification only where products agree | SC-2 | major | text: §3.6 "5.6% changed moisture class, mainly between tropical moist and tropical wet or dry" | 4 | R1, R3 (DA M1) | must_fix | re_analysis: §2.9, §3.6, §3.7, §4 | headline_claim_unsupported: inventory recommendation |
| R3 | State how recomputed zones should enter inventories (recalculate the whole time series, or flag strata rather than switch factors); name intended users and the countries without estimates | SC-3 | major (R3 W1); minor (R3 W4) | text: §4 item 6 "so maps used to stratify inventory factors should be recomputed on a cycle and published with their uncertainty" | 4 | R3 (DA M5) | must_fix | section: §3.7, §4 | misuse_risk: inventory time series |
| R4 | Correct the country statement on IPCC change and drop rankings where intervals overlap | SC-4 | major | text: §3.6 "Brazil the largest change overall (9.6%, 8.4% hydric)" | 5 | R1 (DA M3) | must_fix | sentence: §3.6 | number_inconsistent: country ranking |
| R5 | Give one numerical example of how default factors differ between the zones that are exchanged | SC-6 | major | absence: §3.6 and §3.7 — expected a statement of which Tier 1 factors depend on the zones that changed and the size of the difference; checked §1, §2.9, §3.6, §3.7, §4 item 6 and Figure 9c caption | 4 | R3 | must_fix | sentence: §3.6 | implication_unquantified: inventory consequence |
| R6 | Correct the premise that the national maps are mid-twentieth century; name the editions compared | SC-7 | major | text: §1 "The national maps were drawn from climate data of the mid-twentieth century, and most remain the reference in their countries" | 3 | R2 | must_fix | sentence: §1 | premise_inaccurate: map ages |
| R7 | Source the official uses of life-zone maps, or restrict the list to inventory stratification | SC-8 | major | text: §3.7 "For any official use of life-zone or ecological-zone maps, whether land classification, ecological zoning or the stratification of inventory factors" | 3 | R2 | must_fix | sentence: §3.7 | citation_missing: official uses |

### Suggested Revisions (Should Fix)

| Transport ref | Revision Item | Sub-Claim(s) | Severity | Evidence Anchor | Confidence | Source | Obligation class | Cost scope | Bounded consequence |
|---|---|---|---|---|---|---|---|---|---|
| S1 | Split the last Results sentence of the Abstract; include the Argentine and Colombian results | SC-5 | minor | text: Abstract "Agreement with the Brazilian national map was stable for windows ending up to 1990 and then fell by 8 points;" | 5 | EIC (DA M2) | should_fix | sentence: Abstract | abstract_selective: Q3 |
| S2 | Compute FAO level I at the weighted points with interval; state the estimator of each bar in the Figure 9 caption; move per-country percentages to the figure or SI | SC-11 | minor | figure: Figure 9c (fig9_map_age.png), paired bars per country, FAO level I solid without interval and IPCC hatched with 95% interval | 4 | R1, EIC | should_fix | section: §3.6, Figure 9 | comparison_invalid: estimators |
| S3 | Restrict the Harris (1973) statement to Costa Rica or add sources | SC-9 | minor | text: §3.6 "where stations were scarce, the early maps were drawn partly by tracing vegetation (Harris, 1973)" | 4 | R2 | should_fix | sentence: §3.6 | citation_overextended: Harris |
| S4 | Replace "free of it" for the precipitation-only series; the bias enters through PET | SC-10 | minor | text: §2.9 "the precipitation-only series is free of it" | 5 | R1 | should_fix | sentence: §2.9 | statement_inaccurate: P-only series |
| S5 | Report the Colombian T-only and P-only series and give the station counts in the SI | SC-12 | minor | text: §3.6 "In Colombia, zone agreement rose from 72% for windows ending up to 1990 to 80% after 2000" | 3 | R1 | should_fix | section: §3.6, SI | result_unexplained: Colombia |
| S6 | Generalise the FAO/IPCC comparison: what a scheme registers depends on how its thermal and tropical limits are drawn | SC-13 | minor | text: §1 "(Q3) How far has the climate moved from that of the national maps and from the zones used to stratify greenhouse-gas inventories?" | 4 | EIC | should_fix | sentence: §3.6 | significance_asserted: Q3 |
| S7 | Resolve or remove placeholders | SC-14 | minor | text: §3.3 "For Latin America, their changed share was [PENDENTE: recorte latino-americano de Elsen et al. (2022)]." | 5 | EIC | should_fix | sentence: §3.3, header, back matter | submission_readiness: placeholders |
| S8 | List the method differences of the Argentine map in Table S1 or Appendix S4 | SC-15 | minor | absence: §2.9 and §3.6 — expected a statement of the method differences between the Argentine map and this classification besides the frost rule; checked §2.3, §2.9, §3.2, §3.6 and Table S1 heading | 3 | R2 | should_fix | section: SI | method_difference_unstated: Argentina |
| S9 | Cite the code repository with version and give the level I table in the SI | SC-16 | minor | text: §2.9 "(27 classes; aggregation of their code)" | 5 | R2 | should_fix | section: §2.9, SI | reproducibility: level I mapping |
| S10 | State that the IPCC default map is not reproduced and how its data differ | SC-17 | minor | absence: §2.9 — expected a statement that the IPCC default map is not reproduced and how its data differ; checked §2.9, §3.6, §3.7 and Figure S2 caption | 4 | R3 | should_fix | sentence: §2.9 | interpretation_risk: IPCC map |
| S11 | Call the FAO Holdridge zones "proposed" in Conclusion 6 | SC-18 | minor | text: §4 item 6 "9.4% of the area changed FAO level I Holdridge ecological zone" | 4 | R3 | should_fix | sentence: §4 | interpretation_risk: FAO zones |

### Source-Traceability Checklist

- [ ] R1 — obligation `must_fix`: age versus bias in window agreement (SC-1; DA C1)
- [ ] R2 — obligation `must_fix`: product consistency of IPCC zone change (SC-2)
- [ ] R3 — obligation `must_fix`: inventory time-series consistency and users (SC-3)
- [ ] R4 — obligation `must_fix`: country ranking (SC-4)
- [ ] R5 — obligation `must_fix`: inventory consequence (SC-6)
- [ ] R6 — obligation `must_fix`: map ages in the Introduction (SC-7)
- [ ] R7 — obligation `must_fix`: sources for official uses (SC-8)
- [ ] S1 to S11 — obligation `should_fix`

### Response Letter Template
Respond to every item (R1 to R7, S1 to S11, and the DA MAJOR rows M1 to M5) using `templates/revision_response_template.md` (Reviewer comment, Author response, Change made with location).

## Part 3: Reviewer Report Summary (Appendix)

### Journal-Fit Review Report Summary
- Recommendation: D5 warn, D6 warn (signal: Minor Revision) | Confidence: 4
- Key Point: the reframed thermal-versus-hydric question suits the readership; Q3 needs a clearer general message, and Conclusion 6 overstates §3.6.

### Reviewer 1 (Methodology) Summary
- Recommendation: D1 block (repairable), D3 warn | Confidence: 4
- Key Point: Q1 and Q2 are now well designed; the window-agreement design cannot separate map age from relative bias, and the IPCC hydric change lacks a product test.

### Reviewer 2 (Domain) Summary
- Recommendation: D2 warn | Confidence: 3
- Key Point: the national maps are treated more fairly; the premise on map ages, the reading of Harris (1973) and the official uses need correction or sources.

### Reviewer 3 (Perspective) Summary
- Recommendation: D4 warn | Confidence: 4
- Key Point: useful for inventory compilers, but the recommendation must address time-series consistency, the size of factor changes and the users left out.

### Devil's Advocate Summary
- Recommendation: N/A — findings only
- Key Challenge: Q3 shows that the present map is warmer than the Brazilian map, not how old the map is (C1, validated); the policy recommendation rests on the hydric component.

## Attachment: Suggested-Reference Check (advisory, #1001)

Suggested-reference check (script output, not a reviewer finding; #1001)
Seats read: R2, R3 (complete).

| Seat | # | Reference | Result |
|---|---|---|---|
| R2 | 1 | Espinal, L. S. (1977) "Zonas de vida o formaciones vegetales de Colombia: memoria explicativa sobre el mapa ecológico" | Title not matched; no DOI or arXiv ID to check |
| R2 | 2 | INRENA (1995) "Mapa ecológico del Perú: guía explicativa" | Found in an index |
| R3 | 1 | IPCC (2006) "2006 IPCC Guidelines for National Greenhouse Gas Inventories, Volume 1, Chapter 5: Time Series Consistency" | Title not matched; no DOI or arXiv ID to check |

"Found" means an index holds a record with this DOI or arXiv ID and title, or with this title. It does not show that the work supports the recommendation, or that the authors and year are right.

## Attachment: Reviewer Claim Check (advisory, #1002)

The judge answered 29 of 29 findings from 5 reviewers: it marked 1 as contradicted, and 11 cannot be checked from the manuscript alone.

The judge marked these findings as contradicted by the manuscript. The script checked only the words of each quote: that they occur in the manuscript, or, for words the finding quotes, that they do not. The judge gave the locations, and the script did not check them. Read each quote to decide:
- Reviewer 2 · W1: The national maps are not all mid-twentieth century
  > “Points were post-stratified inside each country by the zone of the 1991-2020 map (906 points in Brazil, 2,964 in Argentina and 452 in Colombia)” (§2.9, paragraph 1 (Colombia also discussed in §3.6))

The author decides what to do with each row. This check does not change the decision, the consensus counts, or the Revision Roadmap. The judge is the session model; as this judge, the #1002 contrast test passed Claude Opus 5.5 and Claude Fable 5.1 (gpt-6-astra and Gemini 4 Argon passed it in part one, through other transports); other models are untested.

Note: the judge subagent was given file-read and file-write access to load prompt.md and save its reply, instead of a tool-less call with the prompt inline; it read no other file.

## Attachment: Acronym Check (advisory, #849)

### Acronym check (advisory; no reply needed)
Coverage: body, English abstract (partial)
Not in this input: Chinese abstract.
Not checked:
- Body, line 59: PET (the initials before its parentheses do not spell it)

| Scope | Line | Rule | Acronym | Uses |
|---|---|---|---|---|
| Body | 3 | Not defined | AFILIA | 1 |
| Body | 3 | Not defined | ES | 1 |
| Body | 33 | Not defined | ERA5 | 18 |
| Body | 47 | Not defined | CHELSA | 11 |
| Body | 47 | Not defined | GADM | 1 |
| Body | 51 | Not defined | CHIRPS | 1 |
| Body | 51 | Not defined | CRU | 29 |
| Body | 51 | Not defined | GHCN | 1 |
| Body | 51 | Not defined | GLO | 1 |
| Body | 51 | Not defined | GPCC | 7 |
| Body | 51 | Not defined | GSOD | 1 |
| Body | 51 | Not defined | INMET | 1 |
| Body | 51 | Not defined | TS | 29 |
| Body | 51 | Not defined | WMO | 1 |
| Body | 55 | Not defined | DA | 1 |
| Body | 57 | Not defined | BT | 3 |
| Body | 95 | Not defined | ESA | 4 |
| Body | 105 | Not defined | CCI | 2 |
| Body | 195 | Not defined | CSV | 1 |
| Body | 212 | Not defined | CAPES | 1 |
| Body | 212 | Not defined | UTFPR | 1 |
| Body | 216 | Not defined | APP | 1 |
| Body | 216 | Not defined | DO | 1 |
| Body | 216 | Not defined | ZENODO | 1 |
| Body | 237 | Not defined | LM | 1 |
| Body | 237 | Not defined | SA | 1 |
| EN abstract | 21 | Not defined | CHELSA | 2 |
| EN abstract | 21 | Not defined | FAO | 2 |
| EN abstract | 21 | Not defined | IPCC | 2 |
| EN abstract | 23 | Not defined | CRU | 1 |
| EN abstract | 23 | Not defined | TS | 1 |
