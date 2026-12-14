# The last two signals allow very different heights

**Even after halving all the radio tolerances, the first burst is compatible with flight near 4 km or near 12 km under different assumptions about when power was lost.** The descent rates at the two instants cluster much more tightly in this model. The satellite data alone do not tell us which of these flights occurred, whether the light marked an aircraft, or where the aircraft entered the water.

| Time unpowered before first burst | Retained in spatial weather | First height, km | First true airspeed, kt |
|---|---:|---:|---:|
| 120 seconds | 93 of 94 | 10.67–11.95 | 291–386 |
| 240 seconds | 30 of 32 | 7.49–8.58 | 349–380 |
| 360 seconds | 20 of 20 | 3.98–4.81 | 337–344 |

These examples use four [FL380 routes](../pressureheight/README.md) heading for the modeled 37.75°S crossing with weather-adjusted origins. Each follows its prescribed cruise through the assumed cutoff. There is no retargeting. All 143 retained examples descend at 21.5–25.3 m/s at 00:19:29.416 UTC and 74.9–78.8 m/s at 00:19:37.443. Only the eight seconds between those observations are directly sampled at the end. The earlier onset of descent is imposed. The apparent separation of heights reflects the three assumed cutoff times. It supplies no minimum or maximum height in general.

## Checks and limitations

We use the [two timing conventions and load screens](../finalheight/REPORT.md) with corrected delays of 18,400 and 18,380 μs against scales of 63 and 43 μs, or 18,422 and 18,387 μs against 94 and 30 μs. We screen both individual delays and the weighted residual of the pair. The two models share the same observations. The Doppler targets are 182 and −2 Hz with a 13 Hz screen and an assumed −38 Hz correction. Halving the tolerances applies to all three types of residual. With no measured oscillator history, vertical rates depend on the assumed correction.

We scanned [46,896 cases](counts.csv) using a weather column at the nominal endpoint. Of these, 22,602 passed the flight limits, 19,166 also passed both timing conventions, and [956 passed Doppler](cases.csv). A common −10 or +10 Hz change to calculated Doppler gave 876 or 1,019 total passes. This grid searches for examples. The counts are not probabilities.

The model prescribes a wings-level, zero-thrust descent with a 12-second transition followed by a steady air path angle, quadratic steepening and then a linear increase in angle between the messages. The model imposes the motion used to match the radio data. Lift, speed and load limits constrain those choices. It does not model the sequence of engine failures, stall dynamics, later recovery or impact. The [fuel discrepancies](../pressurefuel/README.md) and [early timing fragility](../pressureearly/README.md) remain. These are terminal consistency checks only.

As a separate check, adaptive integration with varying weather verified all [24 selected examples](checks.csv) at the original tolerances. At the same 120-second cutoff and R1 true-airspeed cruise, first heights of 9,388 and 11,952 m both pass. We reran all 146 cases passing the half-tolerance screen with this integrator. [Three missed the tighter threshold](narrow.csv). Others outside that shortlist might also pass after recomputation. The largest integrated energy discrepancy over these checks was below 0.008 m of equivalent height. Both methods share weather data, satellite ephemeris and drag law.

Run `sh replay.sh` here in the private MH370 bundle. The 4,096 synthetic Doppler inversions recovered sink within 0.000001 m/s and no mismatched pair passed. A preliminary trial followed physically failed trajectories into numerical overflow. The repaired solver freezes those states permanently upon failure, raises floating point exceptions and checks finiteness. In `all.npz`, use only rows with kin equal to 1 for numerical interpretation. The row order follows counts.csv and each column represents a tested angle triple. Raw quantities use SI units except longitude, latitude and angles in degrees, airspeeds in knots, delays in microseconds and frequency in Hz.
