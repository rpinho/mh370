# A flexible vertical curve reverses the classification at 1005

**An exact interpolation of the same twenty integer heights can satisfy both broad radio channels and both timing calibrations in a local window. This is a sensitivity result only.** It changes the family of permitted curves. It does not overturn the [earlier exclusion](../../markaltcontinue/src/README.md) for the stated interpolators. The curve is optimized to the observations, needs unusually fast acceleration changes relative to the baseline and nearly exhausts the frequency-error allowances. No location inference is warranted.

**A specificity control failed.** Under the broad frequency rule, 2,715 of 4,096 shuffled synthetic pairs passed after fitting the offset. Only 1,381 failed, below the exploratory 1,500 diagnostic. See [the retained failure](CONTROL.md) and [run log](run.log). This test scrambles the second measurement of injected frequency pairs. It does not estimate false positives for the flight search, include timing in the scramble or measure how often the location would pass. An independently coded interval intersection reproduced the decisions on the second shuffled set. All 4,096 injected pairs passed and all reversed or 150 Hz displaced pairs failed. A fit alone has weak discriminatory value here.

## Fixed comparison

Use the same Case 4 maneuver displacement, first chart time 303.5 s, interval 8.027 s, common 145° rotation, unreflected horizontal PCHIP and 1005 witness as the prior local test. The prior first-only allowance of 9.9 Hz reproduces its four residuals to 0.00001 Hz. Here only the height interpolation from 298–317 s changes. This deliberately tests a chosen edge case. No endpoint velocity or acceleration continuity to the outside chart is imposed. Neither this test nor the parent simulation establishes an actual path, pilot response, aircraft capability, equipment state or accepted survey coverage.

| Height inputs | Minimum peak jerk on 32-step grid, no radio | With broad radio and first-only ≤6 Hz | Shared offset only, acceleration cap 8 |
|---|---:|---:|---:|
| Exact | 1.677 | 25.086 | 91.310 |
| ±0.499 ft | 0.363 | 8.346 | 43.099 |

Units are m/s³. Absolute vertical acceleration is below 6 m/s² in the first two columns. Shared-offset-only fits failed at 6 and required relaxing the cap in this grid test. At ±13 Hz neither acceleration cap passed in the tested programs. Infeasibility here concerns a discretized, linearized program with a numerical margin. Witnesses are recomputed with nonlinear radio geometry. There is no claim of a continuous optimum. The 8-step exact-input broad result is 28.308 m/s³. See [all runs](fits.csv). Baseline rows have arbitrary unused offset variables.

The exact broad fit uses a common 71.135 Hz plus 6 Hz on the first burst. Errors reach −27.95 and +17.95 Hz against limits −28 and +18. Worst normalized timing residual is 0.550 or less. Height errors are below 0.00001 ft on exact-input knots. The free endpoint conditions and access to timing and frequency measurements when choosing the curve make this unsuitable as a prediction. Test independently supplied higher-rate vertical velocities and matched restart measurements before treating any phase fit as evidence.

## Replay

[Plan](PLAN.md) 07444d9. Continuous piecewise-linear jerk yields cubic velocity and quartic height. The LP enforces the acceleration bound through quadratic Bernstein coefficients and freezes line-of-sight coefficients at the PCHIP heights. We evaluate the resulting heights and velocities in two radio implementations using shared constants. The saved curves also pass a separate Gauss–Legendre convolution to within 0.000001 in SI units. Run sh replay.sh in a sibling clone with the local Python environment. A clean clone at e6d097c reproduced all nine output files and the failed control. Private only.
