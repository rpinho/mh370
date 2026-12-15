# The weather-adjusted sound match falls several kilometres from SE

**Six revised flights pass the modeled speed, load and satellite checks and predict the selected sound within one second in the primary ocean model. They cross sea level 7.81–8.03 km from SE.** The elapsed time was chosen using the sound, so this is an internal consistency test. It cannot locate the aircraft or identify the source of the recording. SE was itself a hypothesis.

The [revised flight experiment](../weather_control/REPORT.md) changes the recovery and controls, starting both NCEP wind reconstructions 120 seconds before the first final burst. R1 supplied fitting conditions. R2 used those controls unchanged. The two analyses are related, with shared observations. All cases have continuous velocity and pass the prior radio and mechanical screens. Position and duration are separate criteria.

| Fitted duration | Number of cases | Distance to SE | Primary arrival residual at H01W | Variants within 2 s |
|---|---:|---:|---:|---:|
| 501 s | 6 | 7.81–8.03 km | 0.54–0.99 s early | 96 of 120 |
| 504.37 s | 6 | 7.46–7.67 km | 2.43–2.89 s late | 36 of 120 |
| About 583 s, exploratory | 4 | 0.35–293 m | 82.19–83.30 s late | 0 of 80 |

In the first group the bearing is 0.36–0.37° from the reported 260.41°. The [historical check](../isc_sector/README.md) lacks adequate coverage at this direction and distance. The two late R1 examples reach the intended position within a metre when the clock is allowed to change. Neither approaches the acoustic time. None of the sixteen cases jointly achieves its named time within 0.01 s, the position within 2 m and an acoustic match within 2 s. A search over more controls might give other answers.

## What changed

The [earlier fixed schedules](../windclock/README.md) generated apparently good sound matches only by introducing an artificial ground-velocity change. That limitation applied to those controls. Here a smoother recovery allows physically continuous trajectories under the point-mass model. We evaluated the same clocks at the new endpoints with no tuning of propagation to the flight. The primary test assumes immediate emission and 160 WGS84 samples on a March 2005–2014 ocean atlas with local minimum sound speeds. The other variants share data, use different turning speeds or change the profile set. They are sensitivity checks and cannot be counted as independent evidence. All models use an approximation over missing nearshore profiles. There is no continuous observed sound path.

## Reproduction

Run sh replay.sh in a disposable copy after installing requirements.txt. The frozen check.csv came from the flight package. [Case summary](result.csv) records source timing, bearings and flight decisions. [All results](times.csv) retains 640 rows including both flight integrations. Prior SE times are tested at their original positions. Error between air and ground integration arrival times stayed under 0.00005 s. The [controls](gates.txt) recovered all 4,096 independent analytic travel cases. Of 4,096 geographic permutations two passed both direction and time. Every one-second impostor passed. A clean checkout reproduced every table. No confidence or physical error radius follows from those numerical checks.
