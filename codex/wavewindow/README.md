# Rougher seas at the proposed start than at pickup

**Both wave models put significant wave height above 4 m at the hypothetical launch and below 3 m at pickup.** No verified handling limit for the equipment aboard Armada 86 05 was found. We do not know if the vessel launched or recovered a vehicle at these times. Nothing in these data identifies wreckage.

We tested the [hypothetical itinerary](../mission_reality/README.md) for A and 12062. On 10 December 2026 at 21:30 UTC, NOAA gives 4.28 m and ECMWF 4.43 m. Both are at the 94th percentile of the heights along the logged track since 6 December. On 13 December at 14:30 they give 2.93 m and 2.78 m. The maximum over the two endpoints ranks 197th lowest out of 239 overlapping pairs 65 hours apart in both reconstructions.

| UTC window | NOAA along ship track, m | ECMWF along ship track, m | Both products including 10 km offsets, m |
|---|---:|---:|---:|
| 10 Dec 20:12:30–22:00 | 4.21–4.46 | 4.37–4.61 | 4.20–4.62 |
| 13 Dec 14:30–15:00 | 2.93–2.93 | 2.78–2.79 | 2.76–2.94 |

We sampled a straight interpolation of ship fixes and points 10 km away on eight compass bearings every 30 seconds. These test a few plausible displacements. They do not bound all paths or resolve individual waves. If one imposed a 4 m limit at both ends, the start fails. If the limit were 5 m it passes. Both values are hypothetical. A [2021 description of the fleet design](https://www.marinelink.com/amp/news/autonomy-inside-building-ocean-infinitys-485302) mentions submerged handling intended for rougher conditions. It supplies no operational threshold for this vessel. A [10 December public interpretation](https://mh370map.com/news/mh370-search-ship-waits-out-heavy-seas) also described rough conditions based on AIS and Open-Meteo. It shares inputs and was not an operator statement.

## What could undermine the comparison

The median difference between the products was 0.27 m and the largest was 0.56 m. They disagreed about a 3 m threshold at 101 of 369 fixes and about 4 m at three. Over six-hour windows the lowest means were 2.24 and 2.38 m on 12 December and the highest were 4.76 and 5.02 m on 10 December. The largest one-hour changes were 0.18 and 0.25 m. Choosing the nearest sample instead of interpolating shifted some heights by up to 0.28 and 0.14 m.

The vessel moved at an average of at most 1 knot over 167 of the 368 half-hour displacements. Spearman correlations between displacement speed and interpolated height were −0.111 and +0.018. Of 368 circular time shifts, including zero, 248 and 316 gave at least as large an absolute association. These shifts are dependent and descriptive. Low speed alone cannot tell us whether this ship was waiting, handling equipment or doing something else. A handling log with UTC times and the actual onboard sea-state limit would directly test this scenario.

## Reproduction

Run `sh replay.sh` in a working copy with Python 3.12, NumPy 2.5.5, SciPy 1.18.1 and PyProj 3.8.0. The included wave subsets and positions allow offline replay. Two interpolators agree within 0.00000001 on the sampled values. The runs include 4,096 planted gradient and speed checks and 4,096 paired-window controls, including shuffled and shifted inputs. The [window output](windows.csv) and [track](track.csv) use heights in metres, period fields in seconds and half-hour displacement speeds in knots.

Positions are a subset of [MH370-CAPTION](https://github.com/trise5631/trise5631.github.io/blob/7c758d970676c4f58b568a1a6fe360735f27c5cc/tracking.js) through 16:00 UTC, December 13. [Optional extraction](positions.py) expects the original private work layout. The [source manifest](sources.csv) lists the exact data URLs, ranges and hashes of 130 responses totaling 60,101,745 bytes. The global NOAA GFS Wave 0.25° product uses analysis and 3 h forecast fields from six-hour cycles, with a 6 h forecast at 18:00 UTC on December 13 supporting the last hour. ECMWF WAM 0.25° through [Open-Meteo](https://open-meteo.com/en/docs/marine-weather-api) was sampled on a 0.5° grid. Its hourly series does not give individual model run identifiers. Both are modeled, may share observations and are unsuitable for inferring exact conditions on deck. The NOAA peak variable uses PERPW and ECMWF wave_peak_period. Peak-period fields are retained for inspection and do not enter the height test.

Optional online acquisition uses acquire.py and extract.py, ecCodes 2.50.1, and an empty sibling raw folder. Keep the original manifest because forecasts may change. The extraction checks exact cell index and value at three points per field. The API reports some longitudes shifted by about four millionths of a degree and the check also requires agreement within one metre. [Original plan](PLAN.md) · [Sensitivity plan](STRESS.md)
