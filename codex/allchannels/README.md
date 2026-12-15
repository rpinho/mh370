# Can a single offset fit the other satellite channels too?

**On 51 timing-only fits, a common −2 Hz shift left eight failures. A common −1.5 Hz shift passed every frequency check on all 51.** These values were tested using the observations themselves. Neither is a measured calibration correction.

This follows the [voice-only test](../twocalls/README.md), which applies the shift to two calls alone. Here we added the same offset to all modeled frequencies, including the four hourly readings, 00:11 and both final bursts. The lower limit on each route came from 19:41. The upper limit came from the late phone call. Removing both terminal bursts changed neither limit. The table concerns the three earlier course-and-speed fits at 17 positions under three wind reconstructions.

| Fit | Frequencies passing at −2 Hz | Common interval for all 51 routes, Hz | Routes also passing timing with a shift in that interval |
|---|---:|---:|---:|
| Least squares | 19 | −1.627 to −1.149 | 29 |
| Smallest worst timing miss | 43 | −1.914 to −1.335 | 51 |
| Joint frequency and timing | 0 | −1.250 to −1.174 | 46 |

The three intervals have no common intersection. Each corresponds to a different fitted history. They do not all need to describe the same event. These fits provide no estimate of the actual oscillator, aircraft motion or channel-dependent errors. A useful external check needs independent observations of the instrument with a known position and velocity. No new location evidence follows.

Run `sh replay.sh` with Python 3.12, NumPy, SciPy, PyProj, a C++17 compiler and the flight, timing and two-call tests beside this directory. The script checks 4,096 synthetic interval cases, calculates the terminal Doppler two ways, checks the original position at 00:11 and compares direct and interval-based acceptance on a 0.05 Hz grid. In [common.csv](common.csv), lb and ub identify active constraints, with indices 0 and 1 for voice extremes, 2–5 for hourly readings and 6–8 for the last three. [Plan](PLAN.md)
