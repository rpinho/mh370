# Blind mainland-distance replication

Private. I used only the supplied archived trajectories and polygon geometry. Group = floor(ID/2048), each group has 2,048 simulated IDs per scenario. I counted distinct IDs with a saved west record through quarter-day index 1080 inclusive at most 50 km from the coastline of polygon zero. The data omit positions outside 110–122°E, 18–36°S. A count describes records in that window.

| Scenario | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| coarse-both | 370 | 486 | 360 | 102 | 1439 | 906 | 674 | 1498 | 427 |
| coarse-cur | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| coarse-high | 831 | 941 | 852 | 817 | 13 | 186 | 954 | 94 | 974 |
| coarse-replica | 12 | 39 | 15 | 6 | 401 | 284 | 50 | 102 | 20 |
| coarse-wave | 11 | 23 | 15 | 12 | 404 | 305 | 38 | 113 | 20 |
| coarse-wind | 38 | 95 | 38 | 33 | 601 | 246 | 100 | 374 | 83 |
| fine-both | 131 | 187 | 134 | 155 | 1385 | 914 | 307 | 1187 | 112 |
| fine-cur | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| fine-high | 806 | 906 | 793 | 828 | 41 | 380 | 959 | 247 | 824 |
| fine-replica | 42 | 19 | 39 | 11 | 473 | 337 | 14 | 82 | 58 |
| fine-wave | 42 | 7 | 38 | 16 | 456 | 330 | 21 | 97 | 53 |
| fine-wind | 92 | 45 | 74 | 31 | 359 | 294 | 44 | 266 | 136 |

## What changes the answer

* [Independent method](referee.csv). Across 12,361,619 eligible positions the two algorithms gave identical primary classifications for all 221,184 scenario-ID combinations. Raw UTM distance would change five decisions. One minimum lay within 1 m of the cutoff, fine-wind group 7. Under 25/75 km thresholds, group 4 retains the highest count in both replica, wave and wind cases. Coarse-both changes leader from group 7 to 4 at 75 km. Coarse-high switches from 8 to 6. A distance threshold cannot establish interception, strandings, object survival or recovery.
* [Early stops](stops.csv). In coarse-high, group 4 has 13 recorded hits and **2,035 unresolved early stops without a hit**. In fine-high the equivalent numbers are 41 and 2,001. Treating early stops as definitive non-arrivals is unsupported. The plus_unresolved column assigns every such dry/exit case a possible hit for sensitivity. Neither that value nor the hit count bounds an unobserved full route if the geographic window misses other coastal encounters. Early censoring means day less than 270. Stop code 2 is dry, 1 is exit, neither implies mainland proximity. Observed_270 in results.csv counts any recorded hit plus IDs without early censoring. It does not imply full spatial coverage.
* [Temporal checks](audit.csv). There are 29,175 proximity events counting one per scenario-ID, including 22 first seen exactly at index 1080. Keeping only whole-day samples gives 28,817 events. The 31 intermediate straight lon/lat positions per *consecutive* quarter-day add nine under a screened near-shore check. This is a finite sensitivity calculation. It cannot recover hidden turns, gaps or sub-step transport. Three extra IDs have recorded terminal proximity by day 270, all just east of 122°E. None of the first qualifying samples fell inside the mainland polygon. Later dry stops cannot retroactively cancel recorded proximity. [Full threshold and timing checks](results.csv).

## Geometry and verification

The [frozen design](DESIGN.md) treats neighboring shoreline vertices as joined by shortest WGS84 geodesics. Closed ring zero has 213,065 vertices. Other polygons are excluded. [Primary method](geo.py) subdivides segments to at most 250 m and queries a 3D ECEF tree. For a 50 km near-perpendicular foot, half-step spacing adds roughly 0.16 m, while chord shortening is about 0.13 m. Within 4 m of a decision threshold, candidate original segments from a 15 m chord search margin are refined by projecting and iterating the geodesic perpendicular foot, constrained to the segment. A coarse 0.1° mesh prunes faraway points. The [second method](referee.py) breaks the original shoreline into independent 96-edge polylines in UTM zone 50S. It uses buffered grid-cell tests, a separate STRtree, and WGS84 ternary search around candidate segments in the 49.5 to 50.5 km band for unresolved IDs. We verified all 271 remaining near-threshold records and obtained the same per-ID decision under both methods.

[Checks](controls.py) inject 8,192 known near positions, 8,192 far negatives and 8,192 offsets within 5 m of the decision boundary at the westernmost vertex. The classifications all match. The coarse chord is an approximate distance away from the decision boundary, so the regression checks exact mode separately. A hypergeometric shuffle over 4,096 randomized assignments per scenario tests fixed group sizes and total counts. These distributions have no inferential meaning for physically different trajectories. We checked all input hashes, array shapes, sample indexes and recorded time bounds.

Run `sh replay.sh` from a sibling git clone in work/flapwestref. [Hashes](SHA256SUMS) pin the raw payloads copied into ../raw. ../scratch holds regenerated per-ID distances outside Git. Use Python with NumPy, SciPy, pyproj and Shapely in ../../env. Input fields used are west and end only. No outside distribution.
