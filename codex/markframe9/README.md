# Native image coverage at 95.19659 E, −33.17799

**Close this as a GP-only opening at the query.** The entire roughly 622 m radius GP opening around that point contains alternate image values under the strict zero rule. The sole residual elsewhere in the long GP blank has a total area of 25.27 m², roughly one GP pixel, 7.75 km from the query. Its total area is too small to contain a disk of radius 2.84 m. Counting DHJ zero as present removes even this residual. This checks displayed data values only. No accepted survey quality, underwater path, cause or failure can be inferred. The frozen stopping rule therefore ends the investigation without assigning surface visits.

| Native raster | Value at query | Nonzero coverage of full GP region by WGS84 area |
|---|---:|---:|
| GP | 0 | 0% |
| DHJ | 37 | 99.938886% |
| Phase 0 | 0 | 0% |
| Phase 1 | 207 | 47.789516% |
| Alternate union |  | 99.999856% |

The query is within a meter of the maximum-clearance GP grid center (95.19659268, −33.17798652), a sampled 621.76 m from the nearest nonblank center. An estimated 617–627 m bracket allows a half-cell diagonal and local scale margin. The 4-connected component contains 693,397 pixels over 17.499448 km². It has an equivalent diameter of 4,720.27 m, axis about 44.2° and a centroid 5.514 km from the query at 95.15537655, −33.21364162. Eight-connectivity adds three pixels with the same peak. GP zero is an image convention. GP declares no nodata. All four images cover this region geographically. Primary values exclude 0 and 256. At GP cell centers, 693,396 of 693,397 have a primary alternate value.

The native count and center match existing GP4 component 95203 in markgeo15. Its diameter exceeds the markphase15 screen's 1,000 m upper cut. The closest previously reported merged 120 m positive is 75, 29.57 km from the query. This is consistent with the native area check.

PLAN.md was frozen at 3a89deb. Run `sh replay.sh` from a local checkout two directories below work with the sibling inputs listed in SHA256SUMS. GEO selects a Python installation with rasterio, NumPy, SciPy, pyproj and shapely. The analysis subdivides the GP component at all native raster boundaries and integrates WGS84 surface area over the resulting rectangles. It also checks each alternate by direct pairwise overlap and the combined residual by independent geometric clipping. Both methods give 25.26605 m². In result.txt, the local-plane estimates use one common scale at the query. The WGS84 row integrals above supersede those approximations. Synthetic controls covered 4,096 randomized overlaps and 4,096 connectivity and clearance checks. Raster credit goes to Geoscience Australia, Commonwealth of Australia. All analysis is private and local.

A clean clone of 98d7d75 reproduced the output checksum and stayed clean.
