# Fifty simulated endpoints blank on the overview

**All 50 are also blank at their containing pixels in both nominal 5 m displays.** The public Deep Tow mosaic has no visible pixel center within one kilometre of 39 endpoints. The AUV mosaic has none within that distance of any endpoint. The other two Phase 2 display layers do not extend to these disks. These counts refer to pixels on a display. A blank patch can still contain surveyed seabed.

Among the 37 [turn endpoints](../warmturn/README.md) outside all three historical outlines, 36 remain blank throughout a one-kilometre disk. One is 583 m from visible Deep Tow imagery. The stricter subset with all sampled historical and Deep Tow vector positions outside also retains all 29 blank disks. Those nearby boundary checks use a finite sample, while the raster check examines every native pixel center in each disk.

| Sample | Count | Deep Tow within 100 m | 250 m | 500 m | 1 km |
|---|---:|---:|---:|---:|---:|
| Outside historical outlines | 37 | 0 | 0 | 0 | 1 |
| Inside a historical outline | 13 | 0 | 3 | 5 | 10 |

Phase 1 multibeam grid elevations are finite at 47 endpoints and range from −3,934 to −3,519 m. Rows 207, 386 and 417 have no grid value at their centers. Each has 12–19 finite cells in its surrounding 7 × 7 square. The 43 published [catalogue points](../contacts/REPORT.md) come no closer than 33 km. This selected catalogue gives no bound on actual inspection or vessel proximity.

## Error at the edge

Nine distinct nearest same-branch overview-positive controls served the 50 modeled points. Eight have a nonzero Deep Tow pixel. **Control 327 has a zero native center and visible imagery only 12.04 m away.** The first expectation that all nine controls should be positive failed. This case is retained as a regression test. Row 0, the first AUV-positive modeled control, also gave a nonzero AUV center. The 370 overview-positive endpoints require a separate check before giving a total native blank count.

## Reproduce

Run `sh replay.sh` with NumPy and pyproj. See [plan](PLAN.md), [results](results.csv) and [controls](controls.py). Rows are zero-based indices in [mapped.csv](mapped.csv). The [native tile archive](tiles.npz) contains 91 AUV and 78 Deep Tow compressed tiles with length and checksum framing. We verify tile offsets by matching distinct compressed lengths, decode each tile with zlib and check all overlaps between recovered ranges. The [48 source ranges](ranges.txt) total 282 MB. To reconstruct, copy the north Python modules and the four matching seabed GeoTIFF prefixes as described in the [earlier reconstruction](../powernative/README.md), then run `python3 -B obtain.py PATH_TO_COPY`. To regenerate the [depth subset](depth.npz), run `python3 -B depth.py PATH_TO_GRID_WITHOUT_EXTENSION` with the original grid.tif. The acquisition scripts check source hashes.

Derived from Geoscience Australia [Phase 1 bathymetry](https://pid.geoscience.gov.au/dataset/ga/122551) and [Phase 2 imagery](https://doi.org/10.4225/25/5b0cd3b139def), Governments of Australia, Malaysia and the People's Republic of China, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Image archive](https://files.ausseabed.gov.au/survey/MH370-Phase2-SOnarImagery-Backscatter-5m-2018.zip).
