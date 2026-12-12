# Field Analysis Report

## Paper Basic Information
- **Title**: Holdridge life zones of continental Latin America at 1 km, validated against national life-zone maps, and their observed shifts since 1961
- **Abstract length**: about 300 words (structured abstract)
- **Full text length**: about 5,800 words including references
- **Number of references**: 36

## Field Analysis

| Dimension | Analysis Result |
|-----------|----------------|
| Primary Discipline | Biogeography and bioclimatology (bioclimatic classification of vegetation zones) |
| Secondary Disciplines | Climatology and gridded climate data; mountain ecology and climate change detection; remote sensing of ecosystem function |
| Research Paradigm | Quantitative research |
| Methodology Type | Statistical modelling and geospatial classification (gridded classification, delta method, trend tests with FDR, Monte Carlo error propagation, map comparison and intensity analysis) |
| Target Journal Tier | Global Ecology and Biogeography (author-confirmed on 2026-12-12); criterion binding `criteria_binding_unavailable` (no criteria manifest resolved) |
| Paper Maturity | Revised draft: full IMRaD structure and results with numbers, but placeholders remain (co-authors, DOIs, figure 3 and figure 8 not final, statements on ethics, funding and contributions absent) |

## Target Journal
Global Ecology and Biogeography, confirmed by the author on 2026-12-12. No `ReviewTargetContext` or criteria manifest was resolved, so criterion binding stays `criteria_binding_unavailable`: the Journal-Fit Reviewer reads the paper from the viewpoint of this journal's readership, but the panel makes no claim of alignment with the journal's formal criteria.

## Coverage

| Part | Status |
|------|--------|
| Body sections (Abstract, Introduction, Methods 2.1 to 2.6, Results and discussion 3.1 to 3.6, Conclusions) | read |
| Equations (eq. 1 to eq. 4) | read |
| Tables | none |
| Figures 1 to 8 | read (from the image files listed in the manuscript, by the author's permission of 2026-12-12) |
| Embedded images | none |
| Appendices / supplementary material | none |
| References | read |

Figures were read from `atlas/en/fig_zonas`, `fig_ejes`, `fig_cambio`, `fig_velocidad`, `fig_tendencias`, `fig_normales`, `figuras/results/r06_v05_agreement_variants`, `r07_v09_monte_carlo`, `r11_holdridge_space_time_to_limit` and `figuras/validation/v06_functional`. Figure 3 is three separate panels, not a composed figure. The caption of Figure 8 ("Attribution and consistency of change across products") does not match the file it points to (`r11`: direction rose, Holdridge-space vectors and time to the next zone limit).

## Reviewer Configuration Cards

### Reviewer Configuration Card #1

**Role**: EIC
**Display role**: Journal-Fit Reviewer
**Identity Description**: Senior biogeographer with editorial experience on continental vegetation and bioclimatic mapping papers, familiar with global classification products (Köppen, Holdridge, biome models) and with data papers that release maps.
**Review Focus**:
  1. Check whether the contribution beyond global life-zone products is stated and demonstrated, in particular the altitudinal belts and the comparison with national maps [§1, para 3 and 4]
  2. Check whether the hypotheses H1 to H5 are answered explicitly in the results and conclusions [§1, para 4; §3.3 to §3.5; §4]
  3. Check whether the manuscript balances a data product and a change analysis within one paper, and whether the length and number of analyses suit a single research article [whole manuscript]
  4. Check whether the figure set carries the argument, given that Figure 3 is not composed and the caption of Figure 8 does not match its file [Figures 3 and 8; figure list]
**Will particularly care about**: Whether a reader outside Latin America learns something general about life-zone change that a global study would not show.
**Possible blind spots**: Technical validity of the frost model, trend statistics and Monte Carlo design.

### Reviewer Configuration Card #2

**Role**: Peer Reviewer 1
**Display role**: Peer Reviewer 1
**Identity Description**: Spatial statistician and climatologist specialising in gridded climate data validation, homogeneity and trend detection, with experience in delta-method downscaling and multiple-testing control on gridded fields.
**Review Focus**:
  1. Check whether the delta method for 1961-1990 (TerraClimate anomalies added to CHELSA, precipitation ratio with a 10 mm floor) can create or suppress zone changes, and whether its effect is tested [§2.4, eq. 4; §3.5]
  2. Check the trend design: Mann-Kendall with Hamed-Rao correction, Sen slope, Benjamini-Hochberg FDR at 0.1° on TerraClimate, and the inhomogeneity risk of TerraClimate and CRU TS station input over 1981-2024 and before 1930 [§2.4; §3.4]
  3. Check whether the Monte Carlo error model (variogram of station residuals, independent T and P fields) and the point sample used for attribution and consistency support the reported shares and probabilities, including the diagonal banding visible in the probability and entropy maps over southern Brazil, Paraguay and northern Argentina [§2.6, para 2; §2.5; §3.6; Figure 3, r07 left and middle panels]
  4. Check the moving-normals design, where the product switches from CRU TS to TerraClimate in 1957 and windows ending before 1960 already differ from 1961-1990 in about 15% of the area [§2.4, para on moving normals; §3.5; Figure 7]
**Will particularly care about**: Whether differences between two 30-year normals built from different products are separated from data artefacts.
**Possible blind spots**: Ecological meaning of the Holdridge classes and the history of the national maps.

### Reviewer Configuration Card #3

**Role**: Peer Reviewer 2
**Display role**: Peer Reviewer 2
**Identity Description**: Tropical montane ecologist and Holdridge-system specialist with field experience in the Andes and Central America, familiar with the national life-zone maps (Peru, Colombia, Costa Rica, Guatemala, Argentina) and with literature on upslope shifts of montane vegetation.
**Review Focus**:
  1. Check whether the implementation choices (frost line, latitude correction of biotemperature, region from sea-level biotemperature, hexagon assignment) follow Holdridge (1967) and Lugo et al. (1999), and whether departures are justified [§2.3; §3.1]
  2. Check the harmonization of national legends and the area-based agreement with national maps, including what can and cannot be concluded without spatial comparison (H4) [§2.6 V5; §3.2]
  3. Check whether the reported belt ascent and climate velocity are compared with observed upslope shifts of species, treelines or vegetation in the Andes and Mexico, and whether the literature on these is cited [§3.3, para 4; §1]
  4. Check how much of the mapped change is a relabelling across a classification threshold rather than a shift of the zone, for example the long "other (region ↔ belt)" lines in southern Brazil and Mexico and the wide intervals of belt shift in the Andes between 25° S and 10° S [§3.3; Figure 4 middle panel; Figure 5 lower panels]
  5. Check who the manuscript assumes will use the maps and benefit from them (national agencies, conservation planning, communities in the Andes and Central America), who bears the cost of the classified change, and which users or regions are left out of the validation and discussion [§1, para 2; §3.2; §3.6; Data availability]
**Will particularly care about**: Whether the "shifts" are ecological shifts or bioclimatic re-labelling, and how this is worded.
**Possible blind spots**: Statistical details of FDR and variogram fitting.

### Reviewer Configuration Card #4

**Role**: Peer Reviewer 3
**Display role**: Peer Reviewer 3
**Identity Description**: Remote-sensing ecologist working on ecosystem function and land cover in Latin America (productivity, biomass, tree cover, savanna and fire ecology), with an applied view of how classification maps are used in conservation and land-use planning.
**Review Focus**:
  1. Check whether the functional validation (Kruskal-Wallis ε² on tree cover, biomass, NPP, canopy height, GEDI at low-human-modification points) shows that zones carry ecological meaning beyond the climate variables that define them, and whether the per-province medians (for example the single subtropical NPP point at province 2) rest on enough sites [§2.6 V6; §3.2; Figure 3, v06 panels]
  2. Check how savannas, fire and land use (Cerrado, Chaco, Llanos) are treated when interpreting dry and moist forest zones and their change [§3.2, ecosystem function; §3.6]
  3. Check whether the products released (maps, site, Earth Engine app) are described with enough information on resolution, uncertainty layers and intended use for practitioners [Data availability; §2.6, last para]
**Will particularly care about**: Whether a manager could use the change and uncertainty maps without over-reading pixel-level change.
**Possible blind spots**: The internal logic of the Holdridge diagram and climate trend statistics.

## Stakeholder Coverage

Seat: Card #3 (Peer Reviewer 2), Review Focus item 5
Check: who the manuscript assumes will use and benefit from the maps, who bears the cost of the classified change, and which users or regions are left out of the validation and discussion [§1, para 2; §3.2; §3.6; Data availability]
Competence basis: field experience in the Andes and Central America and familiarity with the national agencies that produced the life-zone maps

## Review Strategy Recommendations
- The manuscript reports many analyses (V1 to V10, sections 3.3 to 3.5) with numbers taken from project logs; reviewers should check internal consistency of numbers between abstract, results and conclusions.
- Tension expected between Card #2 (data artefacts of the delta method and products) and Card #3 (ecological reading of the shifts); the synthesizer should weigh both.
- Figures were read; Figures 3 and 8 are provisional, and reviewers should separate findings about content from findings about the unfinished layout.
