# One more blank pixel in a complete check of 420 modeled endpoints

**51 of 420 simulated positions are blank in the nominal 5 m public displays.** The [earlier check](../turnnative/README.md) confirmed the 50 overview blanks. Of the remaining 370 checked here, just one loses coverage. It is the already suspected control at row 327. That changes the count of blank centers by one and leaves the count of one-kilometre blank disks at 39. The example demonstrates how an overview can misrepresent the edge of a display. Public image boundaries cannot establish actual inspection or exclude wreckage.

## Resolution and product checks

At row 327 the whole 3 × 3 block centered on the position is blank in both applicable products. The nearest visible Deep Tow pixel center lies **12.037 m** away, with 538 visible pixel centers within 100 m and 60,998 within one kilometre. The AUV display remains blank throughout the kilometre disk. The other two products do not extend to the disk.

Of 47 positive AUV overview locations, 45 remain visible. Rows 17 and 378 both lose AUV display coverage but have visible Deep Tow pixels. None of the other 323 picks up AUV coverage. DHJ covers 93 positions by extent. Their native values are 65 instances of 256 and 28 of zero, both treated as missing in that product. The GoPhoenix layer lies outside this set.

The containing pixel always agrees with the nearest center, checked by WGS84 distance to all nine pixel centers. An intentional half-cell convention error also leaves the combined result unchanged. The neighboring nine pixels have uniform Deep Tow mask status at every position. AUV status varies within the neighborhood of rows 138 and 348. In 4,096 synthetic examples a single zero cell is lost when the surrounding 8 × 8 array is averaged. This demonstrates one possible mechanism. It does not identify the source overview algorithm.

## Reproduction

Run `sh replay.sh` with NumPy and pyproj. [Native windows](windows.npz) retain the 3 × 3 blocks and the larger edge windows. [Results](results.csv) use zero-based row indices from the [frozen turn table](mapped.csv). The [plan](PLAN.md) preserves the selection and sensitivity tests.

To reconstruct from the [source archive](https://files.ausseabed.gov.au/survey/MH370-Phase2-SOnarImagery-Backscatter-5m-2018.zip), copy the matching four GeoTIFF prefixes and north Python modules as in the [previous check](../turnnative/README.md). Run `python3 -B dhj.py PATH_TO_COPY`, then `python3 -B obtain.py PATH_TO_COPY` and `python3 -B compact.py tiles.npz`. The [AUV and Deep Tow receipts](ranges.txt) cover 121 ranges totaling 700 MB, including cache reuse. [DHJ receipts](dhj.txt) cover six ranges totaling 162,406,865 bytes. A 5 MB trial failed the minimum eight independent offset votes. A wider 9 MB request passed. Only accepted ranges are in the receipt list. We check repeated tiles byte for byte, validate compressed framing and decode 145 AUV, 143 Deep Tow and 50 DHJ tiles. The full tile set hash is checked by compact.py.

Derived from Geoscience Australia [MH370 Phase 2](https://doi.org/10.4225/25/5b0cd3b139def), Governments of Australia, Malaysia and the People's Republic of China, 2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
