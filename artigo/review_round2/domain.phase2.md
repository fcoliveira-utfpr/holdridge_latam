contract_role: domain

## Dimension Scores

### D1: methodology_rigor
score: not_assessed

### D2: domain_accuracy
score: warn
trigger: "secondary misattributions, missing but non-decisive references"

### D3: argumentative_coherence
score: not_assessed

### D4: cross_disciplinary_relevance
score: not_assessed

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

criteria_binding_unavailable

Reviewer identity (Card #3): tropical biogeographer and Holdridge-system specialist familiar with the national life-zone maps of Latin America and how they were made. Calibration status: `NOT_CALIBRATED`.

Summary. The national maps are now treated more fairly: the data periods of the Brazilian and Argentine maps are stated with their sources, the two axes of the Argentine map are given different ages, and the text concludes that disagreement with the present map is mainly method and data. The FAO levels are described correctly in substance. The remaining problems are of precision. The Introduction states that the national maps were drawn from mid-twentieth-century data and remain the reference, which is not true of the two maps used in Q3 and ignores later editions of others. The reading of Harris (1973) is generalised beyond Costa Rica. The policy paragraph invokes official uses of life-zone maps without a single source. None of these changes the main conclusions, so D2 is a warn.

### S1: Data periods taken from the map sources
The ages of the Brazilian (1950 to 1990 stations) and Argentine (isohyets 1921 to 1961, temperature 1986 to 2000) maps are stated with their sources, and the two Argentine axes are treated separately.
**Evidence Anchor**: text: §2.9 "The Argentine map takes precipitation from isohyets of 1921 to 1961 and temperature from a model fitted to 1986 to 2000"

### S2: Critical temperature line used where the national map used it
Classifying the Argentine region and belt with the critical temperature line, as Derguy et al. did, makes the comparison like for like on that axis.
**Evidence Anchor**: text: §2.9 "In Argentina, the region and belt were also classified with the critical temperature line, as in Derguy et al. (2019)."

### S3: The FAO levels are reproduced faithfully
Level II as the 38 hexagons with belts given their latitudinal equivalent, and level I as rows of forest, shrubland and desert classes, match the published scheme.
**Evidence Anchor**: text: §2.9 "level II represents each altitudinal belt by its latitudinal equivalent (the 38 hexagons)"

### W1: The national maps are not all mid-twentieth century
**Problem**: The Introduction says the national maps were drawn from mid-twentieth-century climate data and that most remain the reference. The two maps used in Q3 are from 2019 and 2020, with data to 1990 and 2000. Colombia (Espinal, 1977, IGAC) and Peru (INRENA, 1995) have later editions of their maps [unverified for current official status], and Costa Rica's 1993 map is itself a revision of Tosi (1969).
**Evidence Anchor**: text: §1 "The national maps were drawn from climate data of the mid-twentieth century, and most remain the reference in their countries"
**Why it matters**: Q3 is motivated by the age of the maps; an inaccurate premise about which maps are old weakens the motivation, and Colombian or Peruvian readers will notice.
**Suggestion**: Reword: "Most national maps were drawn from climate data of the mid-twentieth century; the Brazilian and Argentine maps used data to 1990 and 2000." Cite the later editions or state which edition each comparison uses.
**Severity**: Major
**Confidence**: 3 — the map editions are known to me; their current official status in each country is not verified

### W2: Harris (1973) is generalised beyond Costa Rica
**Problem**: Harris (1973) discussed how Tosi drew the Costa Rican map, partly from vegetation. The manuscript states it for "the early maps" in general.
**Evidence Anchor**: text: §3.6 "where stations were scarce, the early maps were drawn partly by tracing vegetation (Harris, 1973)"
**Why it matters**: If maps were drawn from vegetation, a climate-only comparison mixes vegetation and climate; this applies to Costa Rica and plausibly to other Tosi-school maps, but the general claim is unsourced.
**Suggestion**: Restrict to Costa Rica or add sources for the other maps (the explanatory memoirs of the Colombian and Peruvian maps describe their use of vegetation).
**Severity**: Minor
**Confidence**: 4 — the scope of Harris (1973) is the Costa Rican map

### W3: Official uses of life-zone maps are invoked without sources
**Problem**: The policy paragraph lists land classification, ecological zoning and inventory stratification as official uses but cites only IPCC and Audebert et al. Life zones enter land-capability classification in Costa Rica and Peru [unverified: Costa Rican decree 23214-MAG-MIRENEM; Peruvian Reglamento de Clasificación de Tierras por su Capacidad de Uso Mayor].
**Evidence Anchor**: text: §3.7 "For any official use of life-zone or ecological-zone maps, whether land classification, ecological zoning or the stratification of inventory factors"
**Why it matters**: The recommendation to recompute maps on a cycle depends on these uses being real and identified.
**Suggestion**: Cite one or two documented official uses per category, or reduce the list to the inventory use, which is sourced.
**Severity**: Major
**Confidence**: 3 — the uses exist to my knowledge; exact legal references need checking

### W4: Method differences of the Argentine map deserve one sentence
**Problem**: The Argentine map differs in method beyond the frost rule (for example in how biotemperature is capped), so the level of agreement is a method effect. The text names only the critical line.
**Evidence Anchor**: absence: §2.9 and §3.6 — expected a statement of the method differences between the Argentine map and this classification besides the frost rule; checked §2.3, §2.9, §3.2, §3.6 and Table S1 heading
**Why it matters**: The text concludes that disagreement is "mostly method and data"; readers need to know which method differences.
**Suggestion**: List the main method differences (biotemperature rule, frost line value, input data) in Table S1 or Appendix S4.
**Severity**: Minor
**Confidence**: 3 — based on my reading of Derguy et al. (2019)

### W5: Level I "aggregation of their code" needs a citable source
**Problem**: The level I classes are taken from the authors' code rather than the paper; the citation is to the paper only.
**Evidence Anchor**: text: §2.9 "(27 classes; aggregation of their code)"
**Why it matters**: Readers need the exact mapping to reproduce the 9.4%.
**Suggestion**: Cite the code repository with version, and give the hexagon-to-level I table in the SI.
**Severity**: Minor
**Confidence**: 5 — direct reading

~~~yaml suggested-references
- title: "Zonas de vida o formaciones vegetales de Colombia: memoria explicativa sobre el mapa ecológico"
  authors: ["Espinal, L. S."]
  year: "1977"
  doi: null
  arxiv_id: null
- title: "Mapa ecológico del Perú: guía explicativa"
  authors: ["INRENA"]
  year: "1995"
  doi: null
  arxiv_id: null
~~~
