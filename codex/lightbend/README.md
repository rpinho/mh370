# A later course adjustment changes the fit at all 17 endpoints

**Moving the assumed course adjustment from 21:00 to 21:30 cut the largest hourly timing miss from 48–60 μs to 31–33 μs.** At 21:30 all 17 endpoints in all three weather reconstructions gave this narrow range. They span 80 km. This weak geographic discrimination limits the value of a flight model that is free to adjust its course. The later turn is an assumption.

![Prior tracks and effect of changing the course adjustment](comparison.png)

## What changed

The left panel compares the [prior routes](../sumatra/README.md) with the reported light adjusted to 10,700 m. The right panel imposes that position, then refits the same five parameters as the [21:00 calculation](../lightjoin/README.md). We moved the center of a five-minute course adjustment in 15-minute steps. Speed changes kept their earlier schedule. The horizontal spread of dots within a group separates the 17 endpoints for visibility. No single dot represents an observed flight.

| Course adjustment, UTC | Range of worst hourly misses, μs | Trials at or below 58 μs |
|---|---:|---:|
| 20:15 | 76–100 | 0 / 51 |
| 20:30 | 67–87 | 0 / 51 |
| 20:45 | 58–88 | 2 / 51 |
| 21:00 | 48–60 | 44 / 51 |
| 21:15 | 39–46 | 51 / 51 |
| 21:30 | 31–33 | 51 / 51 |
| 21:45 | 31–53 | 51 / 51 |

Rounded ranges are shown. Counts use unrounded values. The 29 and 58 μs levels correspond to one and two assumed standard deviations. Neither is a hard exclusion. All 357 fitted histories reached both imposed positions within 0.1 m in a second numerical propagation and passed the selected frequency checks. No trial met the 29 μs screen for every hourly timing. These are highly related fits. We did not model the light's source or the likelihood of each change of course. We have no independent evidence of a turn at these times, the altitude or the light's identity. No position is a wreckage detection.

## Replay

Run `sh replay.sh` with Python 3.12, NumPy, SciPy and PyProj and the lightjoin, sumatra, longwidth, uniformfit, earlierarc and dynamics folders available alongside. The run repeats synthetic and scrambled controls, rechecks all 357 joins and reproduces the earlier 21:00 rows exactly. Run `python3 figure.py` with Matplotlib to redraw the comparison. The drawing script expects the neighboring sumatra folder by default and permits MH_ROOT for a separate checkout. [Plan](PLAN.md) · [All 357 histories](epochs.csv)
