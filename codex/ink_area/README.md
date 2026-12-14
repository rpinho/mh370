# What a blank public image can hide

**Fugro recorded a sonar contact where the public overview is blank.** The closest visible pixel centre to FE0194 in the public 40 m autonomous underwater vehicle (AUV) overview is 7.91 km away. The [contact record](../contacts/REPORT.md) identifies the file, ping and date. It does not identify aircraft debris. The discrepancy means the public overview alone cannot establish an unsearched area.

![Comparison of published survey markings with visible AUV imagery](survey.png)

For A, B, C and sample 12062 the nearest positive cells in that layer are 6.02, 4.89, 10.88 and 5.06 km away, respectively. All four lie inside the magenta Fugro Equator region of [ATSB Figure 65](https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf#page=97). Individual tracks and acceptance decisions cannot be read at that scale.

## Could misalignment explain this?

We matched the two maps by withholding a square around A roughly 90 km across. The rest of the image determined the best integer translation within eight pixels of the printed graticule. The two references were counts of visible 40 m cells aggregated to the coarser diagram with square-root weighting, and presence or absence alone. We repeated each across the corridor and its northern portion with three color settings. All 12 estimates favored moving the diagram one pixel south, about 1.5 km here. Every site remained inside the plotted Equator region after removing one pixel along its edge. The tests are correlated. Local distortion and differences in how campaign lines are drawn remain possible. See [offsets](offsets.csv).

## How much of the map is ink?

The middle color criterion assigns approximately 33,516 km² to the union of the three campaign markings. Varying the threshold gives 24,690–49,451 km². The total positive area of the public overview is 16,624 km². A saturated mark on a diagram, a positive cell in a display and a quality-approved survey are three different quantities. Changing ink thresholds alone nearly doubles the estimate. The diagram cannot serve as an accepted-swath polygon.

[Table 3.6 of the Fugro report](https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf#page=225) gives 5,491, 7,431 and 5,234 line kilometres for the three AUV campaigns, totaling 18,156. Figure 65 labels 17,156 line kilometres. We leave the difference of 1,000 km unresolved. At a hypothetical 2 km total width and no overlap, the two totals imply 36,312 or 34,312 km². This is an illustrative scale, with no assumed uniform operating swath. Under the middle color rule the Equator marking alone implies 2.37 km² per reported line kilometre and the other two together imply 1.63. The report also gives 700 km² for Supporter and Harmony in a discussion of virgin territory. A trace that revisits previously mapped ground cannot be compared directly with a new-area accounting figure. [Area sensitivity](area.csv)

**Request priority.** The original vehicle navigation and acoustic files, data holidays, shadow polygons, acceptance reports and any records of excluded images for blocks 13A and 13C could reconcile these sources. No contact has been made.

## Reproduction

Run `sh replay.sh` in a disposable copy with Python 3, NumPy, SciPy, Pillow and pyproj. The optional chart uses Matplotlib. The JPEG is the original embedded ATSB figure, SHA-256 44478b606fd1cacab7df07720c3be40eb42664f60b27d19f1693bda9b67c4672. The archive of positive cell runs was derived from Geoscience Australia, Governments of Australia, Malaysia and the People's Republic of China, MH370 Phase 2 AUV visualisation layer (2018, CC BY 4.0). It describes the display at 1:8 overview, with row and start/end columns on its WGS84 grid. This is a private research comparison unsuitable for navigation.

The first synthetic palette failed before measurement because two hue angles had been estimated incorrectly. Recomputing angles directly from legend colors corrected the error. Regressions check all three swatches. The ellipsoid integral agreed with 4,096 random geodesic rectangles to 3 parts per billion. No scrambled areas matched to one part per million. Cyclic correlation recovered 4,096 planted translations with zero random-pair passes. The diagram area uses graticule interpolation, with a Mercator alternative. The map tests cannot measure the probability of detecting wreckage. [Initial plan](PLAN.md) · [Registration plan](CROSS.md)

[Records lookup and unsent draft](RECORDS.md) · [22 WGS84 lookup polygons](record-zones.geojson). Vertex distances and winding were independently checked in local azimuthal projections after GeoJSON round-trip.
