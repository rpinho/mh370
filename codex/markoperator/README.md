# Private check of the 2018 record window

**Conclusion.** The operator's 2019 chart strongly favors the Malaysian strip interpretation of *how the search was drawn*. It supplies no independently accepted 2018 AUV observation in the contested 22 NM window. I would keep the window for a records check. I would neither declare a new unsearched area nor change a detection probability on this evidence.

## Map reading

The frozen query is the disputed portion of the 40.744 km square centered at 34.262566° S, 93.982109° E (markleverage full_common). A 200 m WGS84 azimuthal equidistant grid gives 39,837 points or 1,593.48 km². Every point is in the filled 2018 KML LineString and outside the Malaysian chart trace. Pixel labels are area fractions sampled at those points, with no likelihood or detection weighting. The drawing has few independent pixels.

| Source using ETOPO1 registration | Center column, row | km/pixel | Pixels touched | Older grey | Ocean Infinity color | Unclear |
|---|---|---:|---:|---:|---:|---:|
| [Ocean Infinity, GEBCO 2019](https://www.gebco.net/sites/default/files/documents/gebco_sym19_hesling_oceaninfnty.pdf), p.12 | 313.05, 451.69 | 2.90 | 231 | 85.85% | 7.70% | 6.44% |
| [2024 proposal copy](https://mh370.radiantphysics.com/2024/03/05/ocean-infinity-proposes-new-search-for-mh370/) | 493.54, 310.31 | 0.98 | 1,756 | 49.58% | 0.81% | 49.61% |

Of 23 slides, only p.12 explicitly names MH370. Xref 69 matches the cached JPEG byte for byte. Its labelled arrows point to grey ATSB and colored Ocean Infinity regions including green near the window. The annotation gives 125,134 km², 4.5 months, one vessel and eight AUVs. These are aggregate search statistics. The 2024 branded graphic explicitly labels grey ATSB and blue Ocean Infinity. An arc, red symbol, text and borders interfere locally. Nearest-pixel RGB rules in measure.py were chosen visually after the plan. Tightening and relaxing thresholds by 10 levels puts 2019 grey at 80.18–88.20% and 2024 grey at 42.02–52.93%. Unknown includes all unclassified color. Neither grey nor green establishes a pass or its quality.

The older 2014–17 KML polygon contains 99.99% of this target. More than 5 km inside that polygon the remaining 1,301.56 km² is 97.17% grey, 0.11% green and 2.72% unclear on the 2019 map. More than 10 km inside, all 894 km² is grey. This locates most green near a boundary. The older polygon is a chart comparison only. Geoscience Australia's cached GoPhoenix polygon is exactly a bounding box and cannot certify individual pixels.

## Cross-checks and dependence

In an annulus 35–90 km from the center, sampled every 500 m within the 2018 outline, 2019 OI color covers 88.65% of the Malaysian shaded area versus 13.94% of unshaded area. The analogous 2024 fractions are 82.77% and 1.19%. Color recognition is imperfect, particularly on unshaded 2019 margins where green background can intrude.

Conditioning additionally on the older KML polygon, the 2019 green shares are 74.37% of 785 km² versus 5.11% of 4,560 km². This weakens a simple explanation in which older coverage always hides newer work. Most nominal overlaps hug boundaries. Eroding the older polygon by 5 km leaves only 28 km² in the shaded control and 43.75% of that is unreadable. Thus the display rule for substantial repeat passes remains unresolved.

For mutually readable samples in the annulus (74.51% of all samples), the two maps agree 99.62%. This is consistent with reuse of the same coverage geography and common operational inputs. It cannot establish how the layers were constructed. A candidate photograph of the 2024 proposal is a duplicate of the same graphic for this purpose. A projective transform retains 1,157 of 1,212 SIFT matches at 5 px tolerance over virtually the full frame, median error 0.53 px. The second cached 2019 PDF has identical SHA-256. Neither multiple copies nor multiple basemaps provide independent mission records. The archived government weekly reports include the same map series used for the reference trace.

## Placement and falsification tests

There are no coordinate ticks. I used locally normalized brightness and the difference of north–south and east–west array derivatives of smoothed one-minute relief. Coarse image correlation supplied fixed starts (optional exploration in tune.py and tune_small.py, with tune24.py recording an initial larger scale search). No target, KML outline or traced edge was used to fit coordinates. Rough image exclusions suppress most overlays. Three rounds of patch matching and weighted robust quadratic regression align image coordinates to relief. The primary fit omits every fifth tile starting at zero. Held residuals rotate that split over five phases for all 73 or 33 nonoverlapping tile centers. These holdouts assess refinement conditional on coarse placement. Filtering neighborhoods, reference data and coarse search are shared. Reconstruction details are in reg.py and fit.json.

| Year and relief | Median / p95 held residual km | Nearest held center km | Maximum change of target across five fits km | Grey at target |
|---|---:|---:|---:|---:|
| 2019 ETOPO1 | 1.69 / 4.26 | 211 | 0.92 | 85.85% |
| 2019 GMT | 1.92 / 7.75 | 212 | 1.30 | 87.41% |
| 2024 ETOPO1 | 2.05 / 25.18 | 82 | 1.65 | 49.58% |
| 2024 GMT | 2.21 / 25.06 | 85 | 1.44 | 49.70% |

Peak residuals include false matches. The 2019 GMT maximum was 47 km. Conversely the search radius limits detectable error. These diagnostics do not define confidence intervals. Holding the measured image colors fixed and moving the target over 16 directions, minimum grey in 2019 ETOPO1 at 2, 5, 10 and 20 km is 81.23%, 73.51%, 60.75% and 35.17%. A large shift can reverse the map reading. The 2024 ETOPO1 minima are 48.04%, 46.43%, 40.70% and 22.61%. The proposal is weaker evidence, with high occlusion and poor tail accuracy.

I also checked a single shared translation in eight smaller nearby texture windows per map, about 105–206 km from the center, selected as an exploratory diagnostic. These share the coarse fit and some image neighborhoods. Individual tiles can give gross aliases even with strong correlation. The combined ETOPO1 match shifts 2.90 and 0.98 km respectively. Leave-one-window-out maxima are 2.90 and 2.19 km. In 4,096 random displacements of at least 90 km, permitting the same local translation search, none equals the combined ETOPO1 score in either case. These are correlated controls. A quadrant split fails on the southeast in 2019 and northwest in 2024. GMT gives a combined 0 and 10.96 km, with 0 and 761 of 4,096 wrong placements equaling or exceeding those scores. There is no direct control under the ink. In 4,096 synthetic integer shifts per map, adding Gaussian noise with the reference patch's standard deviation, 4,096 and 3,990 recover within one pixel. This tests the matcher under controlled noise only.

## Operations

The eight cached Ocean Infinity hosted reports are Malaysian updates 1, 2, 4–9. I also checked 10 and 18. Update 2 page 2 names two geological contacts. Assuming UTM 46S and deleting an extra decimal point in the first northing puts them 154 and 223 km from the center. Neither assumption supplies a reliable in-window fix. Updates 8 and 10 page 2 report AUV launches and southern-leg progress. Update 9 explicitly credits some additional area to verified processing during transit. I found no accepted, georeferenced 2018 AUV swath for the window in these sources. This inventory cannot rule out records elsewhere.

Of 3,182 cached third-party Seabed Constructor position rows, 30 fall inside the disputed window across six dates. First check the 13 timestamps on 14 March 2018 from 00–14 UTC and five on 28 March from 17–21 UTC, then 25 February and 10, 11 and 15 March. The vessel can operate away from its AUVs. These timestamps only prioritize queries for mission IDs, underwater navigation, accepted swath edges and rejected or reacquired lines. Include adjacent launch/recovery cycles. The cached 2025 vessel graphics and Australian earlier phase release concern other operations.

## Private replay

PLAN.md was committed before measurements. Inputs remain in the neighboring private caches. Their hashes, including source URL records, are in INPUTS.sha256. The mask metadata cite Malaysian updates 10 and 18. Vessel cache hashes match the files listed in markinfill/fresh/sources.json. The GEBCO deck, ETOPO1 and GMT paths are in marknav/src/retrieved.json, the proposal photograph in manifest.json and the higher quality copy in clean.html. No external action was taken.

Use an existing Python 3.12 environment with requirements.txt, set ENV to its absolute directory (default .reg), and run `sh clone.sh`. It creates a fresh local Git clone, links neighboring input directories for reading, verifies them, replays all measurements, checks output hashes and requires a clean working tree. The exploratory coarse starts are specified in reg.py, so the broad search is optional. CSVs contain raw fractions, controls, operations and the negative checks. This audit concerns cartographic evidence only.
