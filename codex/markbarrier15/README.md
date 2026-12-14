# Do the GP phase strips constrain gaps?

**Only the midlines strongly constrain a wide all-zero footprint in these sampled neighborhoods. A connected gap can still cross one.** After removing zeros connected to the image edge, the fitted lines have 4.19% zero cells, halfway strips 0.096%, quarter strips 1.81% and the remainder 1.62%. A dense follow-up found one thin, verified crossing through a 100 m halfway strip. It also puts a conservative upper bound of 42 m on the radius of a fully blank enclosed disk centered inside those strips, throughout the eligible portions of these 18 frames. The fitted lines themselves permit much larger gaps.

These are results for a raster's zero mask. Positive samples can be interpolated, filled, composited or otherwise rendered. A nonzero GP value alone does not certify a physical footprint, sensor visibility or search acceptance. Findings are conditional on the supplied 1600–1610 m fit. Halving the pitch would mix the very different line and halfway populations.

## Random transect measurement

[PLAN.md](PLAN.md) was committed as fc6c701 before measurement. Controls passed at 0406a2f. Only the supplied local frame geometry, additional exclusion coordinates and the native GP raster entered the analysis. I had prior knowledge of periodic GP texture but did not use other barrier studies. I used all 18 fitted axes and offsets, with phase increasing southeast. The selected neighborhoods are a convenience sample and can share coverage and acquisition history.

Each frame contributes 128 random along positions on each side between 2 and 8 km. Positions lie in the middle 70% of equal strata, seed 82976. Sample across ±6.4 km every 2.5 m by forward WGS84 geodesics. Recalculate phase at each native cell center by inverse geodesic. Exclude native centers within 2050 m of any of the 18 pair midpoints or any of the 27 supplied disk-test centers, including negative cases. The extra 50 m absorbs pixel extent and local plane approximation. This excludes the known sites without conditioning on any further blank's properties.

The GP raster has 2,717,986,025 zeros and 584,726,415 positive pixels with values through 255. Literal zero is the operational definition of missing. A streaming row-run union finds each zero component in the full native raster. Primary exterior zeros have a path through shared edges to the image boundary. The 8-neighbor variant admits corner contacts too. Connected-to-edge is a topological definition. An enclosed region can still lie outside intended acquisition.

[Audit totals](audit.csv) start with 23,592,960 in-bounds path samples at 4,608 transects. Within-frame deduplication leaves 13,714,616 native cell visits. Removing 670,920 near known sites and 313,408 already counted by a previous frame leaves **12,730,288 distinct cells**. Of these, 12,253,047 are positive, 265,202 are exterior zeros and 212,039 are enclosed zeros. Eligible counts below include all positive cells and enclosed zeros. Each band has half-width pitch/32, approximately 50 m. Quarter comprises two bands. Long columns count unique missing cells on a sampled zero run at least that long. The last two columns concern positive pixels only. Texture is mean absolute intensity difference across right and lower positive neighbors with their own pair denominator.

| Phase | Eligible | Enclosed zero | Zero % | ≥100 m | ≥200 m | Mean positive | Texture |
|---|---:|---:|---:|---:|---:|---:|---:|
| Line | 755,920 | 31,681 | 4.191 | 12,677 | 6,480 | 122.33 | 10.18 |
| Midway | 792,195 | 763 | 0.096 | 98 | 56 | 90.86 | 8.47 |
| Quarter | 1,562,414 | 28,326 | 1.813 | 18,862 | 16,139 | 115.69 | 8.56 |
| Remaining | 9,354,557 | 151,269 | 1.617 | 81,594 | 68,778 | 104.02 | 8.68 |

Combining line and midline gives 2.096% versus 1.645% elsewhere, concealing the halfway minimum. Counting exterior zeros raises line and midway rates to 8.465% and 0.849%. Removing 8-connected exterior gives 4.151% and 0.096%. Midline rates at half and double band width are 0.084% and 0.140%. Positive texture varies less than zero frequency and has intensity dependence. [rates.csv](rates.csv) contains all denominators. ID 0 denotes pooled distinct cells.

## Rotations and spatial dependence

For each frame, compute complement rate minus strip rate. Balance 12 connected groups of frames linked by center distances under 10 km. Apply 8192 seeded null phase rotations on a 256-bin grid, with equal shifts within each group, preserving the individual cell denominators. Seed 47182. Use the maximum absolute-scale **signed depletion** across line, midway and their union, for any enclosed zero and ≥100 or ≥200 m runs, giving nine primary comparisons. Ranks add one to numerator and denominator. They measure phase alignment under this conditional rotation model. Frame choice and fit offsets need not be exchangeable in the underlying survey.

All 18 frames show halfway depletion. The mean depletion is 1.632 percentage points, with leave-one-group-out range 1.259–1.777 and primary family rank 1/8193. Thinning to 11 centers at least 19 km apart gives 1.517 points and the same rank. Shifting bands approximately ±50 m leaves 1.505 and 1.660 points. The corresponding ≥100 m and ≥200 m comparisons have primary family ranks 0.103 and 0.213. The line shows an average **increase** of 2.572 points in zeros. In an extra conservative 81-test maximum over three widths and three exterior definitions, the original halfway result has rank 0.170. The less comparable edge-inclusive effects have much larger absolute variation. [rank.csv](rank.csv) reports all comparisons.

## Where a barrier claim fails

[Run counts](lengths.csv) cover 41,308 enclosed runs, 883 censored by masks or window edges, 1,338 at least 100 m and 625 at least 200 m. Width is observed sample count times 2.5 m, including the observed length of censored runs. Path sampling can miss thin interposed positive slivers. Crossings count eligible strip opportunities on paths, so frames can revisit the same gap. A complete crossing requires every sample in a strip to be zero. The denominator requires the whole strip to be in bounds, outside site masks and free from exterior cells. [crossing.csv](crossing.csv) records partial mask exclusions separately.

| Phase | Nominal | Eligible | Some zero | Complete sampled crossing |
|---|---:|---:|---:|---:|
| Line | 32,768 | 29,760 | 3,592 | 379 |
| Midway | 36,864 | 34,837 | 239 | 0 |
| Quarter | 73,728 | 68,600 | 2,381 | 699 |
| Eighth phases | 146,944 | 135,989 | 8,281 | 632 |

Including exterior changes zero halfway crossings to 256/35,093, all in frame 16. Even after excluding exterior, a single component has observations on both sides of a halfway strip. This prompted the dense check frozen in [DENSE.md](DENSE.md) after the transect analysis. An independent local labeling confirms 40 midway sign straddles across 39 unique enclosed components. A 1 m grid flagged full 100 m crossings in frames 1 and 16. Frame 1 failed finer sampling. In frame 16, component 653150 spans −88.46 to +56.31 m across the halfway axis, with just 11.32 m between extreme along coordinates of cell centers. At along 3731, 3732 and 3733 m each 100 m segment remains zero at 5,001 points, every 2 cm, including the four corners of ±0.01-pixel boxes at each sample. The middle segment is centered on **94.2095142° E, 34.27500862° S**. See [fine.csv](fine.csv). These are verified witnesses, with no completeness claim for all subpixel crossings.

## Conditional radius bounds

For the same frames, enumerate native enclosed zero centers using the entire local raster and pad frame margins by 10 m and strip half-widths by 5 m to include cells intersecting a boundary. Use 2040 m around known exclusions for this padded audit. A pixel step is below 5.2 m in either dimension at these latitudes and the center-to-corner distance is under 4 m. At every candidate in a strip, a nearest positive native center in index space gives a conservative upper radius in meters by rounding up 5.2 times pixel distance plus 4.01. A separate nearest-neighbor tree on positive boundary pixels agrees with the distance transform to 0.0001 pixels. Crop truncation can only increase this upper bound when using a real in-crop positive witness.

The maxima for enclosed disk centers in halfway strips are **36, 42 and 61 m** for nominal half-widths 25, 50 and 100 m. The 50 m audit includes 7,627 padded enclosed-zero center observations, with repeats across frames. This bounds a solid all-zero core where the center lies in such a strip. A protruding edge or a thin bridge can cross. The bounds do not apply to masked sites, exterior components, other sections of the mosaic, or physical footprints containing positive rendered pixels. [bounds.csv](bounds.csv) gives per-frame values and counts of rounded upper limits reaching 100 m.

Conversely, at **95.19659268° E, 33.17798652° S** in frame 9, 5.91 m off the fitted line, direct geodesic distance to the nearest positive center is 621.755 m. Subtracting 4 m leaves a conservative 617.75 m all-zero radius in GP alone. The nearest excluded site is 4.84 km away. This is a counterexample to treating fitted lines as barriers. [line_points.csv](line_points.csv) lists checks of large upper-bound candidates, including the 5 m strip padding.

## Validation and replay

[checks.txt](checks.txt) records 4,096 synthetic streaming masks matching independent component partitions at both connectivities, and 4,096 detections of planted depletion with zero detections in 4,096 shuffled and 4,096 null samples at a 0.1 demonstration threshold. Cut strips, exact native rate denominators, row boundaries and the false 1 m crossing are regression checks.

Use Python 3.12.13 with [requirements.txt](requirements.txt), clang++ with C++17, and the existing four local files in [INPUTS.sha256](INPUTS.sha256). From this folder run `PYTHON=/absolute/path/to/python sh clone.sh`. This creates a clean private local clone, links input roots, compiles the streaming labeler, reruns checks and measurements, verifies [OUTPUTS.sha256](OUTPUTS.sha256) and checks Git cleanliness. No network is required.
