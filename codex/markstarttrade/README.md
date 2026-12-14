# Startup correction versus rapid changes in vertical acceleration

**At a fixed instant the apparent need for abrupt motion depends on the first-burst correction.** Holding peak jerk at 3.155 m/s³ requires roughly 9.30 Hz with exact simulation heights or 7.15 Hz with half-foot rounding. This is the change between the two startup corrections. Their common level remains free. The 3.155 number is a scale comparison with a fitted spline, not a measured aircraft limit. There is no matched historical calibration to choose the correct row. No location evidence follows.

| Maximum vertical jerk (m/s³) | Minimum extra first correction (Hz), exact heights | Minimum extra first correction (Hz), ±0.5 ft |
|---:|---:|---:|
|2|9.626–9.630|7.699–7.702|
|3.155|9.301–9.304|7.152–7.156|
|6|8.563–8.567|6.433–6.437|
|8|8.145–8.150|5.968–5.972|
|24|5.985–5.992|3.562–3.577|

Intervals are outward-rounded brackets from a mathematical lower bound and a **numerical** feasible example. They are not statistical uncertainty. Peak jerk refers to an almost-everywhere bound on the derivative of continuous, Lipschitz acceleration. [Complete results](refined.csv) include all sixteen combinations. Each trajectory in [results](results.csv) optimizes the pair that it is then tested against. Every frequency optimum at the finer grid sits within about 0.001 Hz of the assumed opposite residual edges. No robustness to other epochs, position choices, projection changes, common-correction calibration or modified error rules is implied.

[Plan](PLAN.md) 6004862 and [extension](EXTENSION.md) 4e1f395. Freeze Case 4, the earlier 145° placement, unreflected horizontal interpolation, 303.5 and 311.527 s and local vertical acceleration cap 6 m/s². For a shared correction, the contrast of the two predicted frequencies plus the first-only term must reach 138 Hz because the observed contrast is 184 and the two permitted errors can differ by 46. Use the [interval geometry and continuous certificates](../../markkinbound/src/README.md) on the first Hermite and second linear predictions, both required under the common model. Subtract J times the integral bound on the jerk kernel from the required contrast after accounting for the other terms. First reuse every applicable archived certificate and then optimize new multipliers at fixed J. Recheck their moments and integral bounds with rational arithmetic. Independently approximate the absolute kernel integral by splitting at quadratic roots. Archived and new bounds retain the stronger result. The bounds cover the stated model, including chart velocity convention. [Projection sensitivity](../../marktransport/src/README.md) can exceed the numerical fit margin.

The upper examples use piecewise linear acceleration, both ephemerides and timing calibrations, and a common correction between 17 and 130 Hz. Each example uses the same fitting data and permits different corrections between rows. Check nonlinear frequency and timing, exact-in-polynomials Gaussian quadrature up to numerical error, knot heights and acceleration slopes. Upper examples are floating-point witnesses. No claim of a globally spliced trajectory. The earlier [splice](../../marksplice/src/README.md) concerns a different witness. [Calibration limits](../../markclockdata/src/README.md) and the [prior shuffle failure](../../markaltjoint/src/CONTROL.md) still apply.

All 4,096 synthetic integrals and feasible injections passed. All disjoint pairs failed. 1,999 of 4,096 shuffled pairs survived, so these intervals provide no specificity for selecting a site. The clean clone at 7a903ad reproduced all 20 outputs including all sixteen numerical curves. Run sh replay.sh from a sibling clone with the pinned local inputs. Private only.
