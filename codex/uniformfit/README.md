# Changing how the route is fitted changes which positions pass

**The same 51 starting states gave 29, 36 or 46 passing cases depending on which errors we minimized.** We cannot use this difference to select a wreck location. The tests reuse the same signals and assumed route family.

| Fit | Passes using the mean of the late call | Passes requiring every late-call reading |
|---|---:|---:|
| Least squares on hourly timings | 29 | 0 |
| Minimize the largest hourly timing miss | 36 | 0 |
| Minimize the largest scaled timing or frequency miss | 46 | 0 |

The [least squares comparison](../longwidth/README.md) held the earlier frequency readings out. When we minimized the worst hourly timing discrepancy, all 51 fit the four delays within 29 μs. The late call then eliminated 15. Adding the frequencies to the fit brought the pass count to 46. This last test uses the validation measurements for fitting. It establishes only numerical feasibility under the chosen assumptions. The received frequencies in the late call may share calibration errors.

We kept the 18:28 starting state, the 21:00 course change, the speed bounds and the 20-minute arrival transition fixed as in the earlier model. SLSQP minimizes an upper bound on the absolute errors. Every solution passed the second geographic integration within 6 cm. The first and second frequency calculations agreed within 0.001 Hz. Numerical agreement does not establish an accurate flight model. The optimizer can find local solutions and an unsuccessful fit does not rule out a location.

Run `sh replay.sh` with Python 3.12, NumPy, SciPy, PyProj and the adjacent longwidth and earlierarc folders and their dependencies. Before fitting, 4,096 synthetic linear objectives check feasible and impossible error bounds, paired coordinates and scrambled joins. Fit identities are checked on entry and return from the independent verifier. The site column gives signed distance along the 48° line in kilometres. [Plan](PLAN.md) · [Full results](results.csv)
