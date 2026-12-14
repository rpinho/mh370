# Survey records at 39 simulated endpoints

**All 39 centers lie inside the Fugro Equator acquisition polygon. Only 31 have Phase 1 multibeam backscatter at their centers.** These locations were selected because no Phase 2 display pixel center was visible within a kilometre. The coarser acquisition records and imagery measure different things. No record here shows an accepted search sonar pass or identifies wreckage.

## Where the mapping products disagree

Rows refer to the [modeled turn table](mapped.csv), starting at zero. The three rows below also have no value at their centers in the [Phase 1 depth grid](../turnnative/README.md). Positive distances indicate a point outside an outline. A minus sign indicates distance inside it.

| Row | Fugro Equator acquisition outline | Fugro Supporter acquisition outline | 150 m depth outline | Nearest 30 m backscatter pixel |
|---|---:|---:|---:|---:|
| 207 | −702 m | 571 m | 108 m | 1,917 m |
| 386 | −3,327 m | 8,175 m | −62 m | 162 m |
| 417 | −723 m | 737 m | 114 m | 1,969 m |

The [original 30 m archive](https://files.ausseabed.gov.au/survey/MH370-MultibeamEchoSounder-MBES-SearchPhase-1-BackscatterGrids-30m-2017.zip) contains one GeoTIFF labeled GA-4421. The [compilation metadata](https://doi.org/10.26186/150685) lists multiple vessels, so the file name cannot identify individual passes. Of the 39 disks, 35 contain a backscatter pixel within a kilometre. Rows 206 and 416 lack one even within 3 km, despite finite depth at center. Of the 11 edge comparisons and nine distinct overview-positive control positions, all 20 have backscatter at the center. The 30 m layer is a shipborne measurement. Its resolution cannot establish a detailed search for aircraft debris, as the [ATSB review explains](https://www.atsb.gov.au/sites/default/files/2024-02/mh370-data-review-2022-final-report-v2.pdf#page=6).

The [AusSeabed survey register](https://warehouse.ausseabed.gov.au/geoserver/ausseabed/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=ausseabed:MARINEDATAREGISTER_ACQUISITIONS_INDEX&outputFormat=application/json&bbox=87.8,-38.7,89.9,-36.95,EPSG:4326) returns 14 features by bounding box. Only two polygons actually intersect the query rectangle. GA-4430 includes four centers and comes within a kilometre of two more. The register and the depth compilation can share inputs. The [NCEI multibeam inventory](https://gis.ngdc.noaa.gov/arcgis/rest/services/web_mercator/multibeam_dynamic/MapServer/0) returned no track in the rectangle. The [broader NOAA inventory](https://gis.ngdc.noaa.gov/arcgis/rest/services/web_mercator/trackline_combined_dynamic/MapServer/0) returned seven surveys. None of their track lines came within 11 km of any blank center.

## Could the December ship support a round trip?

**No 65-hour round trip at 4 kt over ground fits any of the 39 disks under the stated model.** The 1,050 [public ship positions](https://github.com/trise5631/trise5631.github.io/blob/dd83657be8291324703785109dad339bb9efd45c/tracking.js) from 21 November 2026 at 21:30 UTC through 13 December at 18:00 UTC are 30 minutes apart. This calculation treats all reported points as constraints, allows the ship 50 km/h between them, and requires both launch and recovery by ARMADA 86 05 in the recorded interval. It reserves zero hours for work. It says nothing about other ships, longer deployments, earlier campaigns, or future movement.

For distances a and b from the disk center at consecutive fixes, the ship can come no closer than (a + b − 50 × elapsed hours) / 2 km by the triangle inequality. We also enforce nonnegative distance and both endpoint inequalities. Across all intervals the smallest bound is 260.98 km. We subtract the one-kilometre radius per leg, pair every possible departure and pickup interval, and divide by the longest allowed elapsed time for that pair. This gives **necessary** speeds, rounded here, of at least 4.36 kt anywhere and 4.60, 4.88 and 4.60 kt for rows 207, 386 and 417. A faster vehicle need not be able to complete the trip. The [simple bound](december.csv) uses the closest interval twice and is weaker than the [paired calculation](now.txt).

Allowing 5 km position errors still excludes all 39 at 4 kt and 65 hours. With exact positions and 72 hours, the minimum necessary speed exceeds 4.03 kt. At 96 hours this test excludes none. Keeping hourly positions excludes all 39 at 65 hours, while four-hour spacing excludes only six. Retaining only either of the tracker’s two display classes plus endpoints creates gaps of 27 or 167 hours and removes the exclusion. These classes describe stops on the [source map](https://www.mh370-caption.net/index.php/armada-tracking/). Their inclusion is a sensitivity check, with no claim that the underlying positions are independent or free of interpolation.

Earlier hourly ship records put the nearest interpolated segment at least 90 km away in the 2018 traces and 294 km in the 2025 through January 2026 traces. We excluded missing-hour intervals and apparent travel above 50 km/h. These are straight segments on a local projection. Distances to the carrier cannot tell us where its vehicles surveyed. The decisive missing evidence remains georeferenced towfish and AUV mission logs with accepted coverage and reacquisition records.

## Replay

Run `sh replay.sh` offline with NumPy, Shapely 2.1 and pyproj. [Survey comparison](survey.csv) · [Backscatter](mbes.csv) · [Latest ship calculation](now.py) · [Plan](PLAN.md). Sample 1 denotes an empty kilometre disk and 0 an edge case. Empty clipped geometries have nan distances. Clip boundaries affect reported distances beyond the buffered study area. The 1 km and 5 km tests are within the buffer. One unrelated invalid geometry had matching point classifications after two independent repairs. The checks include 4,096 planted and shifted geometries, sentinel tests, detour inequalities and comparisons against direct pair enumeration.

Optional source reconstruction uses `python3 -B get.py` and `python3 -B pack.py` for records, `python3 -B mbes.py` followed by `python3 -B grid.py` for the raster, and `python3 -B now.py --refresh` for the December track. Live WFS timestamps can change. The archive is private. Ship records from [MH370-CAPTION](https://www.mh370-caption.net/index.php/armada-tracking/) are retained for checking only. Derived from Geoscience Australia [Phase 1](https://pid.geoscience.gov.au/dataset/ga/100315), Governments of Australia, Malaysia and the People's Republic of China, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
