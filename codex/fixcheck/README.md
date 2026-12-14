# Can the ship’s speed display tell us what happened between fixes?

**Almost every published speed can be reconstructed from the previous position and the current one.** The displayed values give us no independent reason to prefer a straight path or an excursion inside a half-hour. The operator’s original high-frequency track or distance log could change this.

The [CAPTION display](https://www.mh370-caption.net/index.php/armada-tracking/) shows knots and degrees. For the [15:00 UTC archive](https://github.com/trise5631/trise5631.github.io/blob/3c15440064f15d394fbfd8d32d6222f05cd9552a/tracking.js), we tested three distance conventions and three time windows. At 60 nautical miles per degree of great-circle angle, the preceding half-hour reproduces 865 of 867 early speeds within 0.05 kt. The largest difference is 0.050400 kt. Both near misses are retained. All 706 eligible bearings match the initial great-circle direction within half a degree. We require a recorded bearing and a reported speed of at least 1 kt to score directions.

On December 10–13 the same calculation matches all 174 eligible speeds and all 40 eligible bearings in the internal rows. Starting and centered time windows each match zero of these 40 pairs. WGS84 displacements ending at the same time match 33 of 40 pairs. The date split tests transfer within an already known track. The [next archive](https://github.com/trise5631/trise5631.github.io/blob/a1d1ffe4f71dfdcf90e15d0717e778c726f5a192/tracking.js) preserves the first 1,044 times, coordinates, speeds and bearings. For its one new fix, at 15:30 UTC on December 13, the calculation gives 1.865 kt and the feed says 1.9 kt. No angle is shown. This additional check uses the new coordinates, so it is not a forecast of the ship’s position.

## Two ways to read the same numbers

For the two previously proposed detours, a true path average would have to be **10.80 or 17.00 kt** in each of the launch and pickup intervals. The display says **0.4 and 3.2 kt** respectively. A genuine average along the full path would rule both examples out. Displacement divided by elapsed time produces those same displayed values for any route joining the same two endpoints, including either detour. Straight sailing could also make separately measured speed agree. The calculation alone cannot distinguish the origin of the field, establish a deployment or exclude one.

## Checks

Run `sh replay.sh` here with Python 3, NumPy, PyProj and shasum. The three distance models each recover all 4,096 injected movements generated independently with PyProj. Shuffled synthetic pairs produce at most three accidental matches per 4,096. Across 4,096 paired permutations of the later observations, at most 25 speeds and four pairs match. Across all 173 nonzero cyclic shifts at most 38 speeds and zero pairs match. These checks detect incorrect alignment. They do not assign a probability to how the archive was compiled.

To rebuild derived arrays from the two linked tracking.js snapshots, run `python3 -B checks.py OLD` then `python3 -B audit.py OLD NEW`. Both scripts check source hashes. The first and last rows lack the full set of windows. The old last fix gets a separate check in [endpoints.csv](endpoints.csv). The two route examples are copied from the [ship assessment](../mission_reality/README.md). See [model comparisons](errors.csv) and [prior plan](PLAN.md).
