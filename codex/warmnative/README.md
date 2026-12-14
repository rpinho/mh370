# Deep Tow imagery at 399 additional modeled contacts

**All 399 windows contain varying imagery with no zero-valued cells.** Each window spans 101 × 101 cells on the nominal 5 m Deep Tow display. The farthest requested point lies 3.45 m from the center of its containing pixel. Brightness ranges from 42 to 255. Zero indicates no data in this layer. Clipping, shadows, possible mosaicking and sensor limitations prevent a positive assessment of inspection quality. This test cannot establish a crash location or exclude wreckage.

The [frozen model outputs](mapped.csv) sample three connected groups of overlapping windows. Of 4,070,199 sampled cells, 1,063,126 are distinct and 190,616 coincide with the [earlier 105](../powernative/README.md). The additional 872,510 cells bring the combined total to 1,385,387. None of these counts is a count of independent observations.

Two implementations checked common pixels by sorting global pixel coordinates and comparing overlapping rectangles directly. All 2,717 window pairs that overlap agree. All shared pixels across the two batches agree. Shifting the earlier shared intensities by one position produced 179,014 disagreements. The two batches derive from the same source, so agreement cannot detect a shared georeferencing error. Of 399 windows, 133 cross a source tile edge and eight cross both axes. The [controls](controls.py) include 4,096 synthetic examples per condition for masked centers, missing edges, uniform fields, clean windows, tile seams and indexing errors.

## Replay

Run `sh replay.sh` with Python 3, NumPy, SciPy and pyproj beside the powernative folder. The [audit](audit.py) checks the [cutouts](native.npz) against the model coordinates and [recorded output](result.txt). To regenerate the windows offline, run `python3 -B take.py PATH_TO_HEADER_COPY PATH_TO_RANGE_CACHE` here. The first path holds the 1.tif prefix and Python modules described in the earlier 105 reconstruction. The second contains parts/ matching [these hashes](ranges.txt). All 23 tiles were recovered from the 15 existing ranges. No additional download was needed.

Derived cutouts of [MH370 Phase 2 imagery](https://doi.org/10.4225/25/5b0cd3b139def) from Geoscience Australia, Governments of Australia, Malaysia and the People's Republic of China, 2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Source archive](https://files.ausseabed.gov.au/survey/MH370-Phase2-SOnarImagery-Backscatter-5m-2018.zip).
