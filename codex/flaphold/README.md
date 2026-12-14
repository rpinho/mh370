# Waves improve some broad headings but do not validate a 120 km origin ranking

Private, 13 December 2026. We tested whether estimated waves make drifting objects reliable enough to tell two proposed MH370 origin areas apart. On 16 previously untested drifters with 90-day observations and complete predictions for the 119.87 km test, the current-plus-wave model chose the known start over a displaced rival **50%** of the time. Current alone and current plus 1.2% wind each scored 62.5%. Neither their apparent advantage nor the earlier January 2015 wave advantage establishes an origin. The predeclared calibration requirements failed. No mission or aircraft contact is inferred.

## Scorecard

On the five withheld start dates, 40 new eligible undrogued IDs entered before checking outcomes. Of those, 36 had observed endpoints at 30 days and 25 at 90 days. Restricting to common valid model finishes gave 34 and 19 respectively. Primary launch cohorts were 15 on 19 March, 9 on 19 June, 11 on 19 September, 2 on 19 December 2014, and 3 on 19 March 2015. The 90-day intervals do not overlap in duration. Two touch at a single date. No parameters were learned from these starts.

| 90-day diagnostic on 19 IDs | Current | +1.2% wind | +Stokes waves |
|---|---:|---:|---:|
| Median endpoint error | 719 km | 629 km | 600 km |
| Within 120 km | 0 | 2 | 0 |
| Median absolute bearing error | 21.3° | 9.0° | 8.3° |
| Smaller bearing error than 90° | 17 | 18 | 17 |

The tempting 29 km difference in marginal medians obscures the paired result. Waves beat wind on **9 of 19** buoys. Median within-buoy gain was **−9 km**, with 95% paired ID bootstrap interval −47 to +40 km. The sign favored waves on just two of five release dates. Whole-date resampling gave −53 to +29 km. Omitting one release date at a time gives −23 to +6 km. The current-only comparison is more favorable, with 13 wins and median gain 195 km but an ID bootstrap interval of −23 to +410 km. Bearing improves by 4.82° against current only (ID interval 1.16–15.14°) and worsens by 0.14° against wind (−1.51 to +1.36°). At 30 days median errors were 348, 243 and 266 km respectively. The paired gain against wind was +14 km (−31 to +37). Measurement and model uncertainty are not included in these resampling summaries.

For each launch we placed a hypothetical alternative that many kilometres away along the actual WGS84 initial bearing between the named points, and another in the opposite direction. We scored which simulated endpoint was closer to the observed drifter, averaging the two choices equally per ID. The test samples displaced starts around the **buoys**, not launches at the crash hypotheses. It assesses conditional discrimination at their spacing and orientation. The no-motion comparator reflects how separated alternatives can succeed even without a useful drift forecast. Neither binomial significance nor a universal null of 50% is assumed.

| 90-day separation and direction | Common IDs | Current | Wind | Waves | No motion |
|---|---:|---:|---:|---:|---:|
| C5–C6, 0.82 km | 19 | 52.6% | 52.6% | 52.6% | 50.0% |
| C5–C8, 28.94 km | 19 | 68.4% | 50.0% | 55.3% | 50.0% |
| C5–C7, 126.50 km | 18 | 69.4% | 61.1% | 50.0% | 50.0% |
| A–SE, 119.87 km | 16 | 62.5% | 62.5% | 50.0% | 53.1% |
| C5–C4, 683.58 km | 16 | 62.5% | 68.8% | 68.8% | 56.3% |

At A–SE the wave gain versus wind was −12.5 percentage points (paired bootstrap −25 to 0). Giving each unavailable comparison pair either no credit or full credit spans 20–80% for waves. The directional rates were 56.25% and 43.75%. Three-hour integration retains 50% and the 90-day paired gain versus wind stays negative. At 30 days A–SE scores were 64.1%, 67.2% and 68.8% on 32 IDs. The favorable short-horizon comparison did not persist. Failures of the minimum sample size, paired, seasonal and rank rules in PLAN.md all remain. These results do not prove models are equivalent.

## What weakens the result

* Earlier comparison sets were excluded by ID. Some excluded sets had to survive a 90-day endpoint or pass a geographic gate, so this can select short remaining lifetimes for the new sample. The 60 earlier IDs had 54 observed endpoints and 51 common 90-day predictions. In those 51 waves beat wind 22 times. Choosing one date by hash instead of first occurrence leaves 15 complete new IDs and a −20 km paired gain. The stricter historical overlap check has 15 complete IDs, changes the gain to +29 km but the interval includes zero. Earlier tests include the previous January 1 cohort. Raw snapshot presence is a different standard. See prior.csv and extra.csv.
* The broad held-out cohort has only one start in 80–105°E and 42–28°S, and that instrument lacked both follow-up observations. A supplementary continuous six-hour search of the entire rectangle found 27 first undrogued entries. All overlap at least one earlier ID list or broad cohort. The closest start was still 143 km from A, SE, C5 or C7. At 7 days the three medians were 85.6, 69.8, 69.3 km, with waves beating wind 12/25. At 30 days they were 207.3, 178.13, 178.13 km with 13/24. The two latter medians differ by only 0.25 m, despite different middle order statistics. The A–SE forced-choice result for waves declined from 90% at 7 days to 68.75% at 30 days. These overlapping observations are context only.
* In a later wider 35–117°E, 46°S to equator comparison, 16 additional disjoint IDs entered, with only 4 common 90-day endpoints. Two favored waves over wind. Across all earlier and new IDs, 17 actual same-date start pairs had separation 30–250 km. Seven pairs with 11 distinct buoys in three launch windows retained both 90-day endpoints. Correct pairing by lower total distance scored 2/7 current, 4/7 wind, 2/7 wave, 4/7 no motion. At 30 days scores were 10, 14, 14 and 13 of 15. No exclusively strict new pairs in this bin remained at 90 days. This test shares IDs. The sole nominal pair below 30 km was actually coincident in the data. Two different NOAA IDs and WMO codes had identical reported coordinates on 13 dates. They were outside the primary cohort. Removing one leaves the 30–250 km results unchanged. Do not infer the reason.
* No flaperon-equivalence, human detection, beach transport or debris survival is estimated. Uniform buoy leeway, wave response and currents may be correlated. Currents are subsampled, the wet mask is coarse, and some measurements may influence reanalyses. No skill estimate at a 508-day recovery interval follows. The next informative test would use separately tracked objects with measured windage and immersion in the southern Indian Ocean, no overlap with calibration tracks and sufficient simultaneous origins near candidate separations.

## Verification

See METHODS.md, reliability.csv, gain.csv, cases.csv, rank.csv, region.csv and pairs.csv. Run `sh replay.sh` with PY pointing to a Python 3.12 environment containing requirements.txt and a C compiler on PATH. Offline only. Fresh clone ea455a9 regenerated all numerical files with no differences. The [NOAA Global Drifter Program](https://doi.org/10.25921/7ntx-z961), [BRAN2023](https://doi.org/10.25914/2wxj-vt48), [NCEP](https://psl.noaa.gov/data/gridded/data.ncep.reanalysis.html) and [ARCO ERA5](https://github.com/google-research/arco-era5) sources are documented in METHODS.md.
