# Can either radar clock feed the proposed 18:55 route?

**The Australian clock permits a link under a linear speed transition. The Boeing clock requires extra speed in this model.** A change of half a degree and a faster middle section also produces a Boeing example. Neither demonstrates a real flight path. No level example in the main grid reproduces all the 18:27 frequencies within 7 Hz under the approximate transient-free model.

The [clock comparison](../radarclock/README.md) identifies two possible starts for a 173.5 nautical mile leg ending at 18:22:12 UTC. The earlier 18:00:51 civil position is a secondary transcription. We advanced from there at 516 kt to each proposed start and continued on the same geodesic at the leg’s implied average ground speed. A third branch held 516 kt throughout. These speeds refer to surface travel. The final 285° radar vector is used only in the separate unshifted case.

## Connecting to the later route

Every path aims at 7.1558°N, 95.7581°E at 18:28:06 with track 296° and one of the eight [shifted-light route](../pressureearly/README.md) entry speeds of 456–475 kt at 12,276–12,279 m. Linear horizontal speed here is at aircraft height, setting its numerical initial value to the ground speed. The start point must be within 5 NM of 6.5770°N, 96.3423°E. The two cubic turns have equal duration and enclose a straight hold. Each must stay below 1.5°/s. We solve for the middle course and turn duration using position alone. We test level flight and a linear climb from 8,992 m ending at the entry height. The abrupt vertical rate change in the latter is a modeling limitation.

| Model | Speed at 18:22, kt | Integer-grid examples within radius | Enough distance | Turn and seven timings within two widths |
|---|---:|---:|---:|---:|
| B · Boeing clock | 498.48 | 32 | 0 | 0 |
| D · Australian clock | 510.71 | 48 | 24 | 13 |
| V · constant 516 | 516 | 32 | 32 | 16 |
| Unshifted proxy | 516 | 16 | 0 | 0 |

The examples share inputs and have no probability interpretation. A failed two-turn solve does not exclude other turns. A 0.001° sweep across 275–305° with allowance for nearest-grid error gives at least 49.648 NM of surface displacement for B but only 47.875 NM of horizontal speed budget. Even the unshifted case needs 49.09 NM versus 48.74 NM available. Adding a parabolic speed increment peaking at 20 kt restores eight unshifted examples. For B, a post hoc finer grid at 290.50° and 40 kt peak increment gives 4.13 NM initial offset, 0.56°/s maximum turn rate and 1.56 timing widths. No engine or wind model validates that maneuver or any altitude choice. The numeric continuity convention ignores a roughly 0.2% distinction between at-height and surface speed.

## Limits of the radio comparison

All 144 turn-limited main-grid examples across both radii and all increments lie within two [early timing widths](../early_check/REPORT.md). None meets a one-width requirement. The 71 level examples all miss the three 18:27 frequencies in a simplified Doppler calculation by about 10–29 Hz. These follow log-on, where oscillator transients can matter. Neither the transient nor climb Doppler has been fitted. The inherited pressure calculation of both 18:28 frequencies and the subsequent call stays within 7 Hz. The acquired 18:28 position is imposed. This cannot identify the source of the light or establish the aircraft’s route.

Run `sh replay.sh` with Python 3.12, NumPy, SciPy and pyproj. See [plan](PLAN.md), [results](results.txt) and [all cases](cases.csv). Copies of the earlier measurements and pressure route rows are frozen. Independent integration of the 144 cases agreed to 0.007 m and 0.00003 μs. An initial integration grid missed a short-turn precision check. Explicit turn subdivisions and a permanent short-turn regression address it. Radar inversion recovered 4,096 synthetic inputs and no mismatched placements. These controls validate numerical calculations only.
