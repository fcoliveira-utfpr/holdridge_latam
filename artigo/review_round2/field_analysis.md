# Field Analysis Report (round 2)

## Paper Basic Information
- **Title**: Thermal or hydric? Partitioning the observed change in Holdridge life-zone climates of continental Latin America
- **Abstract length**: about 400 words (structured abstract, GEB format)
- **Full text length**: about 9,900 words including references and figure captions; Supporting Information about 5,500 words
- **Number of references**: 58 (main text)

## Field Analysis

| Dimension | Analysis Result |
|-----------|----------------|
| Primary Discipline | Biogeography and bioclimatology (Holdridge life-zone classification and its change) |
| Secondary Disciplines | Climatology and climate-data uncertainty (gridded products, detection against variability); mountain ecology; environmental policy (greenhouse-gas inventory stratification, national land-classification maps) |
| Research Paradigm | Quantitative research |
| Methodology Type | Geospatial classification and statistical analysis: delta method, design-weighted point attribution, multi-product consistency, moving 30-year normals with bootstrap, area-based map agreement, reclassification into FAO and IPCC zone schemes |
| Target Journal Tier | Global Ecology and Biogeography, research article (author-confirmed 2026-12-12; the LaTeX uses an Elsevier template, which the author has not reconciled with this target); criterion binding `criteria_binding_unavailable` |
| Paper Maturity | Revised draft after round 1 (major revision), with a new question (Q3) added; placeholders remain (co-authors, funding, DOI of the library, Zenodo DOI, app URL) |

## Target Journal
Global Ecology and Biogeography, research article (author-confirmed 2026-12-12). No criteria manifest was resolved, so criterion binding is `criteria_binding_unavailable`; the Journal-Fit Reviewer reads the paper from the viewpoint of this readership without claiming alignment with formal journal criteria.

## Coverage

| Part | Status |
|------|--------|
| Body sections (Abstract; 1 Introduction; 2.1 to 2.9; 3.1 to 3.8; 4 Conclusions; back matter) | read |
| Equations (eq. 1 to eq. 4) | read |
| Tables in the main text | none |
| Figures 1 to 8 (PNG files under `figuras/manuscript/` and `atlas/en/fig_ejes.png`) | not read in Phase 0 (supplied; to be opened by the panel) |
| Figure 9 (`figuras/manuscript/fig9_map_age.png`) | read |
| Supporting Information: Appendices S1 to S4, Tables S1 and S2 (`supporting_information.md`) | read (headings and Q3-related parts; tables not checked cell by cell) |
| Figure S1 (`figuras/manuscript/figS_mc_limits.png`) | not read in Phase 0 (supplied) |
| Figure S2 (`figuras/manuscript/figS_fao_ipcc_maps.png`) | read |
| Round 1 reports and response (`review_round1/`) | available; used only for continuity of the cards |
| References | read |

Figures 1 to 8 and S1 were supplied as files but not opened at this phase; no card says what they contain beyond their captions.

## Reviewer Configuration Cards

### Reviewer Configuration Card #1

**Role**: EIC
**Display role**: Journal-Fit Reviewer
**Identity Description**: Senior Associate Editor of *Global Ecology and Biogeography*, biogeographer working on macroecological classifications of climate and vegetation and on observed climate-change detection at continental scale.
**Review Focus**:
  1. Check whether the three questions Q1 to Q3 form one argument or whether Q3 (national maps and inventory zones) reads as a second paper; check the fit of the title and abstract to all three [§1, last two paragraphs; Abstract; Title]
  2. Check whether the general claim (robust change is thermal; hydric change is of the order of product disagreement) is supported beyond Latin America, as a GEB reader would need [§1, para 1; §4]
  3. Check length and density: number of analyses and numbers per paragraph against what the readership can follow [§3.3 to §3.6; Figures 5, 6, 9]
  4. Check whether the website section (now "An updatable map") belongs in a research article [§2.8; §3.8]
**Will particularly care about**: Whether the paper offers a transferable insight about classification change, not a regional data report.
**Possible blind spots**: Technical validity of the window-agreement design and of the IPCC decision-tree implementation.

### Reviewer Configuration Card #2

**Role**: Peer Reviewer 1
**Display role**: Peer Reviewer 1
**Identity Description**: Climate-data scientist specialising in gridded precipitation and temperature products, detection and attribution against internal variability, and bootstrap inference on spatial samples.
**Review Focus**:
  1. Check the window-agreement design: whether post-stratification by the 1991-2020 zone, the bootstrap of points, and the use of CRU TS anomalies relative to its own 1991-2020 normal allow the fall in agreement after 1990 to be read as climate change rather than a construction effect (the 2020 window equals the map by construction) [§2.9, para 1; §3.6, para 1; Figure 9a,b]
  2. Check the argument that the warm bias of monthly biotemperature is constant across windows and therefore cancels in the change of agreement [§2.9, para 1; §3.6, para 1]
  3. Check the IPCC zone computation: PET scaling by Holdridge PET, frost days from interpolated maps, the point weights and the 30-year-pair noise reference [§2.9, para 2; §3.6, para 2; Figure 9c; Figure S2c]
  4. Check consistency of the numbers of Q3 between abstract, §3.6, conclusion 6 and the figures [Abstract Results; §3.6; §4 item 6; Figure 9; Figure S2]
**Will particularly care about**: Whether the new quantitative claims follow from designs whose artefacts are tested.
**Possible blind spots**: Ecological and policy meaning of the zone schemes.

### Reviewer Configuration Card #3

**Role**: Peer Reviewer 2
**Display role**: Peer Reviewer 2
**Identity Description**: Tropical biogeographer and Holdridge-system specialist familiar with the national life-zone maps of Latin America (Brazil, Argentina, Colombia, Central America) and with how they were made.
**Review Focus**:
  1. Check the stated data periods of the national maps and the use of Derguy et al. (2019) and Tres et al. (2020) as dated references; check what the area-only comparison can show about map age [§2.9, para 1; §3.6, para 1; §1, para 3]
  2. Check the reading of Harris (1973) and the claim that disagreement is "mostly method and data, not age" against the evidence in Figure 9 [§3.6, para 1]
  3. Check the FAO level I aggregation (Audebert et al., 2024) and its thermal/hydric split by latitudinal row [§2.9, para 2; §3.6, para 2; Figure S2a,b]
  4. Check the literature on uses of life-zone maps in Latin American policy (land classification, ecological zoning) that the new paragraph invokes, and whether claims are sourced [§3.7, last para; §1, para 3]
**Will particularly care about**: Whether the national maps are treated fairly as products of their time and method.
**Possible blind spots**: Statistical detail of the bootstrap and of FDR trends.

### Reviewer Configuration Card #4

**Role**: Peer Reviewer 3
**Display role**: Peer Reviewer 3
**Identity Description**: Specialist in greenhouse-gas inventories of the AFOLU sector and IPCC methodology (Tier 1 to Tier 3 stratification, emission factors by climate and ecological zone), with experience advising Latin American inventory agencies.
**Review Focus**:
  1. Check how the manuscript describes the role of IPCC climate zones and FAO ecological zones in Tier 1 factors, and whether the implications drawn (recompute on a cycle, publish uncertainty) follow from the results [§1, Q3 paragraph; §3.6, para 2; §3.7, last para; §4 item 6]
  2. Check whether the reported share of area changing IPCC zone is translated into inventory consequences correctly, or whether that step is left implicit [§3.6, para 2; Figure 9c]
  3. Check who the manuscript assumes will use the recomputed maps (inventory agencies, national mapping institutes, planners), who bears the cost of changing zone assignments, and which countries or users are left out (e.g., countries with few points) [§3.6, para 2; §3.7, last para; §3.8; Figure 9c]
**Will particularly care about**: Whether the policy message is precise about what changes in an inventory when a zone changes.
**Possible blind spots**: Holdridge internals and climate trend statistics.

## Stakeholder Coverage

Seat: Card #4 (Peer Reviewer 3), Review Focus item 3
Check: who the manuscript assumes will use the recomputed maps, who bears the cost of changing zone assignments, and which countries or users are left out [§3.6, para 2; §3.7, last para; §3.8; Figure 9c]
Competence basis: experience advising Latin American inventory agencies on IPCC stratification

## Review Strategy Recommendations
- Round 1 was a major revision; this round should check the new Q3 material most closely and the coherence of the whole after it was added.
- Tension expected between Card #2 (construction effects in the window design) and Card #4 (policy reading of the zone changes).
- Figures 1 to 8 and S1 are unchanged since round 1 apart from numbering; the panel should open them before commenting on them.
