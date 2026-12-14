# How much can a repeat pass change the regional comparison?

**The model needs evidence that a repeat survey improved detection.** Even if the disputed 2018 footprint in the 22 NM square is accepted in full, the ranking changes under different assumptions about what a second pass can see. The same four earlier image layers reproduce C5 and C6 from the prior study. Neither feature is a new finding. No new location or sonar acceptance claim follows.

## What the native rasters show

The 16 NM square was selected by [the leverage test](../../markleverage/src/README.md) because it can change the ranking in the primary model. The 22 NM square is an exploratory enlargement selected across five flight variants. These are areas for checking survey records. See [the plan](PLAN.md), [extension](EXTENSION.md) and [review](REVIEW.md) for chronology. The first study used two complete native rasters and two overview layers. We then acquired and checked both additional full rasters.

| Display measurement | 16 NM | 22 NM |
|---|---:|---:|
| GO Phoenix pixel centers | 35,263,574 | 66,633,232 |
| Blanks in GO Phoenix | 353,687 | 2,849,771 |
| Blanks after matching all four layers | 90,677 | 2,162,636 |
| Any visible image | 99.743% | 96.754% |
| Blank count allowing a one-pixel shift in each of the three other grids | 90,589–90,779 | 2,162,069–2,163,217 |

Counts use nearest native pixel centers and exclude 0 and 256. The shift test permits a different displacement for each pixel, a deliberately loose bound. Zero is a display rule, including in layers without an explicit no-data value. The four layers are part of the earlier campaign. The largest connected blank in the 22 NM square meets its boundary. Its area inside this clipping window cannot be interpreted as the full size of a gap.

The largest two fully enclosed blanks coincide with [historical C6 and C5](../../simsmall/src/shapes.csv) to within the saved rounding of the centers of the largest inscribed circles. Their 8-connected areas are 0.430 and 0.398 km², and using 4-connectivity gives the same counts. On the alternate AUV grid they measure 0.432 and 0.398 km². Principal axes are 46.5° and 45.8° east of grid north. Approximate clearances from the inscribed centers to visible pixels are 237 and 226 m. Their centers lie 5.54 and 4.77 km outside the digitized 2018 shading. Both have depth samples throughout on the coarser bathymetry. The immediate 25 m rims have nonzero imagery while both interiors are zero. Their shape fits a paired acquisition or processing gap but cannot identify its cause. Use [interior.geojson](interior.geojson) for imagery inspection only. See [two.log](two.log) and [union.log](union.log).

## Sensitivity to repeated detection

The [comparison](regions.csv) uses the [paired flight model](../../markalong/src/README.md) and the fixed 100 km disks. We first matched all six baseline strip and outline results to 1e−12. For this table we substitute the four native products at the 12,100 quadrature points in the 22 NM square. Older coverage outside it remains the fixed overview. We keep the two illustrative 25% weights, equal bank signs, all transport factors and the same local terrain rules. Positive gaps favor the northern disk. Values are conditional model mass differences in percentage points.

| 2018 footprint | Independent detection | Nested old and 2018 detection | All detection nested |
|---|---:|---:|---:|
| Traced strips | −1.644 | −1.880 | −2.526 |
| Add 16 NM window | +0.162 | −1.702 | −2.351 |
| Add 22 NM window | +1.105 | −1.611 | −2.261 |
| Filled outline | +12.666 | −0.546 | −1.278 |

With marginal detection a and b, the two-campaign miss probability ranges from max(0, 1−a−b) through 1−max(a,b). Independence gives (1−a)(1−b). The first two columns apply the later miss factor independently. In the third column joint miss is one minus the largest of all three detection rates. No joint detection rate has been measured here. The 22 NM change requires **60.45%** of its modeled incremental independent-detection effect. Moving just the additional 2018 passes 43.98% of the way from independence toward nesting erases the reversal. Moving every 2018 pass simultaneously gives a 40.01% threshold. These linear interpolations mix joint probabilities. They have no direct interpretation as correlations or fractions of physical area. See [threshold.csv](threshold.csv). The smaller square requires 91.18% of the independent effect.

## Blind chart comparison

In [the independently registered May chart](../../markmapblind/src/README.md), the 22 NM window has 102 blue and 19 ambiguous centers out of 121. Zero centers are confidently shaded at any of the six dates under any of four rules. The same is true of the 64 centers in the smaller square. Attributing the entire extra survey to all ambiguous May cells in the 22 NM window still gives a southern lead of 1.478 points or 1.295 under doubled registration error. On all disputed cells, the primary classification favors the south even with all ambiguous assignments directed against it, by 0.601 points. Under doubled registration error the same test can favor north by 0.282. These assignments operate on the unnormalized regional contrast. They need not maximize the normalized value. See [panels.csv](panels.csv) and [disputed.csv](disputed.csv).

The source chart undercounts reported area and cannot certify an omission. It is shared with the traced-strip analysis. The independent [surface-position test](../../marktrackblind/src/README.md) found returns in this area and many controls. Separating prior coverage from actual additional coverage still requires 2018 accepted swaths, imaging times, navigation and any line rejection or infill logs. Distinct look directions and original sonar channels would help assess whether the two surveys shared blind areas.

## Reproduce privately

Use sh replay.sh in a sibling clone. The local Python in ../../surveygap/env uses rasterio 1.5.2, scipy 1.18.1, shapely 2.2.0, numpy 2.5.5 and pyproj 3.8.0. Checks include 4,096 synthetic gaps, intact and scrambled controls, 4,096 injected crossings with same-sign controls, random feasible joint tables, alternate geometry, resampling and hashes. INPUTS.sha256 pins the shared files. The complete AUV and Deep Tow rasters are in ../raw/phase0.tif and ../raw/phase1.tif, outside Git. From their parent use python3 -Bu src/download.py only for re-acquisition. The ZIP extra field is 20 bytes for the second local header. An early assumption of zero failed an offset assertion. The fixed reader checks the next entry, both ZIP integrity checks and a regression test. The native grids, unlike the earlier partial tiles, can be sampled throughout.

Source [Geoscience Australia Phase 2](https://pid.geoscience.gov.au/dataset/ga/120969), Governments of Australia, Malaysia and the People's Republic of China, 2018, CC BY 4.0. [Phase 1 depth](https://pid.geoscience.gov.au/dataset/ga/100315) from the same governments. [2018 trace](https://github.com/lilani-dk/mh370-open-search-map/blob/ce76ce314641f8e6443112d59dfd003943b5605e/layers/oi-2018-coverage-traced.geojson) by lilani-dk, CC BY 4.0. Derived files remain local.
