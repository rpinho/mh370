# Comparing the dark region with nearby sonar texture

**The surrounding texture runs near 60°. The dark region runs near 118°, or 106° when a higher intensity threshold joins it to an adjacent region.** These directions are approximately 46–59° apart. A straight feature along the dominant background axis, or at right angles to it, fits poorly. We cannot determine the cause of darkness or the direction of the specific survey pass.

The [641-pixel square](../darkcontext/README.md) has one published contact within 25 km of the model center and none within 10 km. FD0302_ROV, 13.297 km away, lists block 17B and a heading of 235.921°, equivalent to 55.921° when direction along the line is ignored. This is close to the texture axis. But 35 of 42 nonzero catalogue headings lie within 10° of this heading, so the match has little specificity. There is no evidence that this contact’s survey line crosses the patch.

## Background comparison

We excluded the entire dark bounding box including its joined extension plus margins of 32 or 64 pixels. Each estimate uses complete disjoint 96-pixel squares outside the expanded box. The 32-pixel margin retained 24 squares. Values below are degrees clockwise from true north modulo 180. Ground scale was computed at the center.

| Fourier wavelengths, m | Fourier axis | Smoothed gradient axis | Tiles within 20°, Fourier and gradient |
|---|---:|---:|---:|
| 20–60 | 58.71 | 54.94 | 14 and 16 |
| 60–160 | 59.54 | 59.21 | 17 and 17 |
| 160–350 | 50.19 | 58.74 | 15 and 16 |

Both estimators use axial doubling, Hann weighting and average per-block normalized moments. The gradient result rotates the gradient by 90° to estimate the tangent. The 64-pixel buffer leaves 21 squares and gives 60.16° and 60.19° in the middle band. Giving every block’s axis unit weight instead gives 64.4° and 63.46°. Weak anisotropy, overlapping frequency bands and few long cycles limit interpretation. Neither measure independently separates geology from acquisition effects.

On a line through the region’s median cross-axis position extending 600 m beyond each end, 2.9% of interpolated intensities fell below 100. Parallel lines displaced 80 m gave 3.7% and 12.9%. For the long shape at threshold 150, none fell below 150 on the extension. The mean steps across the two interior raster tile boundaries were at percentiles 43.9 and 2.5 of comparable steps. These checks address straight extensions and file tile edges only. A curved swath or internal processing boundary is still possible.

## Replay and limits

Run `sh replay.sh` using NumPy, SciPy and pyproj with the neighboring darkcontext folder. [Registered plan](PLAN.md) and [full results](results.txt). Both algorithms recovered all 4,096 injected middle-band sinusoids to 10° at coherence above 0.5, with zero matches in paired noise or shuffled images. This strong test applies only to those artificial lines. Among 4,096 sets of random patch directions, 70 met the half-block support rule alone. Bright and dark step controls were recovered 4,096 times each, versus 69 random matches on noise. The first tiling attempt included undersized edge blocks. The corrected loop checks every patch extent before combining them.

Sources include the [GA Phase 2 contact register](https://services1.arcgis.com/wfNKYeHsOyaFyPw3/arcgis/rest/services/MH370_Phase_2_contacts/FeatureServer/0) from the existing [catalogue snapshot](../local_look/README.md) and [Deep Tow mosaic](../powernative/README.md). Derived analysis, Geoscience Australia, Australian, Malaysian and Chinese governments, 2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No aircraft or survey omission identified.
