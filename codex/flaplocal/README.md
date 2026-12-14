# Local buoy check of 15-day drift

Private analysis. Nine undrogued historical drifters started within 50 km of FD0078 during the years covered by BRAN2023. With the prespecified 1.2% downwind term, BRAN2023 has the smaller 15-day position error on six of nine buoys and four of five start years. The paired median advantage is 44.72 km. **Excluding two runs containing 12-hour HYCOM intervals cuts that advantage to 3.21 km. Omitting the wind term reverses the paired winner.** Neither model can be selected for March 2014 on these data.

| Comparison with HYCOM at 1.2% downwind | Pairs | HYCOM median km | BRAN median km | Fixed median km | BRAN wins | BRAN year wins |
|---|---:|---:|---:|---:|---:|---:|
| BRAN2023 | 9 | 129.31 | 82.56 | 138.04 | 6 | 4/5 |
| BRAN2023, HYCOM intervals ≤6 h | 7 | 108.79 | 82.56 | 166.19 | 4 | 4/5 |
| BRAN2020 on the same nine | 9 | 129.31 | 120.91 | 138.04 | 6 | 2/5 |
| BRAN2020 before 2010 | 17 | 86.57 | 86.15 | 133.42 | 8 | 6/11 |
| BRAN2020 all years | 26 | 95.32 | 100.44 | 135.73 | 14 | 8/16 |
| BRAN2020 all years, HYCOM intervals ≤6 h | 23 | 86.57 | 98.79 | 138.04 | 11 | 7/15 |

Medians are per-model endpoint errors. A paired difference uses the same buoy and wind, so the median of paired differences can differ in sign from the difference of marginal medians. BRAN2023 predicts better than fixed positions on seven buoys, HYCOM on five. Among recent starts both February–April starts were in 2012. The only March one, ID 60362, had 391.85 km HYCOM error, 199.57 km BRAN2023 and 87.59 km fixed. None of the 26 begins in 2014.

## Limits and controls

* At zero wind, BRAN2023 wins four of nine and one of five years. At 3% it wins all seven comparable cases, yet the stationary median is smaller than either moving model's. HYCOM exits the retrieved grid for IDs 60349 and 39288 at about hour 289 and 334 at 3% only. Both are retained in [model-specific outputs](predictions.csv) with missing final coordinates. Pairwise 3% summaries exclude them for both BRAN versions. No extrapolation.
* [Paired sign flips](summary.csv) on the magnitude of the sum of signed HYCOM-minus-BRAN errors give 0.10547 for the nine primary pairs. Using one within-year median per start year gives 0.3125. The year-level median difference is 9.11 km. All signs are enumerated, including equality. These are descriptive symmetry checks. Spatial clustering, shared weather and possible shared assimilated observations limit exchangeability.
* [Shuffling](shuffle.csv) 8,192 times reassigns whole observed 15-day geodesic displacements among starts. Median BRAN2023 endpoint error as low as observed occurred eight times. Yet the median number of BRAN2023 wins under that same shuffle was **six of nine**, equal to the observed count. Predicting buoy motion and choosing between models are different tests. The shuffle mixes seasons and years and does not calibrate statistical significance.
* Drogue status uses archived loss dates. Buoy exposure and wind response vary. Satellite assimilation, differences in modeled depth and temporal averaging, unmodeled waves, interpolation and brief sampling gaps all remain potential sources of mismatch. A buoy cannot calibrate a particular aircraft part without additional field data.

## Data and replay

[Plan](PLAN.md), [availability](AVAILABILITY.md), [methods](METHOD.md), [cohort](cohort.csv), [time and grid coverage](coverage.csv), [year summaries](years.csv). The frozen cohort is the replay input. It contains each start, drogue loss, exact endpoint at +360 hours and upstream filename. [NOAA GDP](https://doi.org/10.25921/7ntx-z961) extraction was already completed prior to this task. The extraction script and its input hashes are retained for provenance and are not executed here. The closest recorded fix rule conditions on proximity.

The 237 cached inputs and 150 [file-level metadata records](metadata.csv) are hash-checked. Model sources are [HYCOM GOFS 3.1 expt_53.X](https://www.hycom.org/dataserver/gofs-3pt1/reanalysis), [NCEP/NCAR R1](https://psl.noaa.gov/data/gridded/data.ncep.reanalysis.html), [BRAN2020](https://doi.org/10.5194/essd-13-5663-2021) and [BRAN2023](https://doi.org/10.25914/2wxj-vt48) from Bluelink, supported by Defence, Bureau of Meteorology and CSIRO, adapted via subsets and interpolation. Exact requests are in axes.csv, hycom.csv, ocean.csv and wind.csv. HYCOM uses 0 m and 0.001 m/s per packed unit. BRAN uses 2.5 m, 0.0003051851 m/s per unit and daily noontime grid stamps. Six-hourly NCEP 10 m winds are already in m/s. Time origins verified for each source, respectively 2000, 1979 and 1800. All retained model windows bracket the endpoints. ID 36163 crosses December 2006 into January 2007 with 120 HYCOM samples, 61 winds and 17 BRAN2020 noons. BRAN2023 is unavailable for 17 starts before 2010. The 9 or 12 hour HYCOM intervals affect IDs 34356, 60362 and 71031. Remaining intervals are 3 or 6 hours.

Run `sh replay.sh` in a fresh sibling clone under work/flaplocal. Offline replay requires ../raw, ../meta, a C compiler and the workspace Python environment at ../../env. Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1 and pyproj 3.8.0. RK4 with one-hour steps over linearly interpolated velocities uses WGS84 radii. Refining to 30 minutes shifts every comparable endpoint by less than 37 m and changes zero paired winners. An independent DOP853 integration uses fractional array indices and local geodesic scale estimates. Its 61 primary endpoints agree within 35 m. Tests include 4,096 injected uniform currents and winds, no motion and off-grid cases, malformed binary and time brackets, and direct sign enumeration for small populations. No external publication.
