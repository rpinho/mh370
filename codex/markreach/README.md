# Could one vehicle visit all ten marked gaps?

Private research. The ten centroids are equipment-failure marks from the [2022 review, Figure 3](https://www.atsb.gov.au/sites/default/files/2024-02/mh370-data-review-2022-final-report-v2.pdf#page=9) registered to native imagery in surveygap ad404b0. None is evidence of an aircraft. This tests one hypothetical vehicle returning to the support ship. It cannot determine the site of actual operations, the number of vehicles or coverage.

## What fits

Ground speed 3.665 kt, 65 hours maximum, 3 hours of overhead, 3 hours of work at each of ten sites. Shortest route through the sites alone 31.21 nautical miles. No depth, currents, turns or launcher constraints beyond those stated. Event times at reported fixes only and preceding segment mean ≤3 knots give the following.

| Example window | Valid time pairs | Pairs with time for 3 h per mark | Best h per mark |
|---|---:|---:|---:|
| Feb–Mar 2018, sc2 | 10,170 | 118 | 4.627 |
| Mar–May 2018, sc3 | 14,490 | 0 | 1.079 |
| Feb–Mar 2025, phase1 | 5,600 | 0 | −0.527 |
| Mar 25–28 2025, phase2 | 1,127 | 0 | −2.257 |
| Dec 31 2025–Jan 23 2026 | 16,858 | 0 | 2.664 |
| Dec 1–13 2026 to 21:00 UTC | 27,850 | 0 | −4.517 |

Time pairs overlap. Counts are not probabilities. Negative slack means not enough time even for the visits alone. The full table includes other windows and a sphere. WGS84 and the spherical approximation independently apply the speed cuts and can retain different segments. On the fixed grid, the prior leg must be entirely inside the window. Using the preceding reconstructed position instead permits 34 extra time pairs at each formal window start at the 3-knot cap and 65 h life. None allows a full circuit even with zero work. See boundary.txt. The inputs are reconstructions, not raw observations. Invalid tracker jumps or gaps split the tracks. In 2018, 118 witnesses on the second track suffice to defeat exclusion under the model. This does not imply the ship knew which gaps to revisit.

## Between the fixes

For January, exhaustive enumeration of all 3,628,800 orders independently reproduces the 129.5856 nautical mile optimum for the best 3-knot grid pair. Even permitting arbitrary instants on straight, constant-speed interpolations gives an upper bound of 2.810 hours per mark. Under variable speed up to 15 knots, a hypothetical ship can approach the mark and return to the published track between hourly fixes. A constructive route allows 3.13977 hours per mark. A relaxed upper bound gives 3.14588. Waiting stationary 20 minutes just before each event still allows 3.000819 hours per mark, about 29 seconds total slack, under instantaneous changes of speed. The position is required to remain fixed during the wait.

If scalar acceleration and braking are also capped at 0.1 m/s², two algorithms exclude this last scenario for exact fixes. The independent upper bound on remaining time is negative by just over two seconds. Allowing ±300 m position uncertainty makes the upper bound positive and the exclusion inconclusive. No ship specification or accuracy estimate is inferred. The stopping rule is a stress test, not a documented requirement.

For December 7 through December 13 at 21:00 UTC, even a 76-hour life, instantaneous changes at 20 knots and no handling rule leave at least 31 hours missing for a single mark with just 3 h of overhead. Including the December 5 transit changes this conclusion. At 76 hours and no handling rule the December 1–13 grid permits 79 time pairs reaching all ten with zero work, none with one hour per mark. No inference applies to missions outside the specified interval.

## Methods and reproducibility

Run sh replay.sh with ../../env/bin on PATH. Source tracks are pinned by SHA-256 in run.txt, from ../../surveyinfill/src/data with URLs in its sources.json and ../../fix21/raw/current.js at [e1240bf](https://github.com/trise5631/trise5631.github.io/blob/e1240bfb0bdd0468de99a4c4496c5080e48e3927/tracking.js). The phase dates use the [Malaysian ministry summary](https://www.mot.gov.my/en/Kenyataan%20Media/Year%202026/MH370%20Search%20Operation%202025-2026%20-%20Update%20to%20Families.pdf) as whole UTC days. The ministry describes additional earlier work. All local notes remain private.

route.py uses subset dynamic programming with free start and end, validates 4,096 six-site instances by exhaustive enumeration and checks every winning path. bound.py uses the triangle inequality. For interval length h and vessel cap v the minimum distance to a target is bounded below by max(0, (d0 + d1 − vh)/2). Optimize each endpoint favorably even where this would require incompatible times. tight.py subdivides the time intervals. witness.py exhibits detours toward each terminal site. The listed start and end hours count from Dec 31 00 UTC. stop.py integrates min(v, acceleration × time from rest) on either side of the mandatory wait. An early stop can overlap the previous fix, in which case its position is that fix. regression.py verifies the result independently via recursive subset paths and a 4,096-cell cumulative maximum in each candidate hour. An early pruning version retained only the largest optimistic bounds and could lose a valid candidate. It was discarded. stop.py now requires every pruned bound to be negative. Both methods retain any box intersecting the 65-hour boundary. Arithmetic is double precision and scenario-specific.
