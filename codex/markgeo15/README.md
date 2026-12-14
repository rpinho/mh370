# Do the four pairs share a repeated mask width?

**The GP image contains a recurring separation and heading. Evidence for a single blank width or a specific masking process is weak.** Zero is a display value on GP, which declares no nodata. Repeated spacing could arise in acquisition, processing, or display. The tests cannot establish why an area is blank, what is on the seafloor or whether sonar was acquired.

All 3,302,712,440 native pixels were streamed. Of 2,717,986,025 zero pixels, 7,423,852 are in 786,189 enclosed 4-connected regions. The other zero pixels are connected to the raster rim. Thus the scan covers the whole available file, but only enclosed shapes can enter this comparison. Frozen 1606 and 1670 are part of that exterior in GP alone. The four dyads all map to separate enclosed components. Neither available image extent nor its interior sampling is uniform.

## What repeats

Native GP area centroids cluster much more tightly in angle than the frozen inscribed-disk centers do. Widths below are the full projections of second-moment ellipses along and across the line joining centroids. They are shape summaries in meters. They do not measure the physical width of an acquisition strip.

| Frozen pair | Distance | Axial heading | Widths along | Widths across |
|---|---:|---:|---:|---:|
| 205/206 | 834.5 | 133.8° | 475, 465 | 372, 375 |
| 671/674 | 826.6 | 136.4° | 550, 416 | 298, 310 |
| 723/725 | 805.0 | 133.0° | 487, 449 | 341, 386 |
| 931/935 | 779.5 | 132.9° | 513, 551 | 1034, 1050 |

931/935 runs nearly perpendicular to the pair axis, unlike the other three dyads. The frozen disk axis of 152.5° changes to 132.9° because one disk center lies about 214 m from the area centroid. See prior.csv and mapped.csv for exact geodesics and both connectivities.

## Preanalysis and separate follow-ups

PLAN.md was frozen at 66fac55 before scanning. Within each screen keep endpoints at least 2.5 km from every frozen center, ellipse aspect ≤4 and diameter ratio ≥0.7. D is area-equivalent diameter. Count distinct 10 km midpoint blocks to reduce dependence on dense clusters. The controls use 4,096 catalogs per column and per size screen. Values in parentheses are upper tails corrected against the maximum over the family and then the number of size screens.

| GP held-out screen | Pairs | Blocks | Mean displaced (adjusted) | Mean local size permutation (adjusted) |
|---|---:|---:|---:|---:|
| Broad D 80–600 | 35 | 20 | 17.30 (1) | 17.87 (1) |
| Broad D 80–<240 | 15 | 9 | 11.88 (1) | 10.58 (1) |
| Narrow D 80–1000 | 13 | 11 | 1.90 (.0103) | 6.64 (.745) |
| Narrow D 240–1000 | 11 | 10 | .69 (.00073) | 8.60 (1) |
| Narrow D 80–<240 | 2 | 1 | 1.14 (1) | 1.39 (1) |
| Narrow both estimated clearances <120 | 9 | 8 | 1.79 (1) | 4.48 (1) |

The frozen broad test (700–1000 m, 122.5–167.5°, 72 windows) fails the repeat criterion. Its 600 m diameter cap excludes 931/935. After measuring the original centroids, FOLLOWUP.md at 405d44b specified a narrower exploratory test (750–850 m, 130–140°, 1044 windows), including the fourth pair. Native GP has 18 such pairs, of which 13 remain outside 2.5 km and nine outside 10 km. Eight-connectivity gives 18, 13 and eight, with some different members. Displacements disrupt the recurring vector but can violate support and overlap constraints. Local permutations preserve the vectors and test only the size matches. Block occupancy cannot ensure independence. Spatial exclusion cannot undo historical selection, nor can family correction undo adaptive window choice.

D <240 misses elongated blanks. After the overlay, CLEARANCE.md recorded a separate diagnostic using all 890 GP endpoints screened at D 80–1000. This uses maximum native center-to-complement distance ± half a cell diagonal with a local length-scale margin. Ten pairs including nine held out have both upper estimates <120 m. This establishes recurrence among smaller-clearance shapes descriptively. Its family-adjusted comparison is inconclusive. See clearance.csv, tight_summary.csv and tight_nulls.csv.

## Other imagery

At native center samples of the 36 GP regions, 22 regions have alternate imagery values at every sample, one at 99.048%, and 13 at none, under the primary zero convention. See overlay.csv. Testing the combined 4×4 GP-cell blank flags independently leaves just six narrow pairs, the original four plus two small-clearance pairs near (−33.18118, 95.14489) and (−33.88304, 94.44389). The latter is only 1.43 km from a frozen center. The sole held-out pair disappears when DHJ zeros count as data. These screens use related image products and coarse all-blank cells, so they cannot confirm independent coverage. An absent value may also be outside the product extent.

## Replay

Run `sh replay.sh` in a checkout two levels below the local work directory, with the read-only paths in SHA256SUMS available. The flags input is markfullscan's pre-disk raster aggregation. The native GP results do not require those flags to define components. The script uses clang++ and the local geospatial Python via GEO, with NumPy, SciPy, rasterio and pyproj. The native run labeler is checked against SciPy 8,192 times. All 4,096 injected catalogs per window family recovered the planted block count, while zero of 4,096 randomized-heading controls per family reached it. These idealized injections test computation, not field detectability. Native GP pixels are UInt16, compared to zero before byte encoding. Offset regression tests and a second native labeling check cover the 36 overlay shapes. Passing full centroid precision in place of six decimals left all earlier observed narrow summary counts unchanged. Output checksums are in OUTPUTS.

Clean local clone of d22e70e regenerated all 12 hashed outputs byte-for-byte. The source and replay checkouts had no tracked changes after verification.
