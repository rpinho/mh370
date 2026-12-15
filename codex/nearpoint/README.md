# Inside the 10 km circle

**1,013 of 2,048 nearby alternatives passed the full radio screen.** The model accepts the reported aircraft position and many other points. An aircraft passing all these checks could still be unrelated to the light. We cannot identify the source or infer a wreckage location.

We filled the inner disk deliberately omitted from the [outer comparison](../lightcall/README.md). We used the same selected 37.75°S crossing, weather, altitude and speed assumptions, so the nominal center has a built-in advantage. For each point, all four later models must fit five timings to within 58 μs. We also require the speed, turn and early radio checks under both turn laws. The full column requires all 51 measurements from the early call within 7 Hz. The controls are spatially correlated and the two weather products share observations.

| Offset | Tested | Later timings | Early and first call | Full |
|---|---:|---:|---:|---:|
| 0–2 km | 85 | 84 | 84 | 84 |
| 2–4 km | 261 | 190 | 190 | 190 |
| 4–6 km | 395 | 262 | 262 | 262 |
| 6–8 km | 555 | 250 | 250 | 250 |
| 8–10 km | 752 | 228 | 228 | 227 |

Two separate counterfactual routes put an aircraft at cruising altitude directly above either the sea-level source estimate or the bright pixel. Their worst timing misses were 82.67 and 82.61 μs. Neither represents the projected position of an airborne light. These checks cannot rule out a light at sea level.

The first run failed its 1 m waypoint check. We forced the adaptive solver to stop at each turn boundary. The largest miss over 8,120 trajectories fell below 0.026 m. A separate midpoint comparison initially mishandled the first observation 0.096 s before the starting fix and omitted the turn duration when computing angular rate. Both now have regression checks. After correction every early decision agreed, including the previous outer experiment. No later timing decision changed between 120 and 480 steps.

Run `sh replay.sh` from this folder. [Plan](PLAN.md) · [Geographic sample](late.csv) · [Trajectories](early.csv) · [Decisions](screen.csv)
