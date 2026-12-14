# Can tight satellite clusters locate a common release?

**Four apparent objects spanning 251 m are consistent with numerous release scenarios.** With one shared wind response, changing the wind reconstruction moves the backtracked center by 10.4 km. Allowing each object to respond a little differently lets us fit the cluster from all ten starting points tested. Those fits transfer poorly when the wind data change. This is a counterexample to inferring an exact origin from apparent proximity. No object has been linked to MH370.

## What was held fixed

We used [Pléiades scene 4, items 2–5](../pleiades/REPORT.md), selected because they appeared close together. Four locations span 251.3 m and the last three span 67.1 m. The group is already known. Its visual grades were influenced by proximity. We do not test the rarity of that grouping.

The [archived hindcast](../hindcast/REPORT.md) supplies HYCOM currents and 10 m winds from the NCEP R1 and R2 reconstructions. Over March 8 00:20 to March 23 04:00 UTC, the velocity is ocean current plus a fixed fraction of wind and, in the fitted examples, an independent fraction of that wind rotated 90° clockwise. Coefficients parameterize movement only. There is no buoy evidence that the four unknown objects obey this law.

| Same downwind fraction for all four | Backtracked diameter R1 | R2 |
|---|---:|---:|
| 0 | 247 m | 247 m |
| 1.2% | 282 m | 186 m |
| 3% | 560 m | 695 m |

At 1.2%, allowing the uncertain satellite time to shift two hours either way gives 257–346 m with R1 and 184–228 m with R2. The table describes four reconstructed positions at the release time. Their actual separation then is unknown.

## Fitting away the discrepancy

Near 1.2%, two objects released together with downwind fractions differing by **0.01 percentage points** separate by 168 m or 201 m. The same difference across the wind yields 452 m or 389 m. These are local, conditional sensitivities. Within a 1 km shift of either reconstructed center we tested the center plus four cardinal directions. Each hypothetical launch fixes the origin, then we fit two wind coefficients per object for eight coordinate constraints. The fits have as many adjustable parameters as observations.

All ten matched their intended positions within 0.25 m using smaller time steps and within 1.55 m in a separate geodesic-midpoint replay. Applying those coefficients and starting points under the other wind reconstruction changes the mean location error to **4.33–6.02 km**, although the group still spans only 173–305 m. A tight group can survive while its location changes substantially. That is why we would look for an independently identified item or a measured drift response before weighting such a cluster.

The grids are much coarser than these separations. They omit unresolved spreading, waves, changing orientation, relative motion near fronts, different release times and object-specific interactions. The real buoy comparison shows [large model errors](../drift_holdout/REPORT.md). The fits cannot estimate a common-origin probability, a location uncertainty radius, or real positioning accuracy.

## Replay

Run sh replay.sh in a working copy with NumPy 2.5.5, SciPy 1.18.1 and pyproj 3.8.0 on Python 3.12. Both integrators recovered all 4,096 analytic injections within a metre. Of 4,096 shuffled trajectories, two and zero passed respectively. All displaced controls failed. Two separate non-target comparisons differed by 0.70 and 2.24 m. A clean clone reproduced all tables byte for byte. Inputs are copied from the hindcast package. See [reverse positions](reverse.csv), [local responses](response.csv), [fit checks](fit.csv) and [individual coefficients](parameters.csv).
