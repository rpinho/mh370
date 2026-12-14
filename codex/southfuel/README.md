# Fuel stress test for the 37.75°S crossing

Both calculations put every tested route short of the assumed 00:17:29 UTC power loss, even with 3% lower fuel flow. A 6% reduction lets seven of eight routes reach that time in both calculations. That sensitivity prevents an exclusion. The 6% case was added after the planned 3% test to expose a counterexample. Neither adjustment has a measured probability.

| Estimated initial shortfall, kg | Smooth fit | Local table interpolation |
|---|---:|---:|
| Power loss 120 s before last radio time | 1,671–2,116 | 1,762–2,368 |
| As above with 3% less burn | 553–984 | 606–1,190 |
| Full powered cruise through 00:19:29 | 1,879–2,333 | 1,979–2,588 |

The [eight routes](../lightcall/README.md) start at 18:28:06 UTC, turn toward the hypothetical aircraft position, then follow a geodesic. Two turn shapes, two weather fields and two speed laws share the same destination and assumptions. The initial 33,524 kg of usable fuel is [an estimate](../fuelrange/REPORT.md). Flight at a constant geometric 11,582 m corresponds to pressure levels FL359–368. Standard-temperature equivalent speeds span 440–482 kt inside both bounding rows of the shared Boeing table. Peak Mach stays under 0.840. This leaves uncertainty between table entries, especially where drag rises abruptly. The smooth fit has flow errors from −5.75% to +3.49% at the 22 tabulated points. The local method recovers each knot exactly by construction. The same table supports both methods, so their agreement supplies no independent measurement.

Both estimates integrate backward from zero usable fuel, using modeled winds, temperature, pressure and turning forces. No independent observation verifies the start, altitude, airspeed, burn calibration, light identity or power-loss time. The earlier cutoff truncates a cruise path without computing its final unpowered motion. Descent, altitude changes, engine sequencing, and a different weather history could alter the result. This is a sensitivity check, with no inference of wreckage or a search location.

Run `sh replay.sh` with Python 3.12, NumPy, SciPy and pyproj in the adjacent MH370 bundle. [Baseline](scores.csv) and [alternative](alternative.csv) columns report signed remaining initial fuel in kg, with negative values for deficits. Time is seconds from 19:00 UTC. The two-second integration agrees with ten-second results within 0.17 kg. Controls include 4,096 synthetic pressure inversions across the tropopause, shuffled rejects and separate mass, wind and speed checks. The uncorrected tropospheric formula fails above the tropopause and is explicitly tested.
