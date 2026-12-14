# Four-site referee

13 December 2026, private. The [site set](EXTEND.md) was fixed before processing. See [first-site methods](LEAD.md), [results](results/four.txt), [checks](results/audit.txt) and [review registration](results/review.txt).

**C7 coincides with an equipment-failure gap mapped during the 2022 review.** Figure 3, p. 9 of the [Geoscience Australia report](https://www.atsb.gov.au/sites/default/files/2024-02/mh370-data-review-2022-final-report-v2.pdf#page=9) marks additional gaps identified in the earlier data. This identifies a map feature, not an aircraft. The supplied point may derive from the same map or data. No independent discovery or posterior probability follows. Of these four sites, only C7 lies within the requested 40 nautical mile review radius. GA reviewed high-resolution data for 29% of that circle and lacked the 2018 Ocean Infinity data (pp. 5–6, 8).

## Was C7 surveyed later?

No site-specific underwater evidence located in the checked sources. In the [Malaysian reports](LEAD.md) the nearest Site 1 fill to C7 is about 13–15 km away. The nearest 2018 slow ship segment came within 12.3 km. The later slow segments were all more than 67 km away at ≤3 kt, but a 9.07 kt transit on 5 Dec 2026 09:00–09:30 UTC passed 6.28 km away by interpolation. Crossing directly would require at least 16.397 kt averaged over that half hour. This exceeds every observed half-hour average in that series but cannot be categorically excluded. The 15 kt hypothetical speed cap would leave just 647 m clearance by triangle inequality. None of these calculations constrain robot locations.

## Matched tests across all four

All distances km. U10 and U18 columns measure separation from shaded region at RGB45. The trace is [Lilani’s independent processing](https://github.com/lilani-dk/mh370-open-search-map/tree/ce76ce314641f8e6443112d59dfd003943b5605e) of the same Malaysian reports. Slow segments use ≤3 kt displacement average. Last column is the nearest later interpolated transit at any speed after excluding >20 kt or irregular segments.

| Site | U10 | U18 | Outside trace | 2018 slow | 2025–26 slow | 2025–26 transit |
|---|---:|---:|---:|---:|---:|---:|
| C5 | 4.76 | 6.32 | 4.75 | 1.67 | 46.68 | 22.46 |
| C6 | 5.68 | 8.10 | 5.56 | 0.89 | 46.03 | 23.25 |
| C8 | 3.96 | 8.00 | 5.20 | 5.37 | 65.97 | 18.89 |
| C7 | 12.97 | 15.23 | 13.70 | 12.30 | 67.73 | 6.28 |

All eight nominal site-panel combinations lie outside fill under all three RGB tolerances, all four registration choices, two-pixel closing and 4,096 UTM jitters each at tolerance 45. These diagrams are generalizations. C5 and C6 are only 816 m apart, less than a map pixel. They share the same slow vessel segment on 25 Feb 2018 06–07 UTC. The 07 UTC position at 93.84521 E, 34.17773 S was 1.82 and 1.01 km away respectively. A different 18.09 kt apparent transit comes closer but may be a sampling artifact. Every one of 3,182 Seabed Constructor coordinates lies on a Web Mercator 2¹⁷ grid to rounding precision. That step is ~253 m here. No Armada coordinate matches both axes at the same tolerance. **Do not assign sub-grid precision to the 2018 track.** The slow proximity makes the original underwater vehicle logs for this hour a worthwhile check, while the coarse map alone would miss it.

The [CAPTION legend](https://www.mh370-caption.net/index.php/armada-tracking/) assigns 2018 to the space between the red and orange outlines. C5, C6, C8 and C7 lie inside orange by 5.38, 6.19, 6.17 and 14.19 km. The first study's outer-only measure was corrected by this rule. The earlier envelope can contain substantial sonar holidays, as C7 illustrates.

Testing regular intervals only hides a six-hour gap beginning 27 Feb 2025 00 UTC. With no assumed interpolation across that gap, exact ship visits to C5 or C6 between its endpoints require at least 18.23 kt average. This is above a hypothetical 15 kt cap but below 20 kt. The [audit](results/audit.txt) includes these irregular windows solely as speed constraints.

## Registration adversary

After inspecting the thumbnail, I registered the [follow-up](REVIEW.md) separately. Figure 3 had sufficient legible frame ticks. Figures 1–2 have dark-on-black frame areas obscuring controls and were excluded from coordinate inference. UTM46S fit to 20 one-coordinate frame ticks yielded leave-one-tick-out RMS 58 m, maximum 150 m. Geographic bilinear gave 48 m but missed the independent center dot by ~239 m versus 14 m UTM using the rounded center pixel. All four fits place C7 within 0.6 pixels of a magenta pixel center. The local scale is 109 m/px, and the 30 km scale bar measures 29.82 km. The printed 10, 20 and 40 NM circles measure ~2% short. Do not calibrate positions from those radii.

C7 projects to (547.55, 691.64) in the original 1381×976 image. Its rounded pixel is RGB (213,33,166). The strict magenta component at threshold 60 has centroid 49 m from C7, below one pixel. Of 4,096 synthetic ±1.5-pixel jitters, every one lies within a pixel of magenta at thresholds 30, 60 and 90. In a uniform central viewport comparison 11, 5 and 2 points respectively fell within one pixel, and 48, 8 and 6 within three pixels. Threshold 30 failed a background check and merged two neighboring marks. Retain 60 and 90 for matching. These are resolution checks, not statistical significance. Unknown line widths and compression preclude footprint or area estimates.

Decisive next test for C7 is matching the 2022 holiday polygon to an actual later high-resolution swath and quality record. For C5/C6 it is the 25 February 2018 nearby operation record. Surface tracks cannot settle either.
