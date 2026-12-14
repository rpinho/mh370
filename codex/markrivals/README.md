# Private cross-check of three conditional model leaders

The stored grid gives the 2018 search full areal coverage in all 50 sampled cells across the two rival blocks. Two map records instead show those centers in the previous search zone outside the main 2018 strips. Available surface tracks approach both rivals. They cannot settle whether extra survey work took place underwater.

| Center | Lead | All-detection rival | Historical rival |
|---|---:|---:|---:|
| Grid block | 63,15 | 39,8 | 43,8 |
| Latitude south, longitude east | 32.48655, 97.75640 | 34.65942, 93.43317 | 34.19192, 94.01051 |
| Grid 2018 coverage fraction, all cells | 0 | 1 | 1 |
| Grid total detection at center | 0 | 0.9752 | 0.9245 |
| Distance outside 2018 progress trace in km | 74.44 | 19.12 | 18.28 |
| Australian-led GO Phoenix 5 m visible centers of 25 | 0 | 24 | 25 |
| Nearest sampled 2018 surface position in km | 83.29 | 3.10 | 11.88 |
| Nearest sampled 2025–January 2026 surface position in km | 150.11 | 1.57 | 16.60 |

## Pairwise consequence

Hold the Australian and later searches fixed. In the historical rival, the later search layer is zero throughout. Removing the incremental 2018 contribution therefore leaves exactly the Australian missed-detection layer in that block. The lead has no detection in any layer. [Pairwise scores](stress.txt) in the 45–75 s case change from 0.334 to 1.290 for the historical rival relative to the lead. In the 45–90 s case they change from 0.347 to 1.341. Interpolating that 2018 contribution alone gives ties at 0.303 and 0.343 of nominal. These describe a scenario, without deciding whether the rival is the overall new leader or whether the 2018 work was absent.

For the other rival, simultaneous overlaps prevent direct subtraction. Let A,B,C denote mean detection in Australian, 2018 and recent programs, with P the combined detection. Without B, the miss fraction lies between max(1−P,1−A−C) and min(1−A,1−C,1−P+B) by event containment and the union bound. These bounds also hold on averaging within cells. Weight by the exact pre-search grids from markflowpath. The resulting ratios straddle one. Synthetic checks cover 4,096 mixtures.

## Evidence and limitations

- [GA Phase 2 imagery](https://pid.geoscience.gov.au/dataset/ga/120969) via surveygap/raw/gp.tif and seabed cached overviews. Source Governments of Australia, Malaysia and the People's Republic of China, 2018, CC BY 4.0. Nonblank values exclude 0 and 256. The two rival center values are 110 and 86, with 99.89% and 99.97% visible pixels in 101 by 101 native windows. The lead is outside the four available raster extents. The method samples cell centers. No acquisition acceptance or detection rate follows from image presence. Summary uses −1 outside a raster.
- [CC BY 4.0 lilani-dk Site 1 trace](https://github.com/lilani-dk/mh370-open-search-map/blob/ce76ce314641f8e6443112d59dfd003943b5605e/layers/oi-2018-coverage-traced.geojson) of Malaysia updates 10 and 18 through 27 May 2018, via marknewcoverage. Positions use WGS84 azimuthal equidistant projections. A 10 NM radius disk is larger than a 10 NM square. Mapping uncertainty is several kilometres.
- [Ocean Infinity 2019 slide 12](https://www.gebco.net/sites/default/files/documents/gebco_sym19_hesling_oceaninfnty.pdf#page=12) via [marknav](../../marknav/src/README.md). All four registrations give gray at all 50 rival cell centers and zero green. This is a generalized map, potentially sharing geometry with the progress trace. Local registration error can span several km. Color classification cannot exclude isolated infill.
- [CAPTION surface positions](https://www.mh370-caption.net/index.php/armada-tracking/) via marknewcoverage, with December 2026 separate in tracks.csv. Chords interpolate projected fixes at most one hour apart. Ship positions may include transits and interpolation. Missing items are mission-level vehicle navigation and quality-controlled swaths, including holidays and infill, around both rivals.
- Run sh replay.sh in a sibling checkout, offline. Stored fields, kernel tests, and center classifications appear in model.csv, audit.txt and operator.csv. The 4,096-pixel round trip tests locate native image indices and shuffled offsets. The original three positions come from markflowpath/src/switch.csv. No external action.
