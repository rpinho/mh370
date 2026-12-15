# Forcing the route through the light increases estimated fuel use

**In 34 paired cases, the histories through the proposed light required 345–783 kg more starting fuel than the prior timing-only routes.** Both fuel models agreed on the direction. The size and absolute margins depend on model assumptions. Reducing estimated consumption by 3% removed every modeled shortfall. This test cannot rule out the light or establish how much fuel the aircraft carried at 18:28.

We extended the [cruise test](../fuelwidth/README.md) through the assumed power loss at 00:17:29.416 UTC. Both families start at 18:28:06 at 10,700 m. The [point-constrained histories](../lightbend/README.md) use the 21:30 course change selected after examining the timing fits. Their earlier counterparts use 21:00. The comparison includes both changes. It does not isolate the effect of a waypoint. Each matched pair shares an arrival state and the same weather product. The aircraft then descends to 2,232 m by 00:10:59.928 and holds level for 389.488 seconds. In each calculation, initial fuel was varied to reach zero usable fuel at assumed power loss.

| Estimate | Earlier tracks, margin in kg | Through light, margin in kg | Extra fuel required, paired difference in kg |
|---|---:|---:|---:|
| Local interpolation | −267 to +114 | −1,047 to −534 | 646–783 |
| Smooth fit | −292 to −21 | −835 to −368 | 345–543 |

Margins use 73,908 lb at 18:28, an estimate from [Boeing's fuel reconstruction](../fuelrange/REPORT.md). Both models derive from the same table. Prior validation errors can exceed these shortfalls. The local model extrapolates in speed during parts of descent and the level tail, with 7.7–8.5 weighted minutes outside the table. A possible climb before the start would require additional fuel, around 70 kg under the earlier work approximation. Tank imbalance and engine-specific behavior remain unresolved.

## Checks

Across all 68 schedules changing the integration step from ten to two seconds shifted required fuel by less than 0.05 kg. Holding the final ground velocity instead of air velocity changed it by less than 0.59 kg. The fine integrations reached their imposed arrival locations within 5 mm. These are checks on numerical implementation. The weather reconstructions and speed schedules do not establish the aircraft's real path.

In a [post hoc stress test](STRESS.md) with a 2% reduction, 14 of 34 light-constrained cases cleared the fuel screen in the local model and 27 in the smooth one. At 1% none did and at 3% all did. The local stress rescales the endurance consumed with the nominal mass history held fixed. The smooth model recomputes mass.

Run `sh replay.sh` with Python 3.12, SciPy, NumPy and the fuelwidth dependencies plus longwidth and lightbend. [Plan](PLAN.md) · [Added cases](EXTEND.md) · [All steps and assumptions](totals.csv) · [Stress results](stress.csv)
