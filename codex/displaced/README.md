# How much does the light narrow down the route?

**126 of 2,048 displaced starting points pass the same timing screen in all four models.** The true identity of the March 7 light remains unknown. The timing alone cannot single it out.

We used the 37.75°S crossing chosen from the [center results](../lightwind/README.md) and kept it fixed. The reported point and 2,048 others 10–50 km away were each tested with both wind products and constant airspeed or constant Mach number. We evaluated all five intermediate timings after the proposed light. These are deliberately correlated controls with a crossing selected to suit the center. Counts are descriptive. [Frozen plan](PLAN.md) · [Measurements](displaced.csv)

* 290, 256, 263 and 304 controls kept every timing residual within 58 μs in R1 airspeed, R1 Mach, R2 airspeed and R2 Mach respectively. The joint count of 126 was unchanged at both integration resolutions. None met 29 μs in all four.
* On the finer grid, 33 controls matched or improved the maximum residual in every model. Of those, 29 also matched or improved every sum of squared timing errors. At coarse resolution these counts were 34 and 30. The maximum change was 0.042 μs.
* The smallest worst timing miss was 47.72 μs at a point 10.53 km to the northeast, compared with 52.00 μs at the reported point. Its worst Doppler miss increased by about 0.08 Hz. No control beat the center on all three measures simultaneously across all models. That last comparison was exploratory and uses an especially restrictive ranking.

Run `sh replay.sh` in this folder with the adjacent lightwind and weather packages available. Cross-checks include scrambled coordinates, recovery of all input offsets and comparison with the 960-interval integration of the original point. This study only models travel after the light, at constant geometric height with no descent.
