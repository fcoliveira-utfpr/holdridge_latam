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
trigger: "Adjacent-field relevance is plausible but under-substantiated"

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

criteria_binding_unavailable

Reviewer identity (Card #4): remote-sensing ecologist working on ecosystem function and land cover in Latin America (productivity, biomass, tree cover, savanna and fire ecology), with an applied view of how classification maps are used in conservation and land-use planning. I am an outsider to the internal logic of the Holdridge diagram and to climate-trend statistics, and I do not judge them here. My question is narrower: could a conservation planner, land-use agency or ecosystem ecologist use these maps and change layers correctly, and are the claims the paper makes about ecological meaning and relevance outside bioclimatology backed by evidence?

Overall, the product is unusually well validated for a bioclimatic classification. Comparing it with the national life-zone maps and separating consistent from raw change are what applied users need most. The weaknesses lie in the step from the bioclimatic envelope to ecological and applied meaning. The language of the conclusions, the treatment of savannas, and the missing guidance on proper use all leave room for adjacent-field readers to over-read the change layers. None of these is fatal, and all can be fixed without new primary data. Calibration Status: `NOT_CALIBRATED`.

### S1: Validation against the national maps gives continuity with the products agencies already use
The V5 comparison bridges this map and the legacy national maps (Tosi, Espinal & Montenegro, Bolaños & Watson) that forestry and planning agencies still use. It also shows that the 1961-1990 reconstruction agrees better with those maps than the 1991-2020 one, which tells practitioners how to read the old maps today.
**Evidence Anchor**: text: §3.2 "Quantity agreement with the national maps reached 97% (thermal class), 82% (humidity) and 80% (zone) in Colombia"

### S2: Consistent change is separated from raw change
Reporting a consistent-change fraction across three products, and showing that hydric change is much less robust (16% consistent in Paraguay), is exactly the information a manager needs to avoid acting on product-dependent change.
**Evidence Anchor**: text: §3.5 "The consistent change is therefore about 7.3% of Latin America, against 11.8% of raw change."

### S3: Outputs are multilingual and at the unit level
An atlas in ES/PT/EN with summaries for each first-level unit, plus an Earth Engine app, lowers the barrier for regional agencies and non-English-speaking practitioners. This is a real contribution to uptake.
**Evidence Anchor**: text: Data availability "An interactive map and atlas in Spanish, Portuguese and English, with summaries for each country and first-level unit"

### S4: The functional validation is a test from outside climate
Testing whether zones separate tree cover, biomass, NPP and canopy height at points with low human modification, using a spatial block bootstrap, brings independent remote-sensing evidence into a field that has often validated climate classifications only against other climate data.
**Evidence Anchor**: figure: Fig 3, v06 panels — median and IQR of NPP, GEDI AGBD and canopy height by humidity province at natural points

### W1: "Life zones are shifting" invites readers to equate a change in the climatic envelope with ecosystem change
The abstract and conclusions describe the shift of a climate-defined classification in language that ecologists, conservation planners and journalists will read as observed vegetation or ecosystem change ("life zones ... are shifting", "tropical dry forest to tropical moist forest, 250,000 km²"). The paper never tests whether pixels that changed zone show any concurrent change in vegetation structure or function. Nor does it state that a zone change marks a change in bioclimatic potential, which vegetation may follow with long lags or not at all, given land use, fire and soils. For an adjacent-field reader this is the main source of misuse.
Proposed fix: (a) in the Abstract, §3.3 and the Conclusions, use "bioclimatic life-zone conditions" or "the climate envelope of life zones"; (b) add one paragraph in §3.6 stating what a zone change does and does not imply for vegetation; (c) optionally, at the V6 natural points, compare remote-sensing trends (e.g. tree cover or NDVI since 2000) between points that changed zone and points that did not, or state explicitly that this was not tested.
**Severity**: Major
**Evidence Anchor**: text: Abstract, Main conclusions "The life zones of Latin America are shifting at a rate that already exceeds early twentieth-century variability"
**Confidence**: 4 — remote-sensing ecologist; familiar with how classification-change maps are reused in conservation and policy

### W2: Products are released without uncertainty layers or guidance on intended use
The Data availability statement lists the 1 km maps, variables, trends and validation tables. It does not say whether the per-pixel probability of keeping the zone (V9; 19% of the area below 0.5), the three-product consistency mask (§3.5) or the interannual stability (V10) are released as layers. Nor does it give guidance on scale of use: the change products are 1 km, but the consistency analysis was run at 10,000 points and the Monte Carlo map at about 4 km. Without these, a manager will use the raw 11.8% change map (Fig 4 shows raw change only) at pixel level.
Proposed fix: release the probability, entropy, consistency and stability layers alongside the zone maps. Add an "intended use and limits" paragraph (recommended aggregation scale, no pixel-level decision-making, which layer to use for which question). Overlay or hatch the consistent-change mask in Fig 4.
**Severity**: Major
**Evidence Anchor**: text: Data availability "The 1 km maps (1961-1990 and 1991-2020), variables, trends and validation tables are available in the GitHub release"
**Confidence**: 4 — applied experience with how land-cover products are taken up by agencies

### W3: Savannas carry forest zone names, and the "wetter" dry-to-moist forest transition is easy to misread for the Cerrado, Chaco and Llanos
The paper rightly notes that fire and soil define the Neotropical savannas and are outside the Holdridge criteria. It does not follow through on what this means for interpretation. Large savanna areas are labelled tropical dry or moist forest. The largest transition reported (tropical dry to tropical moist forest, 250,000 km²) is described as a move toward a forest type, with no statement of how much of it falls in savanna or grassland biomes. Readers in restoration and climate-mitigation policy could take such labels as support for tree planting or afforestation in grassy biomes, a known risk in the savanna-ecology literature (Veldman et al., 2015). Under the alternative-stable-states view of savanna and forest (Staver et al., 2011; Hirota et al., 2011), the same climate can support either biome, so a zone label is not a prediction of forest.
Proposed fix: report the share of the map, and of the mapped change, that falls in RESOLVE savanna and grassland biomes (the data are already in V6). Mark those areas in Fig 1 and Fig 4, or state in the legend that zone names denote bioclimatic potential. Add two or three sentences in §3.6 citing the savanna literature.
**Severity**: Major
**Evidence Anchor**: text: §3.2, Ecosystem function "Fire and soil define these savannas and are absent from the Holdridge criteria."
**Confidence**: 4 — savanna and fire ecology is within my competence

### W4: The functional validation does not show that zones add ecological information beyond the continuous climate variables or other classifications
The high ε² values show that zones partition vegetation structure, but tree cover, biomass and NPP are themselves driven by the same precipitation and temperature gradients that define the zones. An adjacent-field reader choosing a stratification (Holdridge vs Köppen-Geiger vs ecoregions vs continuous climate) needs to know whether the life zones explain more than a comparable alternative. Since ε² rises with the number of classes, and 92 zones is far more than most alternatives, the raw values cannot be compared. The Conclusions' claim that the map "separates vegetation structure and productivity" is true but not yet discriminating.
Proposed fix: at the same V6 points, compute ε² (or the variance explained) for Köppen-Geiger classes at 1 km (Beck et al., 2018), RESOLVE ecoregions, and binned continuous BT and P with the same number of classes. Alternatively, report how much the zone adds to a model on continuous BT and P. This is a modest extra analysis on data already in hand.
**Severity**: Major
**Evidence Anchor**: text: §3.2, Ecosystem function "Zones separated the observed vegetation at natural sites with Kruskal-Wallis ε² of 0.78 for tree cover"
**Confidence**: 3 — competent in remote-sensing validation; the choice of benchmark is partly a design matter for Reviewer 1

### W5: Some per-province medians in the functional figure appear to rest on few sites
In the v06 NPP panel, the subtropical median at humidity province 2 (about 1.8 kg C m⁻² yr⁻¹) is well above every tropical median and above the reported tropical saturation of about 1.1. It also has a very narrow IQR, which points to a small sample. Readers outside the field will take such points as ecological facts.
Proposed fix: print n per point, suppress or grey out medians with n below a stated threshold (e.g. 30), and check whether that point is a small cluster of sites (e.g. one region of the Atlantic Forest).
**Severity**: Minor
**Evidence Anchor**: figure: Fig 3, v06 NPP panel — subtropical median at humidity province 2 near 1.8 kg C m⁻² yr⁻¹ with narrow IQR
**Confidence**: 3 — inferred from the plotted values; sample sizes are not shown

### W6: Lines that follow thresholds in the change and uncertainty maps could be read as real features
Fig 4 shows a sharp continuous grey band of "other (region ↔ belt)" change across southern Brazil, Paraguay and the Mexican plateau that follows the frost boundary. The text shows the frost rule is very sensitive (0.1 vs 0.5 frost days changes 49% of Paraguay). The V9 probability map also shows straight linear bands over Paraguay and southern Brazil. Planners will read sharp lines as real boundaries of change.
Proposed fix: explain these features in the captions (frost threshold; grid or interpolation seams), and consider a hatched "rule-sensitive" mask where the frost or critical-temperature choice changes the zone.
**Severity**: Minor
**Evidence Anchor**: figure: Fig 4, centre panel — grey "other (region ↔ belt)" band along the frost boundary in southern Brazil and Paraguay
**Confidence**: 3 — visual reading of the figures; whether the bands are artefacts is for the authors to confirm

### W7: Headline area shares are given without the intervals already computed
Users in ecosystem accounting and conservation targeting work with area totals. The text reports point areas (e.g. tropical moist forest 31.1%; humid province 48.4%), but the V9 panels show that for several classes (T6, T7, humid, perhumid) the deterministic map area lies outside the Monte Carlo 95% interval. This matters for anyone who uses the areas as baselines.
Proposed fix: report Monte Carlo intervals next to the headline areas in §3.1 and the Abstract. Explain in one sentence why the map and the ensemble mean differ: noise spreads pixels away from the modal class, so the deterministic map is not the expected area.
**Severity**: Minor
**Evidence Anchor**: figure: Fig 3, r07 right panels — map area for humid and perhumid provinces and T6/T7 outside the Monte Carlo 95% CI
**Confidence**: 3 — reading of the figure; the statistical treatment is for Reviewer 1

### W8: Intended users and applications are not stated
The Introduction defines the gaps purely within the life-zone literature, and the paper never says who is expected to use the map or for what. Possible users include national forestry agencies that still use life zones for zoning and payment-for-ecosystem-services schemes, agricultural suitability work, and protected-area representativeness. Nor does it say that much of the mapped dry and moist forest area is now cropland or pasture, so that zones there describe potential rather than present ecosystems. Naming users would sharpen the relevance for adjacent fields and help the authors prioritise which layers and caveats to release (W2).
Proposed fix: add two or three sentences on intended uses in §1 and in the Data availability or Limitations, plus a sentence on the gap between potential and current land cover (MapBiomas-type land-cover products could be cited as the complement).
**Severity**: Minor
**Evidence Anchor**: absence: §1 Introduction and §4 Conclusions — expected a statement of intended users and applications of the maps; checked §1, §3.6, §4, Data availability
**Confidence**: 4 — applied perspective on map uptake in Latin American agencies

### Cross-disciplinary reading recommendations
- Staver, Archibald & Levin (2011), Science: savanna and forest as alternative biome states under the same climate; directly relevant to W3.
- Hirota, Holmgren, van Nes & Scheffer (2011), Science: resilience of tropical forest and savanna, and bimodality of tree cover; relevant to W3 and to reading the tree-cover ε².
- Veldman et al. (2015), "Tyranny of trees in grassy biomes", Science (letter): the risk of afforesting grassy biomes; relevant to the W3 caveat. Bibliographic details beyond title, year and journal are uncertain.
- Beck et al. (2018), Scientific Data: 1 km Köppen-Geiger maps, a natural benchmark for W4.
- Souza et al. (2020), Remote Sensing: MapBiomas Collection for Brazil, a land-cover complement for W8. Exact title and page details are uncertain.

~~~yaml suggested-references
- title: "The global extent and determinants of savanna and forest as alternative biome states"
  authors: ["Staver, A. C.", "Archibald, S.", "Levin, S. A."]
  year: "2011"
  doi: "10.1126/science.1210465"
  arxiv_id: null
- title: "Global resilience of tropical forest and savanna to critical transitions"
  authors: ["Hirota, M.", "Holmgren, M.", "Van Nes, E. H.", "Scheffer, M."]
  year: "2011"
  doi: null
  arxiv_id: null
- title: "Tyranny of trees in grassy biomes"
  authors: ["Veldman, J. W."]
  year: "2015"
  doi: null
  arxiv_id: null
- title: "Present and future Köppen-Geiger climate classification maps at 1-km resolution"
  authors: ["Beck, H. E.", "Zimmermann, N. E.", "McVicar, T. R.", "Vergopolan, N.", "Berg, A.", "Wood, E. F."]
  year: "2018"
  doi: "10.1038/sdata.2018.214"
  arxiv_id: null
- title: "Reconstructing three decades of land use and land cover changes in Brazilian biomes with Landsat archive and Earth Engine"
  authors: ["Souza, C. M., Jr."]
  year: "2020"
  doi: null
  arxiv_id: null
~~~

### Questions for authors
1. Of the 250,000 km² that moved from tropical dry to tropical moist forest, what share lies in RESOLVE savanna or grassland biomes, and what share is currently under agriculture?
2. Which of the uncertainty products (V9 probability, entropy, three-product consistency, V10 stability) will be released as rasters, and at what resolution?
3. How many natural points support each median in the v06 panels?
