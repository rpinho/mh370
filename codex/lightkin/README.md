# A plane could reach the reported Sumatra light, and several other points

**Four constant-speed models reach the reported aircraft position at 18:55:37 and pass the early radio checks. Seven of 16 controls displaced by 20 or 40 km also pass.** The radio data cannot identify the point of light. Keeping the same speed and ground track after the point fails at least one later timing on every passing trial.

The [December report](https://mh370map.com/news/mh370-satellite-light-1855-sumatra) gives the apparent location as 5.3686°N, 94.1292°E and its proposed aircraft position at 38,000 feet as 5.3539°N, 94.2124°E. Those locations are 9.364 km apart. We take those numbers as supplied. This calculation does not test satellite pixels or verify the suggested altitude, time, viewing angle or aircraft identity.

## Solving for the waypoint

Assume [a proposed earlier position, p. 4](https://www.mh370-caption.net/wp-content/uploads/MH370-PlausibleTrajectory-3.4.pdf#page=4) of 7.1558°N, 95.7581°E at 18:28:06 UTC and initial ground track 296°. We vary speed and use a 214-second turn based on the duration in the news report. Propagation uses WGS84 at altitude. No saved flight histories enter this test.

The [initial comparison](routes.csv) solved for the proposed position and the exact 19:41 burst timing. With a constant-rate turn at the reported times 18:36:39–18:40:13, speeds of 469.63 and 489.15 kt before and after the turn give an exit track of 185.09°. They pass the early call within 5.5 Hz. The 19:41 frequency misses by 7.73 Hz. Solving instead for a constant 481.64 kt and a turn 14.4 seconds earlier gets within 7.034 Hz. Our diagnostic threshold is 7 Hz, the scale of the assumed noise. Crossing that threshold by a fraction of a hertz cannot exclude the route.

After seeing the near miss, we solved for the waypoint alone, for each constant ground speed from 390 to 540 kt in 1 kt steps. We varied turn onset and exit ground track, fixing duration. The table shows all passing speeds for the reported point. Timing and frequency errors are prediction minus measurement.

| Ground speed, kt | Turn begins UTC | Exit track | Largest error in 51 phone records, Hz | 19:41 timing error, μs | 19:41 frequency error, Hz | 20:41 timing error, μs |
|---:|---:|---:|---:|---:|---:|---:|
|478|18:36:19.3|185.64°|4.87|−23.56|−6.67|+45.75|
|479|18:36:20.8|185.49°|4.97|−17.11|−6.77|+63.58|
|480|18:36:22.2|185.34°|5.07|−10.64|−6.87|+81.44|
|481|18:36:23.7|185.19°|5.13|−4.16|−6.97|+99.33|

All four use a constant turn rate. Replacing that with a cubic transition starting and ending with zero turn rate yields no passes at this location. Its closest 19:41 frequency miss among timing passes is 7.21 Hz. The actual turn history is unknown.

## How selective is this test?

The [grid](grid.csv) contains 6,644 cases across 22 locations and two turn profiles. In addition to the two reported locations we scaled the horizontal parallax displacement linearly for four alternate heights and tested eight compass directions at each of two distances. The displacement tests are at 38,000 ft. At 20 km, north, northeast, east and southeast all admit passing cases. At 40 km, northeast, east and southeast pass. These results hold even when every received call record must pass. Treating the apparent position itself as the aircraft position at 38,000 feet gives no passes. This last comparison does not test the possibility of a ship or a light at sea level.

We used a 50 m numerical waypoint tolerance, 390–540 kt ground speed, peak turn rate under 1.5°/s, 29 μs timing and 7 Hz frequency checks at both 18:28 records and at 19:41, and 7 Hz at the first received phone record. Of 132 passes, 117 also pass every call record. None passes all three subsequent hourly timings unchanged. These counts have no probability weights. A different later speed or course could alter this conclusion. The calculations describe ground motion without wind, aircraft-specific fuel limits, roll dynamics or independent confirmation of the initial state. The position, timing and turn constraints were developed in the context of the same event.

## Reproduction

Run `sh replay.sh` offline in a working copy with Python 3.12, NumPy, SciPy and PyProj. The script runs 4,096 range, frequency and geodesic checks, then 4,096 inverse waypoint cases with scrambled controls. It compares projected range rates with finite differences. The sweep propagates candidate tracks at fine intervals and reruns the 376 near-boundary cases within 31 μs of the 19:41 delay using an adaptive differential-equation integrator. The accepted reported-site trajectories come within 1.4 m of the target in this independent calculation. That accuracy describes numerical closure only. Start in the data files is seconds relative to 19:00 UTC. Smooth = 1 selects cubic interpolation. Solver is blank for the waypoint-only sweep.

Inputs include [Ashton et al., Tables 4, 5, 6, 9](https://doi.org/10.1017/S037346331400068X) and [ATSB log pp. 39–45](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf#page=39). Corrections to the 150 Hz frequency baseline are +9 Hz near 18:28, +8 Hz through the early call, then −1, −1, −18 and −29 Hz at the four hourly epochs. The first 18:28 record precedes the assumed start by 0.096 s, extrapolated at constant speed and track. A shared offset error can easily change a marginal pass.

[Original plan](PLAN.md) · [Extension](EXTEND.md) · [Detailed rechecks](border.csv) · [Call records](classes.csv)
