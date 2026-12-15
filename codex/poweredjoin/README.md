# Can a single-engine descent connect to both final satellite signals?

**Yes, in this model.** After one minute with one engine, two minutes without thrust and a deliberately chosen descent, 39 examples matched both final satellite messages even at half the original tolerances. The examples span 9.41–11.15 km altitude at the first message and 9.02–10.77 km eight seconds later. This demonstrates the limits of using the messages alone to infer altitude. It does not establish that the aircraft flew any of these paths.

All six [single-engine cases](../singlefuel/README.md) that fit the nominal thrust proxy and a fuel adjustment up to 250 kg reduce to **two distinct states**. They share the R1 weather, lose the first engine 180 seconds before the first final burst and use substantial initial deceleration. Neither case passed the earlier 150 kg limit. The assumed initial fuel, flow, thrust ceiling, outage times, cruise route and preceding light sighting remain unconfirmed. The [00:11 test](../singleradio/README.md) is separate.

## Transition and results

At 00:17:29.416 UTC both [modeled aircraft states](loss.csv) are at 11,445 m, descending at 10.30 m/s. Position and all components of velocity carry over to the zero-thrust calculation. Cubic Hermite interpolation starts at the incoming air path angle and angular rate and transitions to the selected descent angle over 12 seconds. The powered segment uses finite differences in one-second steps to estimate angular rate. A horizontal acceleration change is possible when thrust vanishes. Subsequent angle changes follow the [prior grid and radio screens](../terminalpressure/README.md). There is no horizontal retargeting.

| Transition | Tested | All screens | Halved radio tolerances | −10 Hz | +10 Hz |
|---|---:|---:|---:|---:|---:|
| 12 seconds | 7,816 | 255 | 39 | 249 | 259 |
| 6 seconds | 7,816 | 260 | 33 | 246 | 256 |
| 24 seconds | 7,816 | 241 | 49 | 241 | 250 |

The two right columns change the common predicted frequency by the stated amount at the original tolerances. Both timing conventions accepted every trajectory that passed the flight screens. The frequency and flight constraints did the filtering. The examples prescribe air path angle, including a sharp change between bursts. Counts do not estimate how likely any maneuver is. No pilot inputs, automatic flight response, later recovery or water contact are inferred.

## Verification

[Grid counts](stats.csv) · [Cases passing at the base frequency](cases.csv) · [Adaptive checks](verified.csv) · [Plan](PLAN.md). The primary subset of verified.csv has tau 12, tight 1 and passed 1. At 00:19:37.443 UTC x1 and y1 give longitude and latitude in degrees, h1 geometric metres, east1 and north1 ground velocity in m/s, sink1 positive downward m/s, g1 downward air path angle in radians and dg1 radians per second.

The first pass uses a midpoint scheme with spatial weather. The independent adaptive integration uses a different weather interpolator and verifies 73 selected examples including all 39 primary tight matches. All 73 passed the original screen. Maximum energy discrepancy was less than 0.008 m of equivalent height. Both integrations share the drag and satellite assumptions. A separate cubic Hermite implementation matched 4,096 synthetic transitions and mismatched initial angles failed. The Doppler inversion recovered 4,096 injected sink rates and rejected shuffled controls.

Run `sh run.sh` with Python 3.12, NumPy, SciPy and pyproj beside the other private studies. The second optional argument overrides the singlefuel folder. descent.py reproduces the final powered trajectory from singlefuel and additionally returns its end velocities. One-second force screening and the modeled flight limits are approximations. No airworthiness or operating guidance follows.
