# A check against the reported light west of Sumatra

**At 18:55:37 UTC, the closest of 153 previously fitted routes passed about 4.1 km from an estimated aircraft position.** The closest route in the timing-only worst-error family passed 40.5 km away. These differences show how strongly the result depends on the flight assumptions. The light is unidentified and could have other origins.

A [December report](https://mh370map.com/news/mh370-satellite-light-1855-sumatra) describes a light at 5.3686°N, 94.1292°E and an estimated aircraft position at 5.3539°N, 94.2124°E if it was at 38,000 ft. The latter point is 9.36 km from the former. Our routes assume 10,700 m, so we scaled this short geodesic displacement by the height ratio. That gives a rough reference point at 5.35502°N, 94.20606°E. We have not validated the light identity, satellite viewing geometry, assumed altitude or precise observation time. The number of decimal places is for reproducing the calculation.

| Model family | Nearest to 10,700 m estimate | Nearest to 38,000 ft estimate | Nearest to sea-level light |
|---|---:|---:|---:|
| Worst timing error | 40.50 km | 40.00 km | 47.01 km |
| Least squares | 18.68 km | 18.08 km | 26.40 km |
| Timing and frequency jointly | 4.06 km | 3.37 km | 11.76 km |

The closest member can change between columns. Allowing ±120 seconds reduces the smallest distance across all routes to 1.51 km. No evidence for shifting the actual timestamp by that much is implied. The [prior routes](../uniformfit/README.md) were optimized on satellite communications, including common geographical assumptions. Some failed earlier criteria. We kept all three families intact. A later fit through a specified point cannot independently verify it.

Run `sh replay.sh` with Python 3.12, NumPy, SciPy and PyProj, with the earlierarc, longwidth, uniformfit and dynamics folders alongside. Independent integration differs by less than one millimetre at the target time. That is numerical agreement only. The tests include 4,096 synthetic geodesic displacements, timed offsets and scrambled pairs. [Frozen plan](PLAN.md) · [Input hashes](frozen.txt) · [Distances for all routes](light.csv)
