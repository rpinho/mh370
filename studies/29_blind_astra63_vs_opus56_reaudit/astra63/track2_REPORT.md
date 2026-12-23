# MH370 blind track 2 | Sonar gaps, terrain and search probability

23 December 2026 · Retrospective analysis of the supplied archive · WGS84 · Unsuitable for navigation

**First records request — Fugro Equator coverage at the southwest end of L1, followed by the strip immediately southeast of H04.** The two largest patches that survive wider map and vessel exclusions in this window cover **61.17 and 76.60 km²**. Across both, the archived 5 m AUV counts contain zero visible pixels out of 5,428,992. Both patches also fall under Equator markings on ATSB Figure 65. A documented contact elsewhere in blank imagery shows why that contradiction matters. **Accepted coverage is unknown.** There is no aircraft identification or verified never-searched box here.

**Most consequential arithmetic correction — Lead 50.** Combining disjoint campaign footprints correctly reduces its probability of three empty searches from **14.005% to 12.748%**. The posterior changes by **8.27% in total variation**. The explanations retain their order. The empty searches still cannot distinguish a glide from an overly optimistic detection model reliably.

**Largest change in how to read a terrain target — repeat coverage.** In the 32–39°S scan, 41.85% of steep ground with a Deep Tow or SAS image also has AUV imagery, versus 13.50% on gentler ground. The historical model merges these layers and applies a single tow response. Treating the AUV as a separate look moves the leading delayed-turn square about 68 km. There is no measured basis for assigning full independent credit.

[Machine summary](track2.json) · [Patch polygons](results/pockets.geojson) · [Selected 5 km squares](results/boxes.geojson) · [All model runs](results/models.csv) · [Reproduction](#reproduction-and-evidence)

## 1. Which blanks deserve a records check?

![Comparison of the historical display masks with stress-tested blanks and Equator chart markings](results/coverage.png)

I used the four Geoscience Australia (GA) Phase 2 overview masks, the **covered** polygons from Lilani's trace of Malaysia's 2018 progress maps, and a separate later surface-ship proxy. A historical blank has neither positive GA imagery nor 2018 shading. My wider exclusion expands the trace by 3 km and excludes an 8 km buffer around selected later ship positions and short joins, plus the archived December ship footprint. These are stress distances with no confidence level. A ship can deploy vehicles farther away, cross a site without imaging it, or be absent from the record.

Across 32–39°S inside ±20 NM, the 200 m scan finds **641.64 km²** of historical blanks, with **145.20 km²** remaining under the wider exclusion. Within the illustrated 61 × 50 km window, a separate 40 m scan gives 348.02 and **138.12 km²** respectively. The latter becomes 137.93 km² at 100 m and 138.09 km² at 50 m. The calculations use point samples and estimated edges. Small differences between grids are expected.

| Local component, in records priority order | Interior reference, °S °E | Area at 3 km trace expansion | Still present at 5 km | Median slope | R2 share through 2018 |
|---|---|---:|---:|---:|---:|
| Southwestern L1, near A and 12062 | 34.79535, 92.71748 | 61.17 km² | 61.17 km² | 4.48° | 0.556% |
| Western strip beside H04 | 34.93841, 92.43062 | 76.60 km² | 4.26 km² | 4.10° | 0.337% |

The coordinates maximize distance to a sampled patch boundary, about 2.31 and 1.58 km respectively. Shapes are irregular. Component shares approximate prior mass inside each patch divided by the R2 base miss probability, as the assumed historical POD there is zero. They are conditional on the scan domain and the assumed absence of detection. They would fall if usable coverage were confirmed. Do not add patch and square shares.

- **Why the western strip was easy to overlook.** Study 11 admits blank candidates only inside the indicative OI boxes. Of this 76.60 km², **76.44 km² lies outside** those boxes. It falls inside the much broader Study 28 Equator bounding rectangle, but 76.42 km² is outside the other 44 supplied geometries. This refines an existing records discrepancy. The strip runs beside the older H04 polygon, of which only 0.21% survives the wider exclusions. The western result is particularly sensitive to where the 2018 boundary is drawn.
- **Finer checks.** Blocks with centres inside the two components contain 2,409,744 and 3,019,248 native AUV pixels respectively, all zero. The crop passes positive FE0196 and negative Site A checks. At zoom 12 the cached merged tiles show 8 of 38,233 and 0 of 47,874 sample locations visible. Zoom 13 shows zero at all available samples, with 7,155 western samples outside that cache. A 200 m setback from GA imagery retains 123.72 km² across the local residual. These are correlated views of the same releases. Zero means blank in the display convention.
- **Contrary evidence.** Using the hub's registered Figure 65 colors and one-pixel south shift, all 138.12 km² are under Equator markings. Even the least overlap in a further 3 × 3 shift test is 99.63%. The diagram is coarse, about 1.5 km per pixel. FE0194 has a reported return despite a blank 500 m disk. FE0196 is 134 m outside L1. Neither establishes coverage of A or 12062. The nearest of 248 summarized 2018 ship events is 6.97 km from the L1 component and 3.81 km from the western one. These are event distances, not vehicle ranges.
- **What would resolve it.** Intersect the supplied patch polygons with dated Equator navigation, line and ping times, port/starboard valid range, altitude, image quality, original holidays and low-confidence polygons, then final acceptance and subsequent infill. Include M167 and neighbouring missions. Check 2018 Site 1 and later OI vehicle logs separately. A single contact or a planned survey boundary cannot close a polygon.

[Components](results/components.csv) · [Finer checks](results/validate.csv) · [Boundary sweep](results/edge_test.csv) · [All 45 Study 28 features](results/catalog.csv) · [Hub evidence and controls](../../corpus_mh370_hub/docs/sonar-coverage/README.md)

### Cross-check of all 40 Lilani gaps

The 40 polygons total 822.30 km² by 40 m sampling. Only the L1 polygon retains area inside ±20 NM after the wider exclusions, **60.12 km²**. Its outline differs slightly from the Study 28 lane and the connected component above. The 38.44°S, 86.44°E gap (G2) retains **160.55 km²** at 25.86–28.65 NM inside the arc. The four G3 polygons at 36.22–36.50°S total 113.92 km², of which 96.97 km² is shaded in 2018. Only **0.35 km²** survives the wider exclusions. G2 is distinct from the old 691 km² outline hole around 38.66°S, 87.17°E, already withdrawn after the mosaic check. The latter should stay off the blank list. [All intersections](results/holidays.csv)

## 2. Equal-area boxes and sensitivity to the location prior

I screened 6,548 complete 5 × 5 km squares with over 90% usable terrain samples, then rechecked selected squares at 40 m. Entries below lead their stated screens. They do not form a single combined ranking. A blank candidate must have at least 95% of samples blank after the 5.5 km ship proxy. The stricter screen requires 95% under the wider exclusions. The last column uses the whole square's historical residual share under the named prior. A positive offset points southeast, away from the satellite.

| ID and selection | Centre, °S °E | Mean NM | Blank after 5.5 km proxy | Wider test | Base share |
|---|---|---:|---:|---:|---:|
| 31512 · R2 | 34.9360, 92.4105 | −17.44 | 97.52% | 42.39% | 0.1062% |
| 35135 · R2 stricter | 33.8920, 93.3783 | −29.93 | 100% | 99.35% | 0.0065% |
| 33728 · R3 | 34.2113, 93.0037 | −29.13 | 100% | 75.36% | 0.1189% |
| 32123 · R3 stricter | 34.4395, 92.5712 | −33.91 | 100% | 100% | 0.1122% |
| 39120 · R3 stricter, SE only | 34.5506, 94.4790 | +36.64 | 100% | 100% | 0.0994% |
| 16858 · R1 tie | 37.3144, 88.3047 | −32.72 | 100% | 100% | 0.0091% |
| 8625 · flat15 stricter | 38.7056, 85.8749 | −27.49 | 97.60% | 97.60% | 0.0237% |

Study 14 R1 assumes an immediate turn, R2 allows delay, and both use 10 NM cross-arc dispersion. R3 uses the R2 latitude prior with 45 NM dispersion truncated to ±40 NM. Its wide flanks are a sensitivity case. Flat15 uses equal prior density per unit area along the corridor times a 15 NM Gaussian. Two further controls use 10 NM with flat density or a Gaussian centred at 35°S with 1° dispersion. Blank box selection uses the 200 m grid. The displayed mask percentages use the finer 40 m recheck. No weights were fitted to blend these priors. The revised Scout v1.1.0 reachable-start result and the hub's fuel and speed audits give little reason to assume a single narrow latitude model is definitive.

**Prior choice dominates.** The historical blank fraction of the posterior is 0.78% under R1, 4.33% under R2, 53.14% under R3 and 15.44% under flat15. Moving the grid origin 2.4 km north changes the leading R2 blank from 31512 to a square at 34.1436°S, 93.1113°E. Polygon-level checks carry more weight here. R1 square 16055 (37.4424°S, 88.0723°E) ties 16858 exactly because both inherit a uniform density from the same prior bin. The shortlist uses 30 km separation between successive entries within each screen. The SE example is a separate directional comparison.

[Square bounds and layer fractions](results/refined.csv) · [All boxes](results/boxes.csv) · [Separated candidates](results/shortlist.csv) · [Grid shifts](results/stability.csv)

## 3. Detection probability and repeat looks

For each prior I use `P(empty) = Σ prior × miss` and `posterior = prior × miss / P(empty)`. A cell's share of the residual, its miss probability, and the chance of detection on a new pass are different quantities. A future pass would need its own conditional POD given the earlier misses.

I reproduced the archived 960-cell Study 14 and 17 updates for all three regimes and five coverage cases, using the saved inputs. The full 25–40°S, ±40 NM miss probabilities through 2018 are 22.73%, 23.43% and 36.15%. The Study 17 all-phase 5.5 km case gives 22.73%, 22.47% and 32.12%. These arithmetic checks leave the masks and underlying priors fixed. The following scan instead uses **32–39°S and ±40 NM**, retaining 98.36%, 99.90% and 99.90% of the respective truncated priors. Each archived bin's probability is spread uniformly over its sampled area and normalized in that domain.

At each point, the Study 04 response is `p₀ exp[−(slope / θ)² − (relief SD / h)²]`. Tow parameters are (0.90, 15°, 150 m) and AUV parameters (0.92, 25°, 220 m). Slope uses centred differences and relief uses 5 × 5 depths. These correlated inputs can penalize one steep planar slope twice. The exponential and both scales are assumptions. Terrain interpolation, acoustic occlusion and analyst recognition are separate uncertainties.

| Historical assumptions unless noted | R2 P(empty) | R2 share at 34–36°S | Leading square |
|---|---:|---:|---:|
| GA union as one tow look, independent OI trace | 22.56% | 59.48% | 35718 |
| Both terrain scales ×0.65 | 31.90% | 59.51% | 35718 |
| Both terrain scales ×1.5 | 16.86% | 58.99% | 32916 |
| Remove terrain penalties | 10.30% | 56.83% | 32916 |
| Independent GA AUV, other GA and OI | 19.36% | 56.90% | 37329 |
| Fully nested detections across these looks | 21.04% | 58.30% | 37329 |
| Half detection credit on 2018 trace | 29.47% | 59.47% | 36731 |
| Extra 120/1,400 nadir loss on non-AUV-only GA | 26.98% | 57.62% | 35718 |
| Base plus later 5.5 km ship proxy | 21.60% | 57.70% | 35718 |

Independence multiplies pointwise misses. Nesting gives `1 − max(POD)` for the available looks. Both preserve the marginal POD assumptions. The nadir row is a pessimistic diagnostic and could double-count losses already included in the response. Assigning zero detection wherever terrain is missing gives 22.91% versus the base 22.56%.

**Repeated imagery is concentrated on hard terrain.** Of 15,143 km² with AUV overview imagery, 14,381 km² also has another GA layer. The hub's sampled native tables independently give 13,921 of 14,728 km² on slightly different support. Within non-AUV imagery, the AUV overlap rate is 3.10 times higher at slopes ≥15° than below. This is consistent with targeted infill. Another layer may supply the first usable look, a repeat look, or even a related display. The 2018 trace adds a separate unverified assumption.

- R2 square **35718** at 34.6562°S, 93.5546°E has 41.22% AUV and 99.00% Go Phoenix overview imagery. Its base share is 0.269%. Interpolating the unnormalized likelihoods from base to separate independent GA AUV credit changes the leader at **49.15%** of that adjustment. This is a model weight, with no interpretation as a fitted correlation.
- The challenger **37329** at 34.1541°S, 93.9791°E lies outside all 45 Study 28 features, with 99.80% Go Phoenix imagery and no AUV in this mask. Its split-model share is 0.277%. Giving SAS the AUV response moves the leader again, to 34.5242°S, 93.2798°E. The priority at 37329 is to inspect range and accepted quality. The smaller B438/B439 disks to the west retain native blank evidence, but surface proximity leaves 2018 open.
- R1 favours **19858** at 37.3370°S, 89.1505°E, with 0.709% of base residual mass and complete Deep Tow overview coverage. H05 as a whole carries 2.06% under R1 but 0.102% under R2. The H05 area is four times the square's area.

**Study 11 provenance needs repair.** Its code labels Armada overlaps below 5% as absent and uses a 15% threshold for mixed historical provenance. H01 and H06 have 12.4% and 14.6% traced 2018 coverage in its own export. H01 and H08 have 1.2% and 3.2% later overlap there. Study 17 already revises the untouched count to six. The four overviews show AUV imagery over 100% of sampled H02, 89.0% of H05 and 99.3% of H07. H02's modeled R2 effective POD rises from 0.121 to 0.377 under nesting or 0.436 under independence. These are conditional changes, not achieved detection rates. Overviews smear small gaps. H01 has 87.7% Go Phoenix here versus 81.17% in the native hub count. Use the finer evidence for small disks.

**Study 17 timing matters.** Its 7,414 km² comparison uses the phase 2 subset starting 25 March plus phase 3. Its `official_23` posterior uses the full two phase files, about 11,948 km² before the corridor cut. In the new scan, R3 detection gain changes from 2.30 to 2.83 percentage points between those two windows. Neither reproduces exact contract dates. The 76.91% historical time fraction inside shading is not an acceptance probability. [Archived replay](results/replay.csv) · [Target updates](results/target_models.csv) · [Model checks](results/checks.json)

## 4. Bathymetry, line spacing and nadir

The complete local ATSB operational report, printed pp. 86–90 and 95–97, describes an example with 1,700 m spacing and 1,000 m nominal range. It distinguishes zero-confidence holidays from valid lower-confidence data. Figure 73 gives 97.4% high confidence, 2.1% lower confidence and 0.5% gaps at the 100 × 100 m metric. Using 0.95, 0.70 and zero yields an illustrative 94.0% area average. Applying the tow curve to GA imagery in this scan yields 77.8%, with 8.71% below 0.5. These populations, targets and confidence definitions differ. The steep-slope curve may already be pessimistic overall even where it overlooks directional failures.

I traced straight rays outward from target points on the available depth grids. A fish at horizontal distance R clears every intervening obstruction when its elevation angle from the target exceeds the maximum intervening angle. I smoothed the line elevation along track with a 400 m Gaussian full width at half maximum, applied a 25 m clearance floor, and integrated over unknown line phase at 10 m intervals. The 40° heading, 100 m altitude, ±1 km range and ±60 m nadir below are hypotheses. Both pitches pass flat-bed controls. Values are percentages of valid target points averaged over phases.

| Target | Terrain only, 1,400 m | Terrain only, 1,700 m | 1,700 m with nadir | Random second phase | Half-spacing shift | Shift with downward beam limit |
|---|---:|---:|---:|---:|---:|---:|
| H01 | 3.27 | 8.64 | 15.70 | 4.27 | 1.46 | 13.93 |
| H02 | 0.81 | 4.72 | 11.78 | 2.03 | 0.77 | 6.68 |
| H05 | 6.04 | 14.09 | 21.15 | 6.89 | 2.92 | 22.28 |
| H07 | 4.03 | 13.08 | 20.13 | 5.77 | 1.35 | 16.81 |
| 43964 · Broken Ridge, ~104 m grid | 2.61 | 8.73 | 15.78 | 3.92 | 1.57 | 9.11 |

**H05 is the strongest geometric warning in this test.** At 1,700 m spacing its shifted blind share varies from 6.98% at 60 m altitude to 0.88% at 165 m. Exact reverse travel on identical lines with symmetric beams retains the original blind area. A half-spacing shift adds new geometry. A random second phase uses the mean of squared per-point blind fractions. The last column imposes an upper beam edge at horizontal. It is a separate stress model. The area changes do not directly predict a whole debris field's visibility.

**Broken Ridge warrants checks outside the old top ten.** Boxes 43964 (32.5349°S, 95.6994°E) and 44764 (32.5281°S, 95.9121°E) are entirely within the 2018 trace. Slopes ≥15° cover 60.5% and 68.0% on the broad grid. With 1,700 m spacing the finer grid increases single-pass terrain occlusion from 6.49% to 8.73% and 3.82% to 5.97%. These are hypothetical tow geometries applied for comparison. OI AUV performance requires actual altitude, heading and beam limits. No independent survey is implied by two GMRT scales.

**Study 20's fixed pockets are less stable than the averages suggest.** The archived 50 m H01 result averages 1.163 km² after shifted parallel looks, but only 0.260 km² is common to both tested phase pairs. H02 retains 0.020 of 0.385 km². Its pocket list uses the first pair. The orthogonal comparison divides a fixed-phase result by a phase mean. Neither persists by construction across unknown tracks. Missing DEM comparisons can pass as clear in the original code. I exclude invalid profiles, retaining 98.07% at H05. The 50 m raw DEM is unavailable here. Grid refinement can expose new obstructions or remove interpolated ones, so the earlier estimates do not establish a strict lower bound.

A 120 m nadir stripe alone takes 8.57% at 1,400 m and 7.06% at 1,700 m. A 200 m square cannot fit inside it. ATSB describes tests on relatively benign terrain, deep-tow multibeam support and subsequent checks of complex areas. A comparable low-lying field could be detected near nadir under those test conditions. Fragmentation, blank adjacent returns and correlated shadows remain open. Point occlusion, field detectability and official holiday polygons should stay separate. [Ray runs](results/rays.csv) · [Study 20 comparisons](results/study20.csv) · [Target layers](results/targets.csv)

## 5. Four search-theory leads

### Lead 50 — disjoint masks lost in aggregation

In `lead50_bayes_factors/src/grid_mh370.py`, C2 excludes C1 and C3 is a strip outside C2 excluding C1. In `model.py`, the miss function multiplies cell averages. If fractions `fᵢ` are disjoint, the correct cell miss is **1 − Σ fᵢ pᵢ**. Multiplication gives **Π(1 − fᵢ pᵢ)**. Two equal halves at POD 0.9 leave 0.10, while multiplication leaves 0.3025. The model creates both implied repeat coverage and an implied unsearched remainder. The synthetic worlds use binary masks, so their recovery control cannot detect the bug.

I retained the exact grid, selection, priors and parameter quadratures and replaced only this likelihood. **522 mixed cells hold 9.946% of the prior.** The corrected baseline moves 8.269% of normalized mass in total variation. The ceiling on any Bayes factor rises from 7.14 to 7.84. The rough-terrain variant retains the prior study's assumption of a common within-cell rough fraction. This calculation does not transplant disjointness into the observed overlapping masks.

| Relaxation | Archived BF | Corrected BF |
|---|---:|---:|
| a · arc position | 1.204 | 1.217 |
| b · glide width | 4.187 | 4.540 |
| c · remove drift weight | 1.080 | 1.160 |
| d · endurance shift | 1.929 | 2.032 |
| e · lower all PODs | 3.030 | 3.281 |
| f · rough terrain | 1.760 | 1.851 |
| g · generic broadening | 1.787 | 1.875 |

The original synthetic recovery was 20.9% against a 28.6% threshold. No new significance claim follows. The original null percentile applies to its original statistic. The corrected ranking remains sensitive to how much prior each relaxation places outside the proxies.

### Leads 46–48 — calibration and dependence

- **46, wreck counts.** Integrating the Poisson likelihood analytically over a uniform POD for each of 200,000 archived rate draws reproduces the two-wreck median 0.759 and 90% interval 0.324–0.979. The complete operational report p. 90 records **four** wrecks, already corrected in the hub README and later repo 35. The two museum examples alone cannot establish the campaign total. With all four treated as exchangeable under the *same* denominator, the median rises to 0.848. Yet even at perfect detection the probability of at least four is **0.605%**. This is a strong warning about the denominator or reference population. Multiplying the rates by ten moves the four-count median to 0.657. Neither model calibrates aircraft POD.
- **47, repeat misses.** For two 95% looks, Gaussian latent correlation 0.5 gives joint miss 0.01219 and binary miss correlation **0.204**. Binary correlation 0.5 would give 0.02625. The model defines latent correlation correctly. Summary language risks conflating them. The frozen rule also discards singly covered portions when both masks pass 50%, and uses a different OI fill than the subpoint sensitivity. Under PA and independence, the frozen majority-multiple share is 12.08%, versus 4.56% using the subpoint likelihood but retaining majority labels, and **3.57%** allocating miss mass to actual overlapping subpoints. At latent 0.5 the three are 15.77%, 9.07% and 8.45%. These are properties of the old outlines. Its AF447 control failed. The model's exclusion of OI from previously covered subpoints prevents it from measuring cross-campaign dependence.
- **48, reference class.** The frozen prolonged cases reproduce 3/14 strict and 7/14 lenient, with Beta(1,1) posterior means 0.25 and 0.50. For the strict definition the 90% interval is 0.097–0.440. These are fractions among eventually found wrecks conditional on earlier failure. Converting them to in-swath detection requires an independent prior mass in prior coverage and a selection model for unrecovered cases. Applying the conditional fraction as a fresh prior and updating again for the same failure risks double counting.

[Calculations and quadrature outputs](results/statistics.json) · [Code](scripts/statistics_audit.py)

## Reproduction and evidence

From the track directory run `sh scripts/run.sh`. It uses the supplied Lead 50 Python and Scout Python environments, reads only the five named research roots and local work products, and writes here. No live downloads or operator contacts. For other installations set `PYTHON` and `PDF_PYTHON` to interpreters with NumPy, SciPy, Shapely, pyproj, rasterio, Matplotlib and Pillow for the former, and NumPy, Pillow and pypdf for the latter. Tested with NumPy 2.5.5, SciPy 1.18.1, Shapely 2.2.0, pyproj 3.8.0, rasterio 1.5.2 and pypdf 7.3.1. The runner regenerates the tables, figures, geometries and JSON. The report is written separately.

**Scope.** [Inventory](results/inventory.csv) covers 16,766 regular files excluding repository internals, environments, bytecode caches and symlinks. [Text screening](results/scope.json) covers 10,134 files. I followed the relevant reports, source code, audit ledgers, masks and numerical data. This is a targeted re-audit within a repository-wide inventory. It does not claim individual inspection of every binary, a fresh flight reconstruction, or re-execution of unrelated studies. Some standalone work exists only as summaries or links in this corpus.

| Root in inventory | Principal evidence used |
|---|---|
| H · corpus_mh370_hub | Studies 04, 11, 14, 17, 20 and 28. Codex audit14pixels, audit14mass, audit14arc, audit14fuel, audit14speed, auditterrain, audit02steps, markgrid, markstriptest, markalltiles, surveyinfill, north, ink_area, records, mark18ind, markrepeat and docs/sonar-coverage |
| T · mh370_search_theory_1213 | Leads 46, 47, 48 and 50, gapcheck, S34–35 cached PNGs, CAPTION phase files, Lilani polygons, native 4 × 4 counts, and the complete [ATSB report](../../../mh370_search_theory_1213/s34_35_coverage/sources/atsb_ga/operational-search-for-mh370_final_3oct2017.pdf) in s34_35_coverage/sources/atsb_ga |
| S · mh370_s34_35_release | Stage 1 masks and the four packed 40 m overviews in s34_35_coverage/auv_widen/results/auv_cog. The later release supersedes earlier uncertainty about whether the public AUV layer was checked |
| R · mh370_rereview_1214 | MASTER and review ledgers for previous mask, calibration and flight-model failures |
| C · mh370_scout_1213 | Scout synthesis and corrected release_angle1 v1.1.0. The old unconstrained southern tail is excluded from interpretation |

The continuous scan uses 4,409,119 centres on a 200 m Lambert azimuthal equal-area grid centred at 35.5°S, 92°E. Cross-track distance to the projected 20,000 ft arc in H/codex/markgrid/raw/doc.kml differs from the hub spherical evaluator by at most 0.070 NM on 2,205 checks. Missing terrain (0.916%) uses 5° and 30 m only for the baseline response. The broad TIFFs are GMRT grids at about 191–207 m native pitch, as established in auditterrain. Ray marching at 10 m interpolates them. It creates no new relief information. The finer check uses audit02steps' 31.4–32.6°S grid. I used 150 m target samples on historical polygons and 100 m samples on selected squares, excluding profiles missing any required elevations in either direction. [Domain checks](results/domain.json)

The later proxy reuses H/codex/audit14pixels/footprint.py. It takes slow fixes ≤4 kt with at least three nearby fixes including self within 15 km and buffers short joins ≤20 km and ≤4 h. The clustering rule does not require temporal adjacency. Phase files 1 and 3 match the hub hashes. Phase 2 differs by six bytes but matches the archived fix and dwell counts and rounded union areas. The December input is H/codex/north/ais.json through 12 December 2026 23:00 UTC, shorter than Study 17's phase 4. Later or otherwise absent operations could alter every priority. The archived replay retains the original all-phase results.

Attribution for the derived data goes to Geoscience Australia and the governments of Australia, Malaysia and the People's Republic of China (2018), GMRT Synthesis, ATSB, Malaysia's progress reports, Lilani's MH370 open search map, MH370-CAPTION, and the supplied study authors. Shared source imagery, even under different product names, cannot provide independent replication. A decision to send a vessel would need validated swaths, actual observation geometry, field-specific detection probabilities, expected incremental detection and cost.
