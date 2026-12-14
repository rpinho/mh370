# Independent lower bound outside the GP file

**Four distinct enclosed regions support 120 m radius disks entirely beyond the GP footprint under the primary value convention.** These are positive witnesses. No conclusion about acceptable sonar coverage, a vehicle route, an incident or the presence of an object follows. This exercise used only four cached native files from Geoscience Australia, Commonwealth of Australia.

| Local region | Longitude E | Latitude | Rectangle lower bound m | Independent geodesic bound m |
|---|---:|---:|---:|---:|
| 350 | 91.698100 | −36.571750 | 122.80 | 122.69 |
| 351 | 91.702300 | −36.576250 | 123.13 | 122.97 |
| 355 | 91.331809 | −36.688817 | 135.26 | 135.03 |
| 373 | 87.825700 | −37.938750 | 348.57 | 348.51 |

The coordinates are test centers, with extra digits retained for reproducibility in base_witness.csv. They need not be optimal. Each is in a different component even when uncertain grid cells and diagonal links are allowed. DHJ has raw 0 at the first three centers and does not extend to the fourth. Both phase layers have raw 0 at all four. In the primary analysis 0 and 256 are absent. GP and Phase 0 have no explicit nodata, DHJ specifies 256 and Phase 1 specifies 0.

## Topology changes the answer

At **92.67190 E, −34.85675**, native clearance exceeds 125 m. The coarse inner boundary looks closed, but the permissive envelope extends to the exterior. The native grid intersection test in boundary.py resolves a positive-width four-connected path of empty rectangles to an independently exterior grid cell under both rules. This opening is excluded. Exterior here means a connected path to the margin of a padded grid around the files. The imagery alone does not distinguish the physical cause of a footprint boundary.

When DHJ 0 counts as present, two distinct enclosed positive witnesses were found. The southwestern one above remains. A much larger region near 92.18350 E, −36.05325 has DHJ code 256 at its center. Classifying adjacent zero pixels as present can seal an exterior channel, even as total blank area shrinks. Its center has 74 cells of chessboard depth, giving a guaranteed radius of at least 3,660 m from the empty square alone. Local native tests cap their reported clearance at 650 m. This is a topology sensitivity, with no physical interpretation assigned.

## Independent algorithm and checks

PLAN.md was committed as 656b7f8. The angular grid has 15,200 rows and 19,000 columns, origin 85° E, 32.6° S, spacing 0.0006° east and 0.0005° south. Python and zlib read the first BigTIFF image directory and native DEFLATE tiles directly. The cache bypasses repeated decompression by identical compressed bytes only. All tiles contributed. The C++ reducer expands integer-index overlap outward by 0.000001 native pixel. A coarse cell is untouched when no eligible native value intersects it. Complete support requires one file to cover every overlapping cell with eligible data. We keep separate planes for the two value rules.

A four-connected path of untouched cells to the margin proves exterior connectivity. If even the eight-connected envelope lacking complete support cannot reach the margin, an inner component is enclosed. GP is retained for topological checks. A lower bound on distance to its bounding rectangle excludes disk overlap with GP. For this domain, 83 and 109 km per degree are conservative lower WGS84 scales. The center of a fully empty five-cell square is therefore at least 124.5 m from its boundary. We also tested the best grid center in each qualifying three-cell square group, refining a near miss by local grid search. Rasterio independently reads native rectangles around each center. We minimize distance to their edges using lower local metric scales and a numerical guard. A second calculation takes geodesic distance to each supported native pixel center minus an upper half diagonal. The 160-pixel halo spans more than 660 m. A local shift must retain overlapping blank neighborhoods with the certified coarse component.

The post-primary challenge (FOLLOWUP.md) used 12×12 subdivisions to derive necessary empty-neighbor layouts. It found 96 extra plausible coarse cells in eight smaller enclosed inner components. For each, a 32×32 subgrid of nearest supported pixel-center distances plus a half-subcell diagonal gave a full-cell upper bound. The largest was 115.406 m. This supplementary check does not promote the witness search to a general completeness proof.

Run `sh replay.sh` in a local checkout two directories below work. GEO selects a Python environment with NumPy, SciPy, rasterio and pyproj. Clang++ builds tile.cpp. Checks include 4,096 randomized overlap and coverage comparisons, 4,096 planted openings and 4,096 opened-to-exterior controls. Rasterio independently checked 1,024 tiles per file against the direct decoder. The global native scan peaked at 0.81 GB resident and region labeling at 1.89 GB in the first run. No external actions or vessel identifiers.

A clean local clone of 052c7ca reproduced all ten hashed outputs and remained clean. Elapsed time 58.19 seconds, maximum resident memory 1,883,947,008 bytes.
