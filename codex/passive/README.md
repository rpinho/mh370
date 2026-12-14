# How much of the descent had to be prescribed?

**One of 39 selected trajectories still matches both messages if we stop prescribing the descent angle at the first message and hold its lift coefficient fixed. End the prescribed motion a quarter second earlier and none match.** That timing sensitivity belongs to the model. It cannot identify when anyone acted or establish that anyone was flying.

Each [prior example](../poweredjoin/README.md) was selected for matching both recorded bursts within half the radio tolerances. Its approach to the first message already encodes how rapidly the descent would steepen afterward. We tested how much of that construction could be removed. Starting at the time of final engine loss, neither of the two distinct flight states gets close under these simple responses. Both descend by under 20 m/s at the second message across all four responses. The earlier constructed trajectories descended by 75–78 m/s then.

## Force-driven results

We integrated the zero-thrust forces instead of choosing flight path angle during the final 8.027 seconds. All 39 states met the speed, load and energy screens during this interval. The table shows matches to timing and frequency under the earlier assumed −38 Hz correction.

| Response from the first final message | Original tolerances | Half tolerances | Common −10 Hz change, original tolerances |
|---|---:|---:|---:|
| Keep lift coefficient | 1 | 0 | 13 |
| Keep normal load | 12 | 1 | 26 |
| Lift coefficient returns toward its one-g reference over 3 seconds | 0 | 0 | 0 |
| Same with 10 seconds | 0 | 0 | 0 |

The 3 and 10 seconds are exponential time constants. All four approaches carry over the existing normal force at release. For the only fixed-coefficient pass, grid index 2925 in R1 true airspeed, the lift force is only 0.307 times the aircraft’s weight at release. Just 0.25 seconds earlier it is 0.415 times weight. Releasing earlier lowers the second descent speed from 74.0 to 65.3 m/s. The predicted frequency goes from 6.7 to 36.7 Hz against a measured −2 Hz with 13 Hz tolerance.

Releasing 2, 5, 10, 20 or 120 seconds before the first message left no matches. The 39 branches collapse to 39, 33, 17, 17 and two distinct initial states respectively, grouping at four decimal places in load, coefficient, height and velocity. An additional check at 0.25, 0.5 and 1 second also left zero matches. That check followed the main comparison. At 0.25 seconds a −10 Hz change restored 14 constant-load cases. The assumed bias is consequential. No tested +10 Hz case passed.

## What the dynamics leave open

Holding lift coefficient is motivated by the [approximately constant angle of attack in slow phugoid motion](https://courses.cit.cornell.edu/mae5070/Caughey_2011_04.pdf#page=94). A rapidly steepening descent from an already unloaded state may violate that approximation. Holding load could require active control. The relaxation laws are illustrative. None models the aircraft’s pitch moment, trim, control system, roll or full six-degree-of-freedom response. The [ATSB’s more detailed simulations](https://www.atsb.gov.au/sites/default/files/media/5773389/ae-2014-054_mh370-search-and-debris-update_aug2017.pdf#page=12) include uncontrolled descents consistent with rapid changes in descent rate. Our results cannot reject such scenarios. They show why carrying selected flight states forward under assumed control laws does not establish their likelihood or a location.

## Reproduction

Run `sh run.sh` beside poweredjoin with Python 3.12, NumPy, SciPy and pyproj. [Plan](PLAN.md) · [All branches](passive.csv). In the CSV, lead gives seconds before the first final message. Frequencies are Hz, delays microseconds, speed m/s, height metres. The correction offset columns m10 and p10 apply only to the original radio thresholds. Rows reuse earlier branches and are not independent observations.

An energy check integrates drag and wind work against changes in altitude and ground kinetic energy. Maximum numerical disagreement was below 0.000001 m equivalent. The powered and zero-thrust normal load at the last engine loss agree within 0.000003 times weight. Halving the quarter-second step changes no classifications. An independent adaptive integration recovered the index 2925 fixed-coefficient and fixed-load cases at both release times within 0.001 m/s. The prescribed baseline reproduces final height to 0.001 m. Synthetic tests recover 4,096 force projections with no mismatched acceptances. These are numerical checks of the model.
