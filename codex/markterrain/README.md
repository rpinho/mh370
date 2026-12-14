# Ten mapped gaps and the limits of the shipborne depth grid

**Private retrospective analysis. No inference of aircraft debris, AUV activity or accepted coverage. Unsuitable for navigation.** The mapped terrain does not invalidate the earlier timing example by extra path length. It does invalidate a simple fixed-depth interpretation on some survey lines. The published grid is too coarse to determine actual acoustic shadows across the proposed swaths.

The two holes numbered 4 and 5 near C7 are on relatively gentle terrain in this grid. Within 1 km, elevation spread is 25 and 33 m, below 98% and 90% of nearby comparison windows respectively. The site 9 window has the largest absolute spread at 158 m, close to its local median. No site ranks above its local 90th percentile in maximum one-cell slope or full relief. These are descriptive ranks from highly overlapping spatial windows.

| ID | Center depth, m | Relief within 1 km, m | Max adjacent E–W or N–S slope | Max required height for one clear primary ray per center, m |
|---:|---:|---:|---:|---:|
| 0 | 4,176 | 36 | 2.6° | 0.86 |
| 1 | 4,164 | 52 | 3.9° | 2.82 |
| 2 | 4,154 | 60 | 6.7° | 2.58 |
| 3 | 4,160 | 95 | 7.8° | 0.68 |
| 4 | 4,282 | 25 | 4.4° | 2.33 |
| 5 | 4,291 | 33 | 3.8° | 1.69 |
| 6 | 4,288 | 75 | 6.7° | 0.97 |
| 7 | 4,224 | 65 | 8.1° | 1.32 |
| 8 | 4,079 | 67 | 4.9° | 1.51 |
| 9 | 4,204 | 158 | 12.2° | 4.70 |

Depth and the last column use bilinear interpolation. Heights are thresholds above interpolated bottom along the chosen straight rays. Equality allows grazing. **They are not estimates of safe operating altitudes.**

## Assumptions the measurements challenge

* **Flat path.** Along 32 fixed primary segments including the run-in/out, four lines have >40 m elevation spread, two at site 8 and two at 9. At site 9 the bottom rises by 55.93 and 49.50 m in the original direction. A hypothetical constant depth beginning 40 m above bottom would intersect the rendered surface. Tracking the smooth surface at constant clearance adds just 15.34 m to 34.01 km, about ten seconds at the hypothetical 3 kn. That excludes turns, connecting travel, pitch limits, transients and tracking errors. It cannot establish time in real conditions.
* **Horizontal or slant range.** Markstrip explicitly uses 40–160 m of horizontal range. If instead the outer 160 m were slant range with the same horizontal blind width, at 80 m altitude 6–18 of 30,378 primary zero-cell centers fail over the 15 profile and translation combinations, all at site 9. Zero fail on the flat counterpart. The independent orthogonal view has 5–30 failures, possibly at different places. No center fails at 20 or 40 m in either view. This is a conditional sensitivity to changing the range definition.
* **Buffer and overlap.** At site 1, the extreme padded support point is 159.41 m horizontally from its sole candidate line. At 20 m height the slant distance is 160.35–160.46 m, enough to lose that padding under the alternate definition in all 15 cases. At 80 m the same challenge fails at sites 1, 3, 6, 7, 8 and 9. A single support point can refute but cannot verify full padding. On flat ground, the 96 m spacing yields just 19.15%, 16.46% or 2.60% overlap under a 160 m slant cap at 20, 40 or 80 m. Repeating the earlier flat center-return budget with reduced horizontal width to restore 20% gives 33, 34 and 40 lines, leaving 11.02, 10.56 and 7.76 hours. The unmodified flat benchmark gives 32 lines and 11.52 hours. The latter budget calculation does not incorporate terrain.
* **Unresolved terrain.** In the coarse model every tested ray has a critical height under 8.27 m, including both triangular interpolations and shifts by half a cell. Yet **at every site** one smooth +5 m bump with a matching −5 m dip can block a single-look center at 20 m. The pair leaves all grid sample positions unchanged and preserves the integral in that projected pixel. Each lobe has radius about 29–30 m. These are explicit alternate surfaces, not observed structures. Neither their presence nor their absence can be deduced from these samples. The paired changes do not guarantee indistinguishable raw survey soundings or identical gridding under the actual processing pipeline.
* **Confidence.** High for digest, decoding and arithmetic agreement. Moderate for broad relative terrain differences. Low for gradients near cell size. No reliable shadow frequency, acoustic detection probability, vehicle capability or accepted footprint follows. A distinguishing observation would be the actual quality-controlled sonar footprint and AUV navigation/depth trace, augmented by independent finer-scale numeric bathymetry and uncertainty masks at the same locations.

## Sources and reconstruction

The [2017 Phase 1 metadata](https://ecat.ga.gov.au/geonetwork/srv/api/records/d887e71a-71dc-4851-94a9-920f7b7cc7e5?language=eng) identifies shipborne multibeam surveys GA-4421, GA-4422 and GA-4430. The [archive](https://files.ausseabed.gov.au/survey/Southern%20Indian%20Ocean%20(MH370)%20Bathymetry%202017%20150m.zip) metadata.txt points directly to [100315](https://pid.geoscience.gov.au/dataset/ga/100315). Geoscience Australia / AusSeabed and the governments of Australia, Malaysia and the People's Republic of China, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The decompressed COG is SHA256 247f4be9f1044eb1ca9305369fc117be9ab9f375632f2772c3af788c1794094e. Its EPSG:3857 150 m pixels span 124.58–125.70 m on the ground near the sites. This is sampling pitch, not resolved detail. The separately inspected SI46_45m.tif in the [optimal product](https://files.ausseabed.gov.au/survey/MH370Search_Surveys_GeoCAT_82625_GeoTIFF.zip) is three-channel unsigned 8-bit rendered color with roughly 99.54 m spacing, excluded as numerical bathymetry. [Geoscience Australia's review](https://www.atsb.gov.au/sites/default/files/2024-02/mh370-data-review-2022-final-report-v2.pdf#page=6) explains the limits of shipborne data.

The Go Phoenix mask blocks, centroid data and line endpoints are pinned from private Codex markstrip commit 267d135a3386b62b468d189d98f45f7af27a1698, drawing on [Phase 2 imagery](https://researchdata.edu.au/the-search-flight-images-visualisation/3436437) and the [2022 review](https://www.atsb.gov.au/sites/default/files/2024-02/mh370-data-review-2022-final-report-v2.pdf#page=9). These exact zeros are a proxy for marked gaps. They are not proof that the same area was unsearched. No restricted tracks were used.

Run `sh replay.sh` with PY pointing to the environment in requirements.txt, Python 3.12. Rasterio is needed only for optional reconstruction via `python extract.py` with ../../records/GA.zip and grid.tif. That step verifies the archived TIFF byte-for-byte, reads the requested 462 × 440 subset via GDAL, then independently decodes its four original compressed blocks (tags.py from Codex records) and asserts identical samples. meta.json records offsets and hashes. Offline replay checks every retained block and the subset digest. See METHODS.md for diagnostics.
