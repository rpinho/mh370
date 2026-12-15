# Where the sound would arrive after the wind moves the flight

**None of the sixteen weather cases passes both the flight continuity and load checks.** When wind starts before the last two transmissions, all four of those flights pass the radio timing and frequency screens. They exceed 2 g and predict a sound 4.0–9.6 seconds early under the near-axis models. The reported Cape Leeuwin signal cannot identify the aircraft from these comparisons.

The earlier trajectory model and the selected acoustic time were known before this analysis. We kept the [weather runs](../arc_weather/REPORT.md) fixed, assumed a sound at the first sea-level crossing and followed its predicted location to the H01W receiver. A ship or microphone observation of an aircraft was never established. A negative residual means an early prediction.

| 504.37 s schedule, no refits | First sea crossing, R1 / R2, s | Predicted arrival error, R1 / R2, s | Main problem |
|---|---:|---:|---|
| Calm benchmark | 504.37 | +4.04 | Idealized atmosphere |
| Add wind to displacement | 504.37 / 504.37 | +0.14 / +0.17 | Sudden ground velocity change |
| Wind shear, fixed air state | 509.54 / 508.76 | +3.10 / +2.12 | Same discontinuity |
| Full weather, fixed air state | 509.05 / 508.25 | +2.61 / +1.62 | Same discontinuity |
| Full weather, fixed ground state | 499.12 / 498.83 | −2.07 / −2.39 | Peak exceeds 2 g |
| Weather from assumed power loss | 497.79 / 497.54 | −4.02 / −4.41 | Peak exceeds 2 g |

This table uses 160 equal-distance WGS84 midpoints, March 2005–14 profiles with 2005–14 annual deep layers, and propagation speed at each column’s minimum. Results use the [ocean atlas data, limitations and ray assumptions](../oceanclock/README.md). The 501 s calm benchmark gave +0.61 s. Starting weather before the transmissions for that schedule gave −7.44 and −7.83 s. Later-start runs inherit the earlier calm transmission states. Independently integrating in ground rather than air coordinates for 12 pairs changed predicted arrivals by at most 0.000282 s. That agreement tests implementation, not physical accuracy.

## Why recompute the water path?

The new crossing points shorten the modeled sound travel time by 0.86–6.33 s. The sixteen weather scenarios times 20 variants give 320 correlated comparisons. If we use the old SE path for all crossing times, 71 predictions come within two seconds. Recalculating at the actual modeled endpoints gives 109. **None of the 71 original matches survives.** All 109 new ones introduce a roughly 24 m/s discontinuity at the last burst. A fit that ignores the aircraft motion is misleading here. The two calm controls are outside these counts.

The ocean models vary sampling, season or era and offsets of 0, 1, 3, 5 or 10 m/s from local minimum sound speed. Each needs 49–62 km of missing profiles filled by the nearest available column. The stress tests instead use 1,430 or 1,600 m/s over unsampled segments and an optional +2 m/s over modeled sections. These choices do not bound all ocean conditions. A separate constant 1,485 m/s check appears in summary.csv. Bearings of wind cases miss the selected 260.41° by roughly 0.28–0.38°. There is [insufficient local calibration](../isc_sector/README.md) to translate this into a rejection or a probability. Source delay, different control schedules, surface conditions and different flight paths are unobserved.

## Checks and reproduction

Run sh replay.sh from a working copy with the pinned dependencies. The bundled weather.csv is a frozen input, reproducible in the weather package. preflight.py recovered 4,096 independently generated Vincenty trajectories by PROJ inverse calculation. Twenty shuffled pairs matched the clock and two also met a 0.25° diagnostic bearing cut. None of the 20-second impostors passed. Every one-second impostor passed. These are implementation controls. They do not validate the choice of a two-second window for the ocean.

The code checks prior SE propagation times, grid coverage, independent engine pairs, signed offsets and nonzero gaps. A fresh local clone reproduced all tables to the recorded precision. See [models](combined.csv), [scenarios](summary.csv), [location effects](shift.csv) and [numerical checks](agreement.csv). The schedules steeptime2 and steep2 refer to the 504.37 and 501 s cases. The solver label air means air-relative integration coordinates. The mode label air separately denotes preserving the air state at weather onset.
