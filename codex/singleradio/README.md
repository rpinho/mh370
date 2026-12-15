# A descent can start too early to show up at 00:11

At 00:10:59.928 UTC, a descent in progress changes the received frequency by about 3.51 Hz per metre per second of additional sink. **A descent that has already ended can leave very little frequency signature.** In one illustrative case a 9,000 ft loss over five minutes gives −28.87 Hz error if the first engine stopped ten minutes before the last, but +3.19 Hz if it stopped fifteen minutes before the last. Both fit the relaxed timing check. That example holds the horizontal track fixed and assumes level flight after the descent.

## Coupled examples

We applied the [same radio model](../joint_ref/README.md) to 160 [single-engine states](states.csv). The assumed last engine failure is 00:17:29.416, 389.488 seconds after the measurement. Each duration has four cruise paths and five commanded descent rates at each of two speed settings. For the 60 and 300 second durations the first failure follows the measurement. These 80 controls reproduce the undisturbed values. For the earlier starts the [joint results](joint.csv) were as follows.

| Seconds on one engine | Speed setting | Within 58 μs | Also within 7 Hz | Also within 14 Hz |
|---|---|---:|---:|---:|
| 600 | Original | 20 | 4 | 8 |
| 600 | Slowing | 20 | 4 | 8 |
| 900 | Original | 20 | 16 | 20 |
| 900 | Slowing | 6 | 6 | 6 |

All rows have 20 cases. Slowing can leave the modeled aircraft too far back on its track even when the vertical rate passes. The table considers the 00:11 radio messages alone. The counts depend on chosen inputs and cannot rank locations. The frequency scales are illustrative. Neither is a hard error bound.

## Reproduction

Run `sh run.sh` with Python, NumPy, SciPy, pyproj and the adjacent joint_ref directory. The [first test](PLAN.md) retards the original horizontal position clock in proportion to an assumed speed change at engine loss, imposing a geometric descent relative to the original height profile. It uses constant or half-cosine changes over the stated time. This deliberately simplifies acceleration and weather. The [intervals](intervals.csv) are inclusive seconds of single-engine flight at one-second spacing. The 19 Hz column allows 5 Hz of freely chosen bias on top of 14 Hz at this single observation. The [joint extension](JOIN.md) instead uses pressure levels, a gradual transition and local weather.

We used analytic projected velocities and a central difference of the phase model, agreeing within 0.0001 Hz. Both use the same ephemeris and velocity compensation. For each of four profiles, 4,096 planted rates were recovered within 0.000001 m/s with zero shuffled matches. Importing the sibling code originally overwrote the output path. The replay checks both output files and compares the [control rows](matched.txt) to the earlier observations.

## Testing the same states against thrust and fuel

We repeated the calculation for [160 states with initial deceleration](braking.csv) and joined the 320 cases to [1,920 variants](tests.csv) of the [single-engine model](../singlefuel/README.md). The mechanical assumptions change the interpretation of the radio counts above. Of the 12 nominal thrust passes and 48 passes under a less restrictive thrust law, **all put the first failure after the 00:11 observation**. All pass that particular radio check because they share the same four cruise states at the measurement. They are repeated scenarios.

Of the 1,920 variants, none passes the mechanical and fuel checks if starting fuel can be reduced by at most 150 kg. Widening this allowance to 250 kg after inspecting the results gives six nominal matches across two flight profiles and 18 matches under the other law. Only the one-minute duration passes then. The required minimum deductions are 222.4 kg and 203.1 kg. No such deduction has been measured. These examples still need a continuous segment through the final two bursts. See [joint counts](compared.txt).
