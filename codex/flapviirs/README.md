# The VIIRS signal precedes March 8

Private study, 89–94°E and 39–37°S. **The regional optical signal was already unusually high in February 2014.** Suomi NPP VIIRS corroborates high light attenuation in all five previously examined Aqua windows. Extending backward shows three consecutive windows entirely before March 8 in which both light attenuation and estimated particulate organic carbon were the highest of 15 years. This chronology rules out March 8 as the beginning of the broad regional anomaly. Neither optical product identifies a cause or detects wreckage.

## Independent sensor, timing and tests

Average of valid area in [NASA Suomi NPP VIIRS](https://oceandata.sci.gsfc.nasa.gov/opendap/VIIRS/L3SMI/) 4 km mapped products. Each row has 15 same-DOY years, 2012–2026. The coverage columns are percentages. Date labels use the nominal 2014 calendar.

| Window | Kd_490 m⁻¹ | Kd rank | POC mg m⁻³ | POC rank | Kd / POC coverage |
|---|---:|---:|---:|---:|---:|
| Feb 2–9 | 0.05426 | 1 | 72.42 | 3 | 61.8 / 61.8 |
| Feb 10–17 | 0.05852 | 1 | 81.52 | 1 | 50.6 / 50.6 |
| Feb 18–25 | 0.05818 | 1 | 83.35 | 1 | 97.3 / 97.3 |
| Feb 26–Mar 5 | 0.05970 | 1 | 82.05 | 1 | 99.7 / 99.7 |
| Mar 6–13 | 0.06056 | 1 | 79.38 | 1 | 83.3 / 83.3 |
| Mar 14–21 | 0.06528 | 1 | 90.83 | 1 | 54.6 / 54.6 |
| Mar 22–29 | 0.06558 | 1 | 91.90 | 1 | 100.0 / 100.0 |
| Mar 30–Apr 6 | 0.06535 | 1 | 87.28 | 1 | 34.2 / 34.0 |
| Apr 7–14 | 0.06461 | 1 | 84.29 | 1 | 95.6 / 95.6 |
| Apr 15–22 | 0.06010 | 1 | 73.30 | 2 | 59.1 / 59.1 |
| Apr 23–30 | 0.06214 | 1 | 73.30 | 2 | 33.0 / 33.0 |

* February 10–April 14 encompasses eight consecutive composites. Both products beat all other 14 years individually in each interval, including after recomputing each pair's means on identical sampled locations. The three wholly earlier periods win 42 of 42 comparisons in each product, all retaining at least 25% shared area. No independence or significance is inferred from these counts. The February 2 Kd rank weakens to third for the pixel median, and 2021 wins on common support. January Kd ranks were 2, 2, 10, 4. A continuous precise onset cannot be assigned.
* Global time metadata for the February 26–March 5 product end March 6 at 02:59:58 UTC. The March 6–13 composite straddles the relevant date. Across 83.0% shared area, Kd moves from 0.06026 to 0.06059 and POC falls from 82.93 to 79.42. Against March 22–29 on 99.64% overlap Kd rises from 0.05970 to 0.06559 and POC rises from 82.05 to 91.92. Thus a later increase remains compatible with a signal already present. These are window averages, not a timestamped step. [Comparison checks](condition.txt).
* The five March 6–April 14 averages are 0.064275 m⁻¹ and 86.735 mg m⁻³, both first. Eight pre-window means through DOY 57 also rank first among 14 complete years. Restricting to unpatched R2022.0 or nonleap years preserves first place for both period means. The two sensors share ocean optics, geophysical conditions and NASA processing lineage. The two VIIRS products are derived from the same optical measurements. [All dates and ranks](ranks.csv) · [Mask comparisons](comparisons.csv) · [Processing and calendar checks](stress.csv).
* The simple mean rank has qualifications. The pre-window POC mean of pixel medians ranks second, as do the February 26 and March 6 POC medians. April 15–22 Kd barely exceeds its runner-up and ranks second on medians. On March 30–April 6 only 3.26% of the box has two or more daily observations. The broad February 26–March 5 coverage includes 78.0% with at least two days, rising to 94.8% on March 22–29.

## Daily corroboration

Of 120 nominal days in January–April, 99 have any valid area, 29 have at least 25%, and 10 have at least 50%. Two separate days with >90% coverage precede the relevant date. [February 19](https://oceandata.sci.gsfc.nasa.gov/opendap/VIIRS/L3SMI/2014/0219/) covered 90.94%, with Kd 0.05902 and POC 87.10. [March 5](https://oceandata.sci.gsfc.nasa.gov/opendap/VIIRS/L3SMI/2014/0305/) covered 96.94%, with Kd 0.05878 and POC 81.32. At >=25% shared support both exceeded all five and six available same-DOY rivals respectively. Those particular days were chosen after inspecting 2014 support and values. The daily files share measurements with the eight-day composites. [Daily series](daily.csv) · [Coverage cuts](periods.csv) · [Selected same-day controls](anchor.csv).

Only March 5 qualifies at 25% coverage during March 1–7 with global end before March 8. March 10 and 11 qualify in the following week. The March 8 file reaches just 24.76%. An exact date-specific contrast would be fragile. No causal, flow or location inference follows.

## Archive and verification

[Design](PLAN.md) · [Quality rules](QC.md) · [Daily addendum](EXTRA.md). [NASA file format](https://oceancolor.gsfc.nasa.gov/docs/format/Ocean_Data_Product_Users_Guide.pdf#page=9). [Main 690 product sources, timing, release and masks](products.csv), plus 56 additional historical daily controls. All 746 requested products retrieved. The NASA archive lists December only for 2011. The 2012 opening file is marked six days, excluded from the full-window ranks. Other eight-day files are full by metadata. Same DOY is one calendar day earlier from March in leap years. Nominal 2014 coverage is January 1 through April 30. Dates in source metadata are global ranges. Files span R2022.0 through .3, including patch versions. No claim of unchanged calibration between versions.

Apply source fill and packed range masks before decimal scaling. Main sample has 18 nonfill values outside source bounds, excluded. Exact spherical pixel area, no extrapolation over missing cells. Independent ASCII subset vs halo DODS reproduced 3,974,400 primary cells after filtering plus 322,560 anchor cells. Independent cosine and ellipsoidal weights, injected differences, missingness and shuffled ranks checked in [verification](verify.txt). Daily pixel means stacked by date are a sensitivity and differ slightly from native eight-day composites. All source links and hashes in ../raw/*.json. Fetch with fetch.py and anchors.py. Replay offline via sh replay.sh in a sibling clone beside ../raw using ../../env. No outreach or publication.
