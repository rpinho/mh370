# Private comparison of the 15 frozen centers

**431 was partly mapped already. Only 671, 674 and 1357 lack a prior feature match in these local catalogs.** This is novelty relative to the checked records. The public raster already contains every feature. No evidence here establishes missed coverage, a unique cause or a detection.

| Frozen component | Prior record |
| --- | --- |
| 205, 206 | simsmall C7 partner and C7. Both match the bright pink additional marks in the 2022 review, independently registered as surveygap indices 4 and 5. |
| 600, 603 | simsmall C3 and C10 |
| 723, 725 | simsmall C8 partner and C8 |
| 931, 935 | simsmall C5 and C6. Also present in markrepeat. |
| 1606, 1670 | simsmall C1 and C2. The derived 2014–17 gap map covers about 85% and 73% of the local blank pixels. |
| 75 | review2022/analysis/largest.csv line 18, a previous automatic image component. Its centroid is 169 m from this peak on the same blank, with 0.401 versus 0.399 km². No specific map attribution. |
| 431 | Inside one derived 2014–17 map gap. The gap overlaps 45% of the roughly 2.47 km² connected image feature. This is a partial match, with different boundaries. |
| 671, 674, 1357 | No earlier explicit image or gap match found. The first two are neighboring features and cannot be counted as independent evidence. |

**Source records.** Geoscience Australia's 2022 review, PDF p. 9 Fig. 3, explicitly labels the bright pink symbols as equipment failure. The association with 205 and 206 is an inference from georegistration. The chart coordinates differ by 56 and 15 m respectively. No further cause is assigned. The atsbgap layer in simsmall/src/areas.geojson is a derived third-party map with a 1 km² threshold. All 15 points lie inside a broad product footprint. None lands in an interior ring of the three checked Phase 2 vectors or within 1 km of a listed technical contact. Absence of a chart mark is weak evidence, particularly outside the review region and below mapping thresholds.

**Audit.** matches.csv has one row per center and distance.csv lists the closest point in each comparison. Distances are WGS84 meters. Prior labels are accepted only on the same four-connected blank sampled at the first native raster's pixel centers using all four layers, with zero and 256 deemed blank. Areas are approximate. These tests reproduce all ten simsmall matches at 50 m, versus seven at 25 m. The larger window for 431 avoids truncation at the original crop. simsmall partner labels refer to the other member of each pair. No count pools repeated catalog entries. Surveygap lists native centroids while review2022/examples records digitized marks. The 705-point historical comparison includes nonspecific regional samples. Those points are controls only.

All 4,096 short-range injections matched. Neither the 8,192 larger-offset controls nor 4,096 scrambled pairs matched at 100 m. All 4,096 synthetic barriers and reconnections classified correctly. Of 4,096 sets of 15 displaced centers, none matched more than one simsmall point at 100 m. Selection and overlap preclude interpreting that as significance. Run ./verify.sh from a sibling clone for hash verification and exact replay.
