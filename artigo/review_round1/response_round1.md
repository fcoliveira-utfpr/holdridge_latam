# Response to reviewers, round 1

Manuscript: *Thermal or hydric? Partitioning the observed change in Holdridge life-zone climates of continental Latin America* (revised version `artigo/manuscript_v2.md`).

Status: **Addressed** (done in text and analysis), **Partly** (done in part; the rest is explained), **Declined** (not done, with reason), **Pending** (agreed; the figure or layer is still being produced). Item numbers follow the decision letter; registry ids in brackets. Numbers come from `reanalysis_numbers.md`.

## Required changes

| # | Request (short) | Status | What changed | Where |
|---|---|---|---|---|
| 1 [R1] | Main conclusion attributes to humidity an excess over early variability that only the thermal part shows | Addressed | Conclusion rewritten around the thermal signal. With CRU TS alone, warmer change 1990→2020 is 5.5% against ≤2.4% for every earlier 30-year pair and 2.0% thermal difference between products. Drier change (5.9%) exceeds the early range (≤3.6%) but is of the order of the humidity difference between products (4.9%), so it is reported as not robust. Drying caused by warming through PET is counted as thermal in the attribution | Abstract; §3.4; §4 items 3-4 |
| 2 [R8] | Class change written as ecological displacement | Addressed | "Life-zone climate" and "class" used throughout; title changed; explicit statement that vegetation may lag or not follow | Title; Abstract; §1 para 2; §3.1; §3.6 |
| 3 [R12] | Reframe aim around general questions | Addressed | Hypotheses H1-H5 with regional thresholds removed; two general questions (Q1 thermal vs hydric; Q2 robustness to products and early variability), Latin America as test case | Abstract (Aim); §1 para 4 |
| 4 [R11] | Quantitative comparison with Elsen et al. (2022), positioning among class-shift studies | Partly | Positioned against Köppen-Geiger shift studies (Romero & Martin, 2026; Beck et al., 2023) and Elsen et al. (2022), with differences in interval and class definition. The Latin American subset of Elsen et al. is not yet computed | §1 para 1, 3; §3.3 last para [PENDENTE] |
| 5 [R2] | Moving normals splice CRU TS and TerraClimate | Addressed | Series rerun with each product alone (p09g). The splice inflated the early change from 8.1% to 12.4%. Noise floor between products 6.5% (1987-1990 windows). Early variability as the spread of 30-year differences (6.4-8.7%). Figure 6 redrawn with the single-product series, the difference between products and the 30-year spread | §2.4; §3.4; Fig. 6 |
| 6 [R3] | Point shares reported as area | Addressed | Design weights (ratio estimator within strata), bootstrap intervals. Weighted point change 10.9% against 11.8% on the map; the residual is explained by the anomaly resolution. 2020 window of TerraClimate 10.8% (was ~17-18% unweighted) | §2.5 para 2; §3.3-3.4 |
| 7 [R4] | TerraClimate depends on CRU TS | Addressed | Dependence stated; GPCC added as an independent gauge analysis; pairwise consistency reported. Three products without shared gauges reproduce 51% of the change (≈6.0% of the area) | §2.2; §2.5; §3.4 para 1 |
| 8 [R5] | Belt ascent nearly circular | Addressed | Presented as a check of the method over real relief, not detection. Limits estimated directly per 0.5° block; blocks per band reported (Andes 175-408 blocks per limit, median 3-10 per band); expected rise carries the spread between products; Mexico's larger rise explained by its larger anomaly (0.69 against 0.33 °C). Figure 8 redrawn with every block, the medians and the expected rise per product | §2.5 para 5; §3.5; Fig. 8 |
| 9 [R10] | Monte Carlo lnP perturbation not mean-preserving | Addressed | Perturbation exp(ε − σ²/2). Area bias persists and is reported apart, as dispersion to neighbouring classes. ln P structure justified (range 19 km, below station spacing) | §2.6 V4; §3.2 |
| 10 [R7] | National-map agreement is quantity only, no baseline, no Andes | Partly | Three null maps added; the map exceeds all except Colombia humidity (continental) and Argentina region (uniform). The title no longer claims validation; "quantity agreement" is used in the abstract and conclusions. Legend crosswalk as Table S1. **Declined:** spatial agreement with a digital national map, because no digital national map is available to the authors; stated as a limitation, together with the absence of Andean countries | Title; §2.6 V2; §3.2; §3.6 |
| 11 [R13] | Frost rule (0.5 d) not justified | Addressed | Declared as an operational choice (Lugo et al. give no threshold). Both rules compared with all national maps: the critical line changes only Argentina (region 60→74%, belt 79→91%); the other four maps are identical within one point. Critical-line map published | §2.3; §3.1; §3.2; Data availability |
| 12 [R16] | ε² does not show added information | Addressed | Benchmark by cross-validated R² with spatial folds against Köppen-Geiger (same normals), quantile classes of BT and P, hexagon, ecoregions and biomes. Zones best for tree cover, height and NPP; ecoregions for biomass; Köppen-Geiger weakest; quantile classes within 0.01-0.04 | §2.6 V3; §3.2 |
| 13 [R6] | No comparison with observed upslope shifts | Addressed | Compared with Andean tree migration, thermophilization, timberline and global elevational shifts; vegetation lag discussed | §3.5 para 2 |
| 14 [R9] | Fig. 5 caption does not match content | Addressed | New Figure 5: attribution by country (design-weighted, n shown, countries below 100 points hatched), pairwise consistency and change per product. The direction rose and time to the next limit left the main text | Fig. 5 |
| 15 [R14] | Uncertainty layers and intended use | Addressed | Intended-use and limits paragraph. Monte Carlo probability released as a raster (~4 km). Consistency and interannual stability need the class rebuilt per product or per year, so they are released at the 10,000 design-weighted points (`uncertainty_points_latam.csv`), not as wall-to-wall rasters. Points of consistent change marked on Fig. 4a and consistent share per country on Fig. 4b | §1; §3.6; Data availability; Fig. 4 |
| 16 [R15] | Savannas named as forests | Addressed | Share of map (33.3%), of forest-named zones in savanna biomes (27.0%), of change (31.5%) and of the dry→moist transition (32%, 79,000 km²), with WorldCover land cover; caveat with savanna literature (Parr et al., 2014; Veldman et al., 2015). Savanna biomes hatched on Fig. 1 | §2.5; §3.1 para 2; §3.3 para 3; Fig. 1 |

## Suggested changes

| # | Request (short) | Status | What changed | Where |
|---|---|---|---|---|
| 17 [S1] | Exchange category undefined | Addressed | Defined; 1.06% of the area (216,000 km²), 85% within 0.5 °C of the crossed region limit | §2.5 para 1; §3.3 para 1 |
| 18 [S2] | Fig. 3 three loose files; variant matrix mixes sensitivity and validation | Addressed | Single validation figure (national maps with null references, vegetation benchmark, Monte Carlo map); variant matrix moved to Table S2 | Fig. 3; §2.7 |
| 19 [S3] | Mean probability 0.64 written as stability in 64% of the area | Addressed | Reported as mean probability, with the area below 0.5 (19.7%) | §3.2; §4 item 2 |
| 20 [S4] | Belt fractions do not add up | Addressed | Recomputed from the composition table: basal 78.8%, premontane 9.9%, lower montane to nival 11.3%; regions also corrected | §3.1 para 1 |
| 21 [S5] | Change categories exclusive in methods, overlapping in results | Addressed | Exclusive categories in both (warmer 4.6, colder 0.1, drier 3.4, wetter 2.7, exchange 1.1; sum 11.8%) | §2.5; §3.3 |
| 22 [S6] | Diagonal stripes in Monte Carlo maps | Disagree (with evidence) | The lines are not an artefact of the generator. They coincide with humidity limits that cross the smooth, SW-NE precipitation gradient of the Chaco, and with the region limit near 17-22° S; a pixel near any limit has a low probability of keeping its zone. The temperature field (range 129 km) is drawn on a 0.25° grid, much smoother than the lines, and the ln P field has no spatial structure. Shown in new Figure S1 (probability, proximity of log₂ R to a limit, zones) and stated in §3.2 | §3.2; Fig. S1 |
| 23 [S7] | Too many analyses; V numbering | Addressed | Validation renumbered V1-V4; Earth Engine parity and product reclassification moved to Supporting Information; sensitivity as §2.7 with Table S2 | §2.6; §2.7 |
| 24 [S8] | Loarie comparison mixes projected and observed | Addressed | Magnitude comparison removed; resolution and period dependence stated (Loarie et al., 2009; Burrows et al., 2011) | §3.5 para 3 |
| 25 [S9] | Frost threshold attributed to Lugo et al. without page | Addressed | Declared as an operational choice | §2.3 |
| 26 [S10] | Brazilian national map not cited | Addressed | Tres et al. (2020) cited, with its climate source (Alvares et al., 2013) | §1; §2.6 V2 |
| 27 [S11] | Missing literature: climate-class change, time of emergence, velocities | Addressed | Romero & Martin (2026), Beck et al. (2023), Hawkins & Sutton (2012), Hawkins et al. (2020); observed velocities (Burrows et al., 2011) discussed with the velocity results | §1; §2.4; §3.5; Appendix S4 |
| 28 [S12] | P floor and clip untested; source of Tmin 1961-90 | Addressed | Floors 1/10/30 mm: 11.8/10.9/9.8%; no clip identical. Tmin from the TerraClimate anomaly | §2.4; §3.6; Appendix S1 |
| 29 [S13] | Frost CV accuracy without baseline | Addressed | Prevalence, majority baseline, balanced accuracy and κ, overall and for Brazil | §2.3 (summary); Appendix S1 (full) |
| 30 [S14] | Trends from TerraClimate only; Pettitt on trended series | Addressed | ERA5-Land trends added (Fig. 7 shows both products); Pettitt after removal of the Sen trend gives no change point (p ≥ 0.31) in either product | §2.4; §3.4 para 4; Fig. 7 |
| 31 [S15] | Users and purpose not stated | Addressed | Intended use and least-validated regions | §1 last para; §3.6 para 2 |
| 32 [S16] | Functional medians from few sites | Addressed | The panel of medians by province was replaced by the cross-validated benchmark of partitions (Fig. 3b), in which every class mean is estimated out of fold; n per variable is 5,504 to 14,731 points | Fig. 3b |
| 33 [S17] | Article type undefined; bracketed placeholders | Partly | Article type set to Research Article. Remaining placeholders listed below | Header |

## Questions to the authors

- *General question for readers outside Latin America:* which part of observed bioclimatic-class change is thermal, and how much survives data uncertainty (§1, Q1-Q2).
- *Comparison with Elsen et al. (2022):* positioned qualitatively; Latin American subset pending (item 4).
- *Are attribution and consistency area-weighted?* Yes, with design weights (§2.5).
- *Tmin 1961-1990 from TerraClimate?* Yes (§2.4).
- *Blocks per band in the Andes:* median 10 per 1° band, minimum 1 (§3.5).
- *Savanna and cropland in the dry→moist transition:* 32% in savanna biomes; 10% cropland overall, 20% inside savanna biomes (§3.3).
- *Uncertainty layers:* Monte Carlo probability as a raster at about 4 km; consistency and interannual stability at the 10,000 design-weighted points (Data availability).
- *Harmonization of national legends:* first zone of transitional units; crosswalk in Table S1 (§2.6).
- *Source and period of the Brazilian reference:* Tres et al. (2020), climate of Alvares et al. (2013), stations mostly 1950-1990 (§2.6).
- *Warm bias above 24 °C in the equatorial lowlands:* not quantified separately in this round [PENDENTE].
- *Devil's advocate:* (i) H1 removed; the consistent change (≈6%) is reported alongside the raw change. (ii) The 1961-1990 gain matches the T −0.5 °C gain, so it is now stated that it cannot separate old data from warm bias (§3.2). (iii) Country shares are given only for countries with at least 100 points; Guatemala, Costa Rica and Paraguay were removed from the point-based statements.

## Open items before re-review

1. Latin American subset of Elsen et al. (2022) (item 4): the Dryad files (doi:10.5061/dryad.41ns1rnff) refuse automated download; they must be downloaded in a browser, then the subset is computed with the study mask and written into §3.3 [PENDENTE].
2. Warm bias above 24 °C in the equatorial lowlands (question to the authors).

## Closed after the first revision pass (12/12/2026)

- References: all [CONFIRMAR] placeholders resolved against Crossref, DOI handles and the source documents: Romero & Martin (2026, *Climatic Change* 179:206), Tres et al. (2020, *Floresta* 50(3)), Farfán-Ríos et al. (2025, *PNAS* 122(34)), Schneider et al. (2022, GPCC DOI 10.5676/DWD_GPCC/FD_M_V2022_050), coauthors of Beck et al. (2023), Elsen et al. (2022), de Lima et al. (2022) and Birkel et al. (2022). González M. (1965), Alpízar Vaglio (2014) and Melgar (2003) were added. Corrected: the title of Khatun et al. (2013), the volume of de Lima et al. (2022: 149, not 150), and the years of Birkel et al. and Derguy et al. (2022, journal issue year). The Feeley et al. (2011) rate of 2.5-3.5 m per year was confirmed.
- Citation check: every in-text citation is in the reference list and every entry is cited (56 entries in the main text, 19 in the Supporting Information); all DOIs resolve.
- Length: GEB Research Articles are about 5,000 words in the main body, 50 references and 6-8 display items. The body (Introduction to Conclusions, including headings and equations) went from 6,517 to 5,341 words, and the abstract from 315 to 288 words. Frost calibration, the uncertainty model, design weights, trends and change points, Monte Carlo area shifts, interannual stability details, belt-limit sample sizes, intensity analysis and climate velocity moved to Appendices S1 and S4. There are 8 figures and 56 references, at the upper end of the guideline.
- Supporting Information written (`artigo/supporting_information.md`): Appendices S1 (methods details), S2 (Earth Engine parity), S3 (reclassification with other products), S4 (additional results), Table S1 (legend crosswalk, 120 published units), Table S2 (12 sensitivity variants), Figure S1.
