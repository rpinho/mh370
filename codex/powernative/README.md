# Deep Tow imagery around 105 hypothetical contacts

**All 105 windows contain varied imagery and no zero-valued pixels.** The windows overlap extensively. Of 1,071,105 sampled pixels, only 512,877 are distinct. Each repeated pixel agrees exactly. We cannot infer whether the imagery was adequate to identify aircraft debris or how thoroughly anyone inspected it.

The [modeled water contacts](../powerwater/README.md) were fixed before downloading. Each 101 by 101 pixel window spans roughly half a kilometre on each side in the nominal 5 m visualization. The largest distance from a requested point to the center of its containing pixel was 3.26 m or less. At least 69 intensity values occur in every window. Zero is the no-data value for this layer. The minimum measured value was 22, and the largest was 255. Shadows, artifacts, clipping and resolution limits can still affect real coverage.

## Reproduction

Run `sh replay.sh` beside the other folders with NumPy and pyproj. The [test](audit.py) checks the [fixed sample](mapped.csv), raster registration, all overlaps and 4,096 planted blank, uniform and unaltered examples each. It uses [archived windows](native.npz). A separate reconstruction used [15 byte ranges](ranges.txt), totaling 75 MB. Every range checksum was rechecked. The decoder found 31 native tiles by matching compressed tile lengths, footers and zlib checksums. No prior native windows at these exact locations were available for a separate image comparison.

To repeat retrieval, copy the [north folder](../north/REPORT.md) with its Python files including tags.py, and add the matching 1.tif prefix from the [seabed reconstruction](../seabed/REPORT.md). Run `python3 -B take.py PATH_TO_COPY` and then `python3 -B audit.py PATH_TO_COPY`. The initial temporary copy omitted tags.py. The permanent replay uses only archived arrays and avoids this dependency.

Derived cutouts of [MH370 Phase 2 imagery](https://doi.org/10.4225/25/5b0cd3b139def) from Geoscience Australia, Governments of Australia, Malaysia and the People's Republic of China, 2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Source archive](https://files.ausseabed.gov.au/survey/MH370-Phase2-SOnarImagery-Backscatter-5m-2018.zip).
