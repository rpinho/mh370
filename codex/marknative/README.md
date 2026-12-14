# Private native image check

Block (45,9) has a large mismatch between the supplied mosaic fraction and actual public image pixels. Of its 18 cells labeled zero, eight have over 90% visible GO Phoenix area, five more have over 50%, and five are blank. About 152.75 km² of visible pixels lie in the 18 zero cells. Cell (227,47), at its center, has 546,090 visible pixels of 547,483. The stored depth flag is false there, yet the Phase 1 depth grid is complete in that cell. A geographic omission in the derived layer is consistent with these data. Its software cause requires separate verification.

| Block | Mean stored mosaic | GO Phoenix native | All four overviews | Stored depth present | Native depth | GP or nominal 2018 chart |
|---|---:|---:|---:|---:|---:|---:|
| 45,9 | 27.93% | 72.44% | 73.17% | 28% | 99.996% | 99.05% |
| 44,9 | 71.75% | 72.27% | 73.34% | 88% | 99.996% | 99.10% |
| 46,9 | 76.91% | 74.83% | 75.23% | 96% | 99.996% | 99.92% |
| 43,8 | 99.83% | 98.73% | 100% | 100% | 99.942% | 98.72% |
| 39,8 | 99.61% | 97.08% | 99.91% | 100% | 99.996% | 97.09% |

The 2018 map edge nearly coincides with the edge of the earlier image mosaic. Moving this trace inward by 3 km lowers the first three union fractions to 85.20%, 85.76% and 96.35%. This stress distance has no assigned probability. Neither imagery nor chart shading confirms operational acceptance, vehicle navigation, reacquisition, absence of shadows or the chance of detection.

## Methods and limitations

Use the exact 25 indicated cell indices per block, preserving zero-based row and column in cells.csv. Approximate cell corners by averaging four neighboring centers. Count all native image pixel centers in the resulting quadrilateral and correct area for latitude. Image values 0 and 256 are treated as blank. The second geometry uses separate 2 NM squares oriented by neighboring rows. Maximum absolute difference is 0.16 percentage points. A separate 160 by 160 sample over each cell agrees with native integration within 0.13 percentage points. It also evaluates the intersection of the GO Phoenix display and the later chart. Chart areas agree with polygon clipping to within 0.6 percentage points. All table entries are means of 25 cells. Individual cells differ slightly in physical area. Representative mapped areas are in summary.csv. A 4,096-array test checks mixed blank sentinels, signal and shuffled positions.

[Geoscience Australia Phase 2 imagery](https://pid.geoscience.gov.au/dataset/ga/120969) from the surveygap and turncomplete local archives provides native nominal 5 m GO Phoenix and DHJ rasters. The latter has no visible pixels here. AUV and Deep Tow are available as roughly 40 m overviews through seabed. Overview pixels can fill small gaps. [Phase 1 depth](https://pid.geoscience.gov.au/dataset/ga/100315) and [backscatter](https://doi.org/10.26186/150685) use the 150 m and 30 m Web Mercator grids from records and turnsurvey. Central differences approximate terrain angles with a latitude correction. The slope method is independent of the source grid and maxima can be sensitive to outliers. All GA data credited to Governments of Australia, Malaysia and the People's Republic of China, CC BY 4.0.

The [2018 progress map trace](https://github.com/lilani-dk/mh370-open-search-map/blob/ce76ce314641f8e6443112d59dfd003943b5605e/layers/oi-2018-coverage-traced.geojson) by lilani-dk, CC BY 4.0, ends 27 May. A separate color check on [Ocean Infinity’s 2019 slide 12](https://www.gebco.net/sites/default/files/documents/gebco_sym19_hesling_oceaninfnty.pdf#page=12) reuses the four registrations in marknav. Several km uncertainty and potentially common data sources preclude resolving small infill operations.

Run sh replay.sh from this checkout or its sibling clone. External local inputs are hash pinned. No publication or network access.
