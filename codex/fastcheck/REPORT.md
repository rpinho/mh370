# MH370 | Can the last two transmissions fit an 88-second flight to the water?

**Only under specific assumptions in these tests.** The 10 km approach in the [horizontal calculation](../frontier/REPORT.md) fails an energy bound, even when the satellite fit is repaired. A much lower approach can reach either northern point within the same 88 seconds and match the last three pairs of observations. Moving one of those approaches along the arc also gives 11 successful examples. These tests supply no evidence of wreckage at either point.

The [ATSB timeline, PDF p. 14](https://www.atsb.gov.au/sites/default/files/2022-12/AE-2014-054_MH370-Definition%20of%20Underwater%20Search%20Areas_3Dec2015.pdf#page=14) anticipates an entertainment system message near 00:21:06 UTC. The 88-second test ends at 00:21:05.443, taking ground receive epochs as time proxies. The expected time is approximate. Power loss, the system being off or interrupted antenna visibility could also explain the missing message.

## Why the southwest example fails

The two-dimensional examples use a 225° track, 473 kt horizontal speed and 14,400 ft/min mean descent between the last transmissions. Taking that mean as instantaneous at both ends [predicts about 6 Hz twice](conditional.csv). The observed frequencies were 182 and −2 Hz. Holding the track and speed back to 00:11 at constant height gives about 18,397 μs against 18,040 μs. Neither extension of the geometric example is required by the original calculation.

[Repairing the signals](modified.csv) illustrates the stronger problem. Starting near 188° at 00:11, turn smoothly over 60 seconds onto 225°, ending 10 seconds before the first final transmission. Increase the descent smoothly over the last 30 seconds before it, then linearly from roughly 4,375 to 14,860 ft/min over 8.027 seconds. I fit the two sink rates to the frequencies, the preceding course to the 00:11 timing, and the starting position and subsequent turn duration to the desired endpoint and combined timing offset. The predicted earlier frequency is 251.1 Hz against 252 Hz.

With a 3°/s right turn after the last contact, B fits at z = −1. At A I found z = −1.010 at the best local turn duration over 15–45 seconds. A turn at 3.1°/s fits A at −1. These tiny differences are immaterial to the timing accuracy. The model still has **9.61 km of height left**. Continuing the descent with a linearly increasing sink rate to sea level gives roughly 549 knots calibrated airspeed at contact. Even a zero sink rate at contact with the same horizontal speed implies at least 473 knots in still air.

At 473 kt horizontal speed a level coordinated turn at 3°/s requires 52.4° of bank and 1.64 times weight in lift. Rolling to that bank at 6°/s takes at least 8.7 seconds. The rectangular turn model changes rate instantly. These are level reference values only. A pullout adds a vertical lift demand. At the alternative initial height of 5 km the original case is already near 407 calibrated knots at the second transmission.

## A bound independent of the turn

Use mass 174,369 kg, wing area 427.8 m², drag coefficient 0.034 + 0.051 CL², absolute lift coefficient CL at most 1.2, lift at most twice weight, 330 calibrated knots and Mach 0.89. These combine the [flight model](../dynamics/REPORT.md), [Sun et al., Table 4](https://pure.tudelft.nl/ws/portalfiles/portal/71038050/published_OpenAP_drag_polar.pdf#page=13), [OpenAP aircraft data](https://raw.githubusercontent.com/junzis/openap/master/openap/data/aircraft/b772.yml) and chosen engineering limits.

For dynamic pressure times area divided by weight, x, the calibrated airspeed limit gives x ≤ 4.4163. In the subsonic standard atmosphere the greatest dynamic pressure at fixed calibrated speed is at sea level. This follows because the ratio of impact to dynamic pressure, ((1 + 0.2 M²)^3.5 − 1)/(0.7 M²), increases with Mach and pressure falls with altitude. The largest possible drag divided by weight is bounded by

    0.034 x + 0.051 min(1.2² x, 2²/x) ≤ 0.1964.

The low-x piece increases and the high-x piece is convex, so only the switch point and upper endpoint need testing. Mach 0.89 gives a generous speed bound of 302.87 m/s. In still air with no thrust, the rate of loss of h + V²/(2g) equals speed times drag divided by weight. Over 88 seconds the aircraft can lose at most 5.234 km of energy height. At sea level it can retain at most 1.470 km as speed. **A second-burst height above 6.71 km fails even if the aircraft starts from rest.** At 9.41 km with 473 kt horizontal speed the corresponding minimum is 184 seconds. Even a 2.5-times-weight lift limit leaves a minimum near 162 seconds. [Bounds and alternatives](bounds.csv)

This calculation assumes a particular clean drag polar without extra drag from damage, speed brakes, windmilling engines or high Mach effects. The [ATSB simulation discussion, PDF pp. 11–12](https://www.atsb.gov.au/sites/default/files/media/5773389/ae-2014-054_mh370-search-and-debris-update_aug2017.pdf#page=11) explicitly discusses excursions beyond the certified envelope and limits of simulator validity. The bound cannot rule out a rapid impact in the accident.

## Conditional examples with a lower approach

A is 34.81045°S, 92.69278°E and B is 34.81773°S, 92.70389°E. The table shows predicted timing in μs and frequency in Hz under the [communications log](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf#page=40) and the [published satellite model](https://doi.org/10.1017/S037346331400068X) using the calibration and approximations [documented here](../dynamics/REPORT.md). The combined z is the sum of the two timing residuals weighted by inverse variances, divided by the square root of the sum of those weights. The two scales are 63 and 43 μs, assumed independent.

| UTC | Reference | A | B |
|---|---:|---:|---:|
| 00:10:59.928 | 18,040 / 252 | 18,040 / 254.55 | 18,040 / 254.51 |
| 00:19:29.416 | 18,400 / 182 | 18,353.10 / 188.67 | 18,352.60 / 187.58 |
| 00:19:37.443 | 18,380 / −2 | 18,349.79 / 4.17 | 18,350.02 / 3.05 |

I explored low heights, speeds, headings, bank, recovery and glide angles using the target outcomes. These are deliberately constructed examples. Both start at about 2.84 km above sea level and 358 kt true at 00:11. Powered level flight ends 120 seconds before the first final transmission. The aircraft then descends at 3.2° after a short transition and makes a substantial right turn before that transmission. The model uses zero thrust thereafter. The assumed height at the first final transmission is 1,900 m and true airspeed is 233 kt.

* The 30° bank plateau before the transmission lasts 36.17 seconds for A and 30.26 seconds for B, fitted to the 00:11 timing. It has 10-second rolls at either end and finishes 5 seconds before the transmission. Initial courses of 165.74° and 167.06° become 280.13° and 267.73°. I fitted the latter two headings to z = −1 while placing the end exactly at the chosen point by backward integration.
* The adopted instantaneous descent rates at the two final transmissions are 4,450 and 14,946 ft/min, inferred approximately from the frequencies with negligible oscillator transient. The model crosses the last transmission at 1,517 m. Descent peaks at 16,326 ft/min. Following a one-second transition and 16-second pullout, only about 622 m remains. A bank of 26° with 10-second rolls and five seconds at full bank follows. I fitted the final 3.464° descent angle to reach sea level 88 seconds after the last transmission.
* Peak speed is 326.83 calibrated knots. Peak bank rate is 4.71°/s, peak heading rate 2.66°/s and lift ranges from 0.173 to 1.816 times weight. These paths require an unobserved low approach, precise changes in lift and a sustained shallow descent. They do not establish that aircraft systems, controls or crew could produce them. [Summary](examples.csv) · [A](path_A.csv) · [B](path_B.csv)

**Sensitivity.** A 15-second pullout instead of 16 seconds takes 94.9 seconds to reach the water and misses A by 774 m. A 17-second pullout takes 81.3 seconds, misses by 780 m and peaks at 330.7 calibrated knots. Continuing steeply without recovery violates the speed screen. All use the same starting position and signal geometry. [Perturbations](sensitivity.csv)

## Specificity and an earlier check

Keeping A's lower altitude and roll schedule, I tested each whole-degree initial heading, independently placing each endpoint. At 225° the required z is −2.31 for A and −2.13 for B. The best approaches to z = −1 among the [other three comparison points](../dynamics/REPORT.md) give −1.80 for C, −2.97 for west and +5.76 for southeast. [Heading sweep](grid.csv)

By contrast, I moved A's first transmission in 0.3° latitude steps from 33 to 36°S, adjusting only its longitude for z = −1. All 11 [relocated examples](relocated.csv) retain the original controls, including the earlier turn, and pass the same three pairs of checks. No survey mask was used to select these controls. This establishes low specificity along the arc.

For a separate earlier check I fitted only four timing observations from 19:41 to 22:41 to a constant true course and speed at 11 km. I interpolated height, heading and speed smoothly over the final 15 minutes before 00:11, imposing a powered descent. For A and B the timing RMS errors are 48.8 and 47.6 μs, with largest errors 74.5 and 72.7 μs. At an assumed 29 μs scale these are substantial. A linear speed trend lowers the RMS to 41.8 and 41.1 μs, hitting the 485 kt upper bound in both cases. Ten- and twenty-minute transitions change little. No radar or fuel fit is included.

I withheld the [23:14 call](../dynamics/REPORT.md) from those fits. With the constant-speed family, mean predicted frequency minus the observed mean is +4.48 Hz for A and +4.40 Hz for B. The 11 controls span +1.71 to +6.26 Hz. A channel bias of a few Hz would matter more than the difference between A and B. The call does not resolve these alternatives. [Earlier results](earlier.csv)

## Reproduction

Run `sh replay.sh` with Python 3, NumPy, SciPy and pyproj. Set `PYTHON` to select an interpreter. The scripts read sibling directories dynamics, timing and frontier, including frontier/paths.csv and dynamics/c6.csv. The signal and energy checks use separate calculations. The low-altitude examples reuse the dynamics equations and interpolation. The final scan checks 13 constructed paths, signal thresholds and a second integration of drag work. [Replay log](verification.txt)
