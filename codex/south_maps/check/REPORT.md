# Southern trajectory controls and the historical sonar record

**All ten modeled impacts fall within the Australian-led search imagery.** The native Deep Tow mosaic has positive display values at every sampled pixel within 200 m of all ten endpoints, as well as all ten first-burst positions. That defeats the idea that this particular long-recovery trajectory set leads into a visible coverage gap. It cannot establish the quality of the original scans or exclude wreckage.

These are conditional simulations. The [input coordinates](south_maps/southern_starts.csv) put the modeled first terminal satellite transmission roughly **82.45 km east-northeast of impact** in every case. Neither position was measured. Only the impact endpoint is a seabed hypothesis. The earlier position is included to test how easily the two can be confused.

![Ten distinct pairs of burst and impact positions](south_maps/pairs.png)

## What the 38.1°S example shows

The example is a counterexample to an inference from flight feasibility alone. It provides no reason to prioritize 38.1°S for a search.

| Quantity | Modeled first burst | Modeled impact |
|---|---:|---:|
| Position | 38.10000°S, 88.09024°E | 38.42525°S, 87.24319°E |
| Positive native Deep Tow cells within 200 m | 4,992 / 4,992 | 5,009 / 5,009 |
| Distance inside reconstructed 2014–17 footprint | 56.1 km | 44.1 km |
| Nearest Deep Tow footprint boundary | 8.23 km | 5.97 km |
| Nearest Phase 1 grid depth | 3,189 m | 3,720 m |
| Vertical relief inside 1 km | 216 m | 165 m |
| Median and 95th percentile slope inside 1 km | 3.0° / 23.3° | 4.5° / 18.7° |
| Distance outside approximate Ocean Infinity 2018 Site 1 | 373 km | 455 km |
| Distance outside approximate 2025–26 footprint | 392 km | 474 km |

The 5.97 km and 8.23 km distances lead to tiny internal holes in the Deep Tow vector layer. I downloaded both corresponding native tiles. In each case, the target hole is **one isolated zero-valued pixel**, about 25 m². Other zero pixels are nearby. A coarse overview can hide these holes, and a distance to the nearest boundary can make them sound much larger than they are. Neither hole sits at the modeled position. [Native hole checks](south_maps/hole_test.csv) and [footprint rings](south_maps/holes.csv) document the difference.

## All modeled endpoints

Depth and relief use the [Geoscience Australia Phase 1 multibeam grid](https://pid.geoscience.gov.au/dataset/ga/122551). Relief is the vertical range within 1 km. The inside distance refers to the reconstructed combined historical footprint. Later distances refer to [MH370 Map](https://mh370map.com/data/search_areas.geojson) estimates. All are rounded.

| Burst °S | Impact °S | Impact °E | Depth m | Relief m | Inside historical km | Outside 2018 km | Outside 2025–26 km |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 36.0 | 36.32537 | 90.64656 | 3,992 | 92 | 36 | 75 | 121 |
| 36.3 | 36.62535 | 90.20525 | 3,969 | 141 | 37 | 126 | 162 |
| 36.6 | 36.92533 | 89.75045 | 3,952 | 98 | 38 | 178 | 208 |
| 36.9 | 37.22532 | 89.28137 | 3,604 | 168 | 39 | 232 | 257 |
| 37.2 | 37.52530 | 88.79714 | 3,520 | 128 | 40 | 286 | 309 |
| 37.5 | 37.82528 | 88.29678 | 3,311 | 108 | 42 | 341 | 362 |
| 37.8 | 38.12527 | 87.77920 | 3,625 | 42 | 43 | 397 | 418 |
| 38.1 | 38.42525 | 87.24319 | 3,720 | 165 | 44 | 455 | 474 |
| 38.4 | 38.72523 | 86.68738 | 3,572 | 71 | 37 | 513 | 533 |
| 38.7 | 39.02522 | 86.11020 | 3,497 | 111 | 38 | 573 | 592 |

The complete [paired table](south_maps/pairs.csv) includes first-burst coordinates and bathymetry. Each impact falls 1.91–23.49 km inside the Deep Tow boundary, counting even the smallest holes. The [independent reconstruction](https://github.com/arniXIII/mh370/tree/56af9a46c34eb6349385c6e5fbec6ea43a856124/out) also puts every impact inside the historical area and outside both later estimates. The exact distances vary with polygon resolution and assumptions. [Signed results](south_maps/masks.csv) are negative inside.

## What the archived sonar can establish

![Native 5 m Deep Tow imagery at both positions for every model run](south_maps/sonar.png)

- I checked 99,070 native pixel centers inside the twenty 200 m disks. All are positive in the [official 5 m visualization](https://doi.org/10.4225/25/5b0cd3b139def). Neighboring blocks were retrieved wherever the disk crossed an image boundary. These are rendered products. Multiple scans, overlap, look angles, saturation and sonar shadow cannot be determined from display support.
- In the roughly 40 m overviews, every Deep Tow pixel center within 5 km of each impact is positive. None of the ten impact locations has another displayed platform within 1 km. This means the public products cannot independently confirm the view there. In contrast, around the **burst** projections at 38.4°S and 38.7°S, Deep Tow alone covers approximately 87% and 76% of the 5 km disks by sampled centers. The combined display reaches 100% after including AUV. This does not resolve small holes below overview scale.
- [ATSB Figure 73 and its definitions](https://www.atsb.gov.au/sites/default/files/investigation-reports/operational-search-for-mh370_final_3oct2017.pdf#page=105) report 98.7% high-confidence coverage, 1.1% lower-confidence coverage and 0.2% gaps for the red southern area under a 100 m by 100 m gap metric. The reconstructed red outline includes every impact by at least 24 km. These are regional proportions. They cannot assign a detection probability to an individual coordinate. At 36.0°S the burst projection lies close to the approximate regional boundary.
- The largest impact-site relief in the 1 km samples is 168 m for the 36.9°S case. The 38.1°S case has 22% of local grid slopes above 10°. This threshold describes terrain and has no calibrated relationship to sonar performance. Flat and rough sites alike require original review records to distinguish good coverage from low-quality swaths.

[Native counts](south_maps/native200.csv) · [Display by instrument](south_maps/overview.csv) · [Common-grid comparison](south_maps/fusion.csv) · [Relief and slopes](south_maps/terrain.csv)

## What later activity adds

The [CAPTION records](https://www.mh370-caption.net/index.php/armada-tracking/) give one important caution. On 21 January 2018 at 07:00–08:00 UTC, the straight line between hourly Seabed Constructor fixes passes about **58 m** from the modeled 36.0°S-case impact. Estimated segment speed is 17.8 km/h. The closest segment under 8 km/h is about 60 km away. The straight-line minimum is an interpolation and cannot establish the vessel's exact course, let alone deployment of a sonar vehicle.

For the 38.1°S-case impact, even the closest interpolated 2018 segment is about 227 km away. [Malaysia’s update](https://www.mot.gov.my/en/Kenyataan%20Media/Year%202026/MH370%20Search%20Operation%202025-2026%20-%20Update%20to%20Families.pdf#page=2) describes the earlier 2025–26 operations. The later December 2026 ship record is treated separately. Across 335 [public Armada 86 05 fixes](https://mh370map.com/api/live) from 6 December through 12 December at 23:00 UTC, the nearest qualifying segment to **any impact endpoint** was 78.8 km away. The 38.1°S-case endpoint was 451 km away. Ship proximity does not verify or disprove AUV coverage.

The decisive records would be the accepted swath footprints, local low-detection polygons, terrain shadows, high-frequency lines and any follow-up dispositions for the modeled endpoints. A public raster gap alone cannot justify a field operation. This analysis identifies neither a new target nor wreckage.

[2018 and 2025–26 track samples](south_maps/tracks.csv) · [December 2026 samples](south_maps/december.csv)

## Reproduction

From the extracted package run `cd south_maps`, then `python3 -B reproduce.py`. Requires NumPy, SciPy, pyproj and Shapely 2.1. Add `--figures` with Matplotlib installed. The offline replay verifies native tile digests, resamples both positions, checks bathymetry and overview support, and recomputes distances to the archived nearest-edge points and vessel segments. The original nearest-feature search and containment flags require the complete layers.

- `--archive` retrieves 57.6 MB in 24 distinct HTTP byte ranges from the [GA archive](https://files.ausseabed.gov.au/survey/MH370-Phase2-SOnarImagery-Backscatter-5m-2018.zip). Each of the 25 decoded tiles has a unique sequence of neighboring TIFF sizes and valid payload checksums. TIFF metadata prefixes, native tiles and local overview arrays are bundled. To independently rebuild the overviews, run `python3 over.py` in the package’s north directory before `--overviews`.
- `--maps` retrieves [AusSeabed](https://ausseabed.gov.au/data), MH370 Map, independent reconstruction and [historical vessel](https://github.com/trise5631/trise5631.github.io/tree/3e88c149b2a5e3a6bc64f89bc598e380b1e4585f) inputs. Raw vessel tracks are excluded from redistribution. If the live feed changes, the December table is retained as a fixed snapshot. Polygon geometry is repaired with a zero-width buffer and densified at 0.004° before local azimuthal-equidistant projection. Boundary distances include internal rings. Use the recorded signed values rather than counting an internal hole as the survey edge.
- For Phase 1, run `python3 fetch.py` in the records directory before `--terrain`. The elevation raster has nominal 150 m Web Mercator spacing. Local geodesic spacing is used for distances and a 3-by-3 Horn slope estimate. Coordinates and native cell counts use WGS84 pixel areas and local axis spacing. Archived images credit the Governments of Australia, Malaysia and the People's Republic of China, Geoscience Australia / AusSeabed, 2017–18, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Boundary excerpt and annotations credit MH370 Map and [Frederik Lilani](https://github.com/lilani-dk/mh370-open-search-map). Crops and calculations added. Research only.
