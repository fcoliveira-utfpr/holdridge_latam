# Response to the round-2 review

Decision: major revision (F2), blocks on D1 and D3, both on Q3. Items as in `synthesis.md`.

## Required

**R1 (age versus bias; DA C1).** Accepted and re-analysed (`processamento/v05d_offset_agreement.py`). The 1991-2020 points were classified with uniform temperature offsets of −1.5 to +0.5 °C and compared with each CRU TS window at its mean anomaly over the country's points. The offset curve reproduces the window curves within 0.3 to 1.3 points RMS (max 1.7 Brazil, 2.4 Argentina, 3.9 Colombian thermal class), so the windows carry only their mean temperature and cannot date a map. Brazilian agreement keeps rising to −1.5 °C (zone 90%, thermal 96%), cooler than any window since 1901 (−0.82 °C at most): method, not age. Argentina best at −0.9/−1.1 °C (gain within the bootstrap interval); Colombia best at 0 °C. Rewritten: §2.9 (bias sentence removed, offset design added), §3.6 (retitled "Can the windows date the national maps?"), Abstract, Main conclusions, Conclusion 6, §3.2 cross-reference; dotted offset curves in Figure 9a,b; Appendix S4.

**R2 (IPCC product consistency).** Accepted and re-analysed (`processamento/p05e_ipcc_products.py`). Change 7.1% (TerraClimate), 7.4% (CRU TS), 8.9% (ERA5-Land), 10.5% (GPCC); three products without shared gauges reproduce 41% of the change (2.9% of the area): 77% of the thermal and 31% of the hydric part. Added to §2.9, §3.6, Abstract, Conclusion 6, Figure 9c (diamonds) and Appendix S4. Recommendation now: reclassification on the hydric axis only where products agree.

**R3 (time-series consistency; users).** Accepted. §3.7 now states that a recomputed map enters an inventory as a change of stratification with the whole series recalculated, as IPCC (2019, Vol. 4, Ch. 3, Section 3.3) requires, or flags strata; names users; notes that small countries have no IPCC point estimate but have the life-zone and FAO change per unit in the atlas.

**R4 (country ranking).** Corrected: range 1% (Ecuador) to 10-12% (Bolivia, Venezuela), intervals too wide to rank; robustness by country from R2.

**R5 (inventory consequence).** Partly addressed: §3.7 states that default soil carbon factors and other Tier 1 parameters are keyed to the climate zones, so a zone change alters the factors applied to unchanged land. No numerical factor ratio was added, because the factor tables (Vol. 4, Ch. 2 and 4) were not at hand to quote exactly; to be added when checked.

**R6 (map ages).** Introduction corrected: most maps mid-century, some with later editions (Peru: INRENA, 1995); Brazilian and Argentine data to 1990 and 2000. The Colombian 1977 edition (Espinal) was not added, as it was not found in the bibliographic indexes.

**R7 (official uses).** The unsourced list (land classification, ecological zoning) was removed; §3.7 now addresses inventory stratification only, which is sourced.

## Suggested

S1 Abstract split, all three countries summarised. S2 caption states the estimator of each bar; FAO level I at weighted points not computed (map value kept, labelled). S3 Harris (1973) restricted to Costa Rica. S4 "free of it" replaced (bias enters through PET). S5 Colombia explained by the offset curve (best at 0 °C); station counts not added. S6 general sentence added at the end of §3.6. S7 placeholders: not resolved (author's information). S8 Argentine method differences in Appendix S4 (30 °C rule, frost line recomputed, input data). S9 repository and aggregation rules in §2.9 and Appendix S4. S10 default IPCC map not reproduced, stated in §2.9. S11 "proposed" in Conclusion 6, and §2.9 notes that FAO's current zones are not Holdridge zones.

## DA MAJOR rows

M1 answered by R2/R3; M2 by S1; M3 by R4; M4 by R1 (method now supported by the offset curves rather than residual); M5 by R3.
