# Forty days of unusually strong light attenuation in the measured box

Private, isolated Aqua MODIS comparison for 89–94°E, 39–37°S. **2014 ranked first in each of five successive nominal eight-day Kd_490 composites from March 6 to April 14.** It ranked first against every available comparison even when using only the locations observed in both years for a given date. The second optical product, adg_443, ranked fifth across the five dates and varied much more.

The five-window average Kd_490 was **0.061135 m⁻¹**. This exceeded the next highest complete year, 2020 at 0.051782, by 18.1% and the median of the other 20 complete years by 31.3%. The highest individual 2014 average came on March 22–29, with 99.70% valid area. Higher Kd_490 means stronger attenuation of downwelling light at 490 nm. Absorption by dissolved and detrital material at 443 nm averaged 0.011047 m⁻¹, 5.8% above its other-year median.

## Rankings

Means refer to each window's valid area. One is highest. Matched wins compare Kd_490 in 2014 against the specified other year on the pixels present in both, separately for each date. Different matched subsets make the wins descriptive comparisons. The last row weights windows equally.

| Start DOY | 2014 dates | Kd_490 m⁻¹ | 2014 Kd coverage | Kd rank | Matched wins | adg_443 m⁻¹ | adg rank |
|---|---|---:|---:|---:|---:|---:|---:|
| 065 | Mar 6–13 | 0.059570 | 70.23% | 1/22 | 21/21 | 0.011156 | 7/22 |
| 073 | Mar 14–21 | 0.060224 | 32.14% | 1/22 | 21/21 | 0.010894 | 8/22 |
| 081 | Mar 22–29 | 0.064229 | 99.70% | 1/22 | 21/21 | 0.012987 | 3/22 |
| 089 | Mar 30–Apr 6 | 0.060963 | 34.21% | 1/21 | 20/20 | 0.009977 | 12/21 |
| 097 | Apr 7–14 | 0.060690 | 83.54% | 1/21 | 20/20 | 0.010222 | 8/21 |
| Five | Mar 6–Apr 14 | 0.061135 | 63.96% | 1/21 | 20/20 | 0.011047 | 5/21 |

[2014 summary](summary.csv) · [Annual and per-date ranks](annual.csv) · [All measured values](composites.csv) · [Pairwise comparisons](pairs.csv).

## Missing data and attacks

* I checked all 220 nominal files in the 2003–2024 archive. Both 2022 DOY 089 products report a global two-day range. DOY 097 reports just three hours outside the nominal dates, with no local valid pixel. These are excluded for their respective full-window ranks, and 2022 is excluded from the five-period mean. The first three 2022 Kd windows were second in each comparison. Even the partial 089 file has lower Kd, 0.058156. Restricting to shared locations for this auxiliary case gives a tiny 0.000134 m⁻¹ lead for 2014 with 10.23% shared area.
* In 103 eligible date-year comparisons Kd was higher on the intersection in all 103. Requiring 25% area overlap retained 85 of them, with 85 wins. Requiring this much overlap in every window left eight complete pairings, all lower than 2014. An alternate parser reproduced all 206 pairwise effects across both bands to output precision. [Audit](audit.txt).
* The five-window rank for Kd stayed first after [omitting any one date](omit.csv), using median pixel values, uniform pixel weighting or limiting each field to its 5th–95th percentiles. It remained first in all five windows when restricted to 2003–2020 under the exact R2022.0 label and separately to nonleap years. Excluding any one of 16 geographic blocks also preserved the rank in each period. [Checks](spatial.csv) · [Block tests](blocks.csv).
* **A strict spatial balance test failed for three windows.** Requiring 10% observed cells in every one of the 16 blocks left 2014 unrankable for DOY 065, 073 and 089. It ranked first in 081 and 097 on that basis. The two sparsest windows cover about a third of the box, so their averages could miss features. Only 190 pixels, 3.29% of area, were observed in all five 2014 windows. Restricting all comparisons to available pixels within this small footprint reduced Kd ranks to third and second on the first two dates. An intersection across every eligible year left zero pixels on 073. Matching individual pairs does not correct for selective scene availability.
* The 2014 result had already been seen against 2013. Dates, region and target year carry selection effects. Adjacent composites are dependent, and the counts are not independent trials. No chance estimate, source identification, timing of onset, current direction or conclusion about the cause follows. These eight-day optical summaries do not establish a continuous event at every place or on every day.

## Reproducibility

[Original design](PLAN.md), [metadata gate](VERSION.md), [post-result stress tests](EXTRA.md). Source [NASA Ocean Biology Processing Group, MODISA L3SMI](https://oceandata.sci.gsfc.nasa.gov/opendap/MODISA/L3SMI/) and [all exact URLs and processing versions](products.csv). Same DOY in each year means one calendar day earlier in leap years. R2022.0 covers 2003–2020, R2022.0.1 covers 2021, and R2022.0.3 covers 2022–24. All other retrieval fields and quality masks used here agree in units, scale and range. Direct equivalence of calibration across patch versions has not been assumed.

The 48 × 120 center grid at 24 pixels per degree aligns exactly with the box. Spherical clipped areas, no imputation. Packed fill −32767. Valid ranges 50 to 30000 for Kd, −30000 to 25000 for adg, with decimal scales 0.0002 and 0.0001 and offsets 0 and 2.5. No additional out-of-range or nonpositive valid cells. Separate ASCII and binary NASA queries matched all 1,267,200 packed cells. The first 2013–14 test's 20 summaries reproduced exactly from copied snapshots. Ellipsoid and uniform weight alternatives changed individual means by at most 0.00000075 and 0.0000446 m⁻¹. [Mask controls](referee.txt) · [Rank controls](challenge.txt). Synthetic 4,096 masked injections recovered signed changes within 4 × 10⁻¹⁵ and all 4,096 injected maxima. Permuted mean rank 11.48 of 22.

Run sh replay.sh in a sibling clean checkout with ../raw and ../../env available. Python 3.12, NumPy 2.5.5, requests. Raw snapshots and request metadata in ../raw. Script gather.py retrieves any absent products. No external publication.
