# Can nearby drifter motion predict island approaches?

Private NOAA GDP checkpoint, 2026-12-14 UTC. Forecast design frozen in da41412. Scope is mainland Réunion and Mauritius, UTC 8 March 2014 through 29 July 2015, drifters in 54–59 E 23–18 S. The comparison uses archived, interpolated estimates for hindcasting. There is no independent unsmoothed truth.

**Position persistence survives a six-hour gap. Cross-shore forecasts deteriorate sharply close to land.** Average position error in km, with each drifter weighted equally within drogue and starting-distance bin, is below. Recent uses the velocity from −6 to 0 hours. Gap uses −12 to −6 hours. Both extrapolate from the known position at 0, never using intermediate velocity estimates. Stationary holds that position.

| Horizon | Stationary | Recent | Gap | IDs beating stationary, recent / gap |
| --- | ---: | ---: | ---: | --- |
| 3 h | 4.77 | 1.65 | 2.31 | 5 / 5 |
| 6 h | 9.42 | 3.36 | 4.62 | 5 / 5 |
| 12 h | 18.57 | 7.24 | 10.26 | 5 / 5 |
| 24 h | 35.90 | 18.63 | 23.68 | 5 / 4 |

These are the **five undrogued Argos drifters starting within 50 km**, 561 overlapping hourly origins. Four visited Réunion and two visited Mauritius, with 133651 counted only once across islands. A single drogued drifter, 41339, contributes the other 69 nearshore windows. Its errors at 6 hours are 3.60, 2.36 and 3.14 km, and at 24 hours are 12.36, 14.09 and 16.37 km. This is insufficient to infer a drogue effect. There were no nearshore GPS cases.

| Undrogued ID | Starts <50 km | 6 h stationary | 6 h recent | 6 h gap | 24 h stationary | 24 h recent | 24 h gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 101580 | 45 | 11.16 | 3.87 | 4.57 | 41.83 | 14.77 | 15.53 |
| 101664 | 88 | 6.25 | 2.71 | 4.32 | 21.95 | 18.59 | 23.66 |
| 109286 | 80 | 8.54 | 3.11 | 3.64 | 35.00 | 15.48 | 19.68 |
| 109538 | 37 | 12.75 | 3.32 | 6.12 | 49.11 | 28.47 | 40.77 |
| 133651 | 311 | 8.41 | 3.77 | 4.47 | 31.63 | 15.82 | 18.75 |

| Undrogued starting distance | IDs | 6 h stationary / recent / gap | 24 h stationary / recent / gap |
| --- | ---: | --- | --- |
| <25 km | 3 | 9.17 / 4.53 / 6.42 | 35.90 / 29.44 / 35.73 |
| 25–50 km | 5 | 9.60 / 3.17 / 4.36 | 35.93 / 17.02 / 21.94 |
| 50–150 km | 9 | 6.87 / 3.20 / 4.05 | 25.71 / 13.82 / 15.68 |
| ≥150 km | 10 | 7.31 / 2.98 / 3.70 | 28.17 / 13.52 / 15.61 |

## What breaks

Starting within 25 km, only three undrogued IDs supply 38, 4 and 62 origins respectively. Their equal-weight mean 12 h position errors are 18.37 / 11.28 / 14.84 km. Absolute error in signed distance from that same island is 10.60 / 8.72 / 12.30 km. Gap makes this shore-distance error worse on all three IDs and all six UTC phase subsets. However, taking only five nonoverlapping histories reverses the comparison to 13.38 / 7.15 / 9.72 km. Even the 24 h gap position skill changes sign under origin rather than ID weighting. No robust prediction of landfall follows.

As a second definition, project motion onto the fixed outward normal from the nearest mainland point at the forecast start. At <25 km and 12 h, the cross-shore absolute errors are 8.17 / 8.76 / 12.34 km. Signed recent and gap biases are −7.20 and −10.27 km (too far shoreward), with correct signs only 53% and 43%. Geometry, an island wake, velocity changes and selecting only drifters that continued to transmit can all contribute. Predictions are unclipped and can cross land. Neither the coordinates nor coast geometry verify beaching. The coast test computes signed endpoint distance, rather than testing the full forecast path for intersection.

## Is interpolation enough?

The evidence argues against simple short interpolation accounting for the full 6 h signal. The decomposition into physical and smoothing effects remains unidentified.

* Replacing hourly estimates with NOAA six-hour kriging at 94 matched nearshore undrogued origins gives 6 h errors of 9.58 / 3.63 / 4.82 km, close to hourly estimates at those same origins (9.55 / 3.53 / 4.73). Both products can use observations from either side of a reported time. They share source information.
* Using 21 nonoverlapping 37-sample histories gives 9.74 / 2.74 / 4.68 km. The 6 h gap gain spans 4.34–5.52 km when any ID is omitted, and 4.68–4.94 km by UTC phase. These are sensitivity ranges, not confidence intervals. Hourly rows and even separated windows on the same drift are dependent. There are five distinct IDs, possibly affected by common weather. No claim of a population effect.
* Shifting the gap velocity sequence cyclically within each ID 4,096 times raises 6 h error from 4.62 to 7.80 km. One ID improves after shifting. Shared background motion accounts for some predictive power. With a 12 h gap all five IDs still improve, averaging 5.83 km error. With a 24 h gap four improve (7.28 km mean). At a 42 h gap one improves (9.72 km). This extended lag sweep is exploratory. In the <25 km subgroup the 18 h gap already loses to stationary.
* For 506 offshore GPS origins on two undrogued drifters with reported gap equal to zero at every third hour, 6 h errors are 8.66 / 3.12 / 4.10 km. Zero flags do not prove the absence of smoothing. We do not convert the reported Argos gap variable into fix times.
* [Elipot et al. 2016, §5.2](https://doi.org/10.1002/2016JC011716) describes a local fit to four nearby Argos positions, and exclusion of intervals over 12 h in that study. This does not bound the total fitting window by 12 h. The exact v2.01.1 filter and original irregular measurements were not reconstructed here.
* In 16,384 synthetic trajectories per condition, smoothing uncorrelated displacement increments by linear interpolation between random-phase knots spaced 1, 3, 6 or 12 h leaves 6 h gap errors at least 1.31 times stationary, versus 0.49 observed. An exploratory ordinary four-fix local line proxy (8,192 cases each), spanning 1–12 h observation cadences, gives gap ratios ≥0.85. These are deliberately specific nulls. No significance test follows.
* Counterexample: a 36 h knot cadence yields a gap ratio of 0.48 with no underlying velocity memory. Pure 36 h lines predict more than half of trajectories within 100 m of a straight 18 h chord, versus zero of 561 observed. But allowing noise or stronger noncausal averaging can mimic several summaries. An illustrative 72 h moving-average filter plus coordinate noise yields 6 h errors 9.43 / 3.23 / 5.10 km and 3.37 km mean maximum chord deviation versus 3.29 km observed. These broad filters are stress cases calibrated to the sample, not demonstrated NOAA processing. An independent test needs irregular, timestamped raw locations and a strictly past-only estimator.

## Reproduction

Run from this folder with the same offline cache.

    git clone -q . ../check
    cd ../check
    ./replay.sh
    git status --porcelain

Raw arrays remain in ../../flapcoastref/src/raw. manifest.csv pins the 100 primary files (including headers and GSHHG). No prior forecast scores enter the computation. NOAA credits [Elipot et al., hourly GDP](https://doi.org/10.25921/x46c-3620) and [Lumpkin and Centurioni, six-hourly GDP](https://doi.org/10.25921/7ntx-z961). Main islands from [GSHHG full resolution v2.3.7](https://ftp.soest.hawaii.edu/gshhg/), centered equidistant distances. Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1, pyproj 3.8.0, Shapely 2.2.0, numcodecs 0.16.5.

The cached Zarr chunks include the 14 in-box drifters verified in the prior data inventory. Their 10,681 starts yield 10,679 complete records over 13 IDs. Drifter 101702 loses both starts to missing data. Origins require all 37 consecutive same-status hourly points within the date window, even for shorter horizons. Future positions may leave the box. This common-support filter selects survivors. A six-hour-product run also requires seven uninterrupted six-hour points and a valid six-hour origin. WGS84 geodesic initial bearing is held for projection from the origin. An independent local tangent-plane calculation differs by <0.10 km at worst near shore over all horizons. Injected persistent tracks recovered bearings and positions to <0.3% of displacement over 4,096 tests. Another 4,096 artificial timestamp and drogue changes test exclusion.

scores.csv holds all starts and errors. aggregate.csv and by_id.csv provide equal-ID and individual metrics by distance, drogue, horizon, test and phase. Skill is stationary error minus forecast error. The coast columns refer to endpoint signed-distance errors on the starting island, bias positive offshore. normal.csv gives fixed-normal alternatives. lag.csv, null.csv, fourfix.csv and roughness.csv contain lag and smoothing controls. No trajectory or location claims transferred outside this dataset.
