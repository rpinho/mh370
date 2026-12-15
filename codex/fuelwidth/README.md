# Fuel to the start of descent varies across the line

**Reaching the northeastern end of these modeled routes takes 217–313 kg less initial fuel through the cruise segment.** Both models and both weather fields agree on the direction at every 5 km step. The difference is about 1% of modeled cruise fuel. The actual quantity on board at 18:28 is uncertain and the calculations stop before descent. This test cannot establish where fuel ran out.

We reused 34 [timing-only fits](../uniformfit/README.md) at 10,700 m and the R1 and R2 reconstructions along each route. The local ERA5 extract only covers the end of the flight. The [two fuel models](../fuelrange/REPORT.md) use the same Boeing table. We solve backward assuming zero usable fuel exactly at 23:50:59.928 UTC. The resulting estimates are minimum initial requirements for this partial path, with no reserve or fuel for the remaining flight. Subtracting them from the first-arc estimate does not give an exact fuel gauge reading because carrying additional fuel changes consumption.

| Weather | Method | Southwest, kg | Northeast, kg | Difference, kg |
|---|---|---:|---:|---:|
| R1 | Piecewise | 31,113 | 30,799 | 313 |
| R2 | Piecewise | 31,037 | 30,731 | 307 |
| R1 | Smooth | 31,166 | 30,948 | 218 |
| R2 | Smooth | 31,100 | 30,883 | 217 |

Differences use unrounded values. Peak Mach stayed below 0.838 and calibrated speed below 299 kt. All cruise speeds fell inside the local interpolation ranges. Changing the time step from ten to two seconds changed the computed requirement by less than 0.04 kg. The model assumptions dominate the integration error. We use the assumed 18:28 start and ignore any energy needed to reach its altitude before that time.

Run `sh replay.sh` in a working copy with the sibling fuelrange, routeweather, earlierarc, dynamics and uniformfit folders. Requires Python 3.12, NumPy and SciPy. A separate fixed-point implementation checks numerical convergence explicitly against the earlier solver. Controls check 4,096 mass transforms, speed interpolations, wind subtractions and mismatched data. [Frozen plan](PLAN.md) · [All calculations](fueltest.csv)
