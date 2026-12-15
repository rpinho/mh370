# Why the first omitted timing is hard to predict

**All 51 fits that omitted 19:41 put the turn at its earliest allowed time.** In a linear approximation the missing reading could amplify a timing discrepancy sevenfold. In the actual nonlinear fit, the earliest allowed turn caps that response. The shortcut misses by over 120 μs on at least one reading at every location and weather pairing. Use the [full omission test](../longwidth/README.md) for these routes.

We differentiated the four hourly timings and endpoint coordinates with respect to five fitted controls. Holding the two endpoint coordinates constant left three directions. The component of the four timings perpendicular to those directions cannot be absorbed by small adjustments to the controls. The first timing has a weight near 0.14 in this component, so dropping it can greatly amplify error.

We generated 4,096 synthetic perturbations per noise model with the same draws used across all 51 geometries. In the linear approximation, independent uniform errors within ±10 μs gave at least one miss in about half the draws and no cases where all four missed. With independent uniform errors within ±29 μs, about a quarter missed all four. A common shift within ±29 μs never produced four failures. These are sensitivity checks. The actual error distribution is unknown. They do not yield location probabilities.

We checked 132 full nonlinear synthetic fits at the central ERA5 state. Four noiseless predictions were within 0.0001 μs. In 15 of 33 tests omitting 19:41 the turn reached a bound. The largest discrepancy from the linear prediction was 216 μs. The simulations reuse the same constraints and satellite data. Results should not be treated as an independent validation.

[Plan](PLAN.md) · [Local contrasts](linear.csv) · [Simulation fractions](noise.csv) · [Nonlinear comparisons](cross.csv)

Run `sh replay.sh` with Python 3.12, NumPy, SciPy, the adjacent longwidth and earlierarc folders and their dependencies. The columns ending in any and all report fractions of four-omission trials. Each reports the fraction of individual predictions outside tolerance.
