# MH370 | Could an early impact reach any of the mapped openings?

**The answer depends on the assumed approach.** Suppose impact occurred by the missing entertainment connection, the initial altitude was 10 km, the course was due south and the timing fit was centered. At 500 knots even a straight line falls short of the nearest remaining opening across the full 33–36°S strip. With the timing shifted inward by one conditional standard deviation, the straight-line test passes. Allowing for the turn removes that apparent margin.

These are tests of assumed trajectories. The [missing connection](../deadline/REPORT.md) was expected at approximately 00:21:06 UTC. It provides no firm impact deadline. Nor does either [survey map](../LEADS.md) establish where an aircraft could have escaped detection.

## Straight-line test

I allowed a start anywhere on the [second-burst locus](../timing/REPORT.md) and an end anywhere in the region outside both reconstructions, at most 88.557 seconds later. The reference case removes all three early Australian coverage polygons and adds 5 km to both later search estimates. The second case omits just the [GoPhoenix rectangle](../records/REPORT.md). This intentionally gives the aircraft every advantage in the horizontal plane. Even the boundary counts as an acceptable target.

| Timing shift | Initial altitude | Minimum mean knots, reference | Without rectangle | Reference area within reach at 500 knots |
|---|---:|---:|---:|---:|
| Centered | 10 km | 520 | 512 | 0 km² |
| −1σ | 10 km | 370 | 362 | 14.03 km² |
| +1σ | 10 km | 670 | 662 | 0 km² |
| Centered | 5 km | 431 | 424 | 12.53 km² |

At 10 km, centered timing, removing the additional 5 km margin on later searches leaves the minimum unchanged. A delay of **3.5 seconds** would erase the reference straight-line shortfall at 500 knots. The predicted connection time is too uncertain to use such a small difference for a geographic exclusion. [225 combinations](straight.csv)

## How much time would the turn cost?

For each compass direction I computed the distance the aircraft must make in that direction to reach even the nearest edge. I allowed it to turn instantly at the maximum rate toward that direction and then go straight. It can change speed instantly, flying at its slowest when moving away and its fastest when moving toward the target. A positive shortfall in even one direction rules out the whole region under the stipulated limits. Passing all tested directions establishes no flight path.

The crucial direction is about 317° on the local map. At the favorable −1σ setting, with 10 km initial altitude, a southbound approach, 500 knots maximum and 200 minimum, the required distance in that direction is 16.81 km. At 3°/s only 15.32 km is available. The shortfall is 1.49 km. Without the rectangle, the shortfall is 1.14 km. Even allowing a minimum speed of zero leaves 0.87 and 0.52 km respectively. At 4°/s the reference screen no longer excludes arrival. [Turn bounds](turn.csv)

**A counterexample in two dimensions.** Start the timing fit on a southwest course (225°), with the same −1σ shift. At 473 knots and a 3°/s right turn for 28.91 seconds followed by straight flight, the model reaches A after 88 seconds. A different starting latitude and a 22.57 second turn give B. Both fits used the target in advance. Replaying with true compass courses on the ellipsoid misses by 44 m and 39 m. Neither construction checks aerodynamic feasibility. Each requires descending the remaining 9.41 km at an average of roughly 21,056 ft/min. [Fitted paths and failed fits](paths.csv)

## Numerical checks

The geometry is in the local equal-area projection centered at 35°S, 93°E. The timing curve extends from 32°S through 37°S. For each straight-line solution, recomputing the nearest position on the continuous WGS84 curve for the selected endpoint changes the distance by under 3 m. This checks the chosen endpoints, not global optimality on the ellipsoid.

The turn test clips the target set at 24 km from the locus, beyond the 22.78 km speed limit, then clips possible starts to the target bounding rectangle expanded by the speed limit plus 100 m. For each grid direction, the minimum target projection minus the maximum start projection is a lower bound for required progress. Integrating the instantaneous speed times the cosine of the smallest achievable angle gives an upper bound on progress. We also allow zero progress for an immediate impact. The integrated upper bound agrees with independent numerical quadrature to within a micrometre. Refining the locus from 0.01° to 0.002° and the direction grid near 317° from 0.1° to 0.02° shifts the four quoted shortfalls by at most 5.3 m. An additional degree of favorable heading and two knots of extra top speed preserve the four signs. [Refinement](robustness.csv)

Run from this directory in a working copy with the dependencies in the [replay guide](../REPLAY.md). Run earliest.py, turning.py, witnesses.py and verify.py in order with Python 3. The tests share the published coverage reconstructions, adopted timing conventions and their uncertainties. They do not give probabilities or imply an aircraft location.
