# How much does the Case 04 epoch matter?

**About 0.4 seconds changes the exact-height result by a factor of three.** In both the ±0.5 s and ±2 s searches, the same brackets apply to the infimum peak vertical jerk in m/s³. The lower certificates cover every real time in the larger window. The upper examples are inside the smaller window.

| Chart heights | Prior necessary bound at 303.5 s | New necessary bound | Verified upper | First time s | Shared shift Hz |
|---|---:|---:|---:|---:|---:|
| Exact | 23.85255 | 7.97 | 7.997287 | 303.097 | 65.29635374 |
| ±0.5 ft | 7.85866 | 4.44 | 4.451517 | 303.231 | 67.301319985 |

The shifted solutions still require substantially more jerk than the reference quintic spline (numerical local peak 2.997 m/s³). The reference reaches only 128.301 Hz of the required 132 Hz on a 1/32 s scan. For the entire window, its conservative Bernstein jerk bound of 5.009 is already below the exact-height necessary bound. Neither the supplied epoch nor the new mathematical minimizers have an empirical timing preference here.

## Scope

Fixed Case 04 geometry inherited from markkinbound. Take the two chart epochs t and t+8.027 s with 301.5≤t≤305.5. The satellite epochs are fixed in UTC. Use componentwise horizontal PCHIP of the chart coordinates in nmi ×1852, subtract the final chart position and the markaltcontinue translation in metres, rotate 145° without reflection, and place from 92.4070625 E, −35.8235625 on WGS84. The same rotation gives the assumed local horizontal velocity components. This is the chart convention under test. It omits any drift due to transporting the basis across the surface. The two classical satellite alternatives are linear and cubic Hermite, with the same 112 Hz model bias and a shared fit to both. Observations are 182 and −2 Hz with additive errors [−28,18] Hz, common shift [17,130] Hz and a first-only term [0,6] Hz. Keep all 20 integer heights at 298–317 s, or allow independent half-foot perturbations. Assume absolutely continuous vertical acceleration with magnitude at most 6 m/s² locally and jerk bounded almost everywhere. No exterior seam, force-vector, attitude, terminal-state or statistical preference assumptions.

## Checking the lower bounds

Write the modeled frequency as F=B+c v with vertical velocity v. Subtracting the two observations cancels the common offset. With both ephemerides constrained, even Hermite first minus linear second must reach 184−46−6=132 Hz. Dropping other constraints gives a necessary condition.

[envelope.py](envelope.py) partitions t at every integer crossing for either epoch. Over each subinterval [l,r], interval arithmetic encloses the chart displacement, WGS84 location, tangent basis and vertical coefficients. This uses the pinned markkinbound 140-bit Arb geodesic integrator. Its 768 Taylor steps include componentwise position and velocity remainder radii of 2×10⁻¹³ times step length cubed over 6 and squared over 2, respectively. These follow from the surface normal equation in the markkinbound derivation. Height is within 0.1524+6/8 m of its nominal secant. Both vertical velocities stay negative even after allowing 0.3048+6/2 m/s of secant uncertainty. Therefore a lower bound on each signed vertical coefficient gives an upper bound on its product with velocity.

For burst k, express the signed horizontal contribution as an interval-valued intercept plus an interval vector times the horizontal chart velocity. Freeze the vector at its value for the arbitrary actual t. That velocity is quadratic in the cell. Its deviation from the line joining the endpoint velocities is exactly 4p(1−p) times the midpoint defect, for p=(t−l)/(r−l). Bound the intercept and both endpoint terms from above with the full-cell intervals. Add the positive part of the maximum signed midpoint defect to each. This gives two rational constants U₀,U₁ for the contrast and two common signed vertical coefficients C. The vertical velocity second derivative is bounded by J, so the actual contrast is at most

    (1−p)(U₀+C·v(l)) + p(U₁+C·v(r)) + (|C₁|+|C₂|) J (r−l)² / 8.

Here v(x) denotes the pair of vertical velocities at x and x+8.027. At both endpoints [certify.py](certify.py) uses a separate rational dual certificate to show this upper bound falls below 132 Hz at the proposed jerk ceiling. For integer height weights L and acceleration measure M, three moment equations annihilate unknown initial height, velocity and acceleration. Then C·v = Σ L h + ∫ a dM + ∫ K j, with

    K(s) = Σ Cᵢ(tᵢ−s)₊ − Σ Lᵢ(i−s)₊²/2 − M((s,317]).

Bound height terms by the exact chart plus tolerance times Σ|L|, the acceleration term by 6Σ|M| and the jerk term by J∫|K|. The pinned rational kernel integrates a Bernstein upper enclosure with subdivision. Eligible acceleration masses are spread over centered mesh cells, preserving total weight and bounding total variation by the same sum. The linear optimizer only chooses candidate weights. [Verification](certify.log) checks moments, sign, area, positive endpoint gaps and continuous partition coverage, independently of the mesh. The smallest contrast gaps are 0.000257 and 0.000526 Hz, rounded. The lower bounds are conservative and apply even to trajectories with discontinuous jerk.

## Checking the upper examples

The [exact](exact.csv) and [rounded](rounded.csv) witnesses are local C³ quartics with linearly varying jerk. A 64-per-second grid plus both epochs was optimized and three interior jerk values per second repaired by rational linear algebra. [witness.py](witness.py) independently checks every interval using exact Simpson quadrature of acceleration and its first moment, and a quadratic Bernstein bound on acceleration. Both attain at most 5.9999 m/s². The rounded example uses at most 0.4999 ft. Interval radio evaluation verifies both ephemerides for one shift plus 6 Hz first only. All timing residuals pass the inherited two calibration windows and their combined linear constraints (largest normalized absolute residual below 0.555). [Details](witness.log).

**These are finely tuned mathematical examples.** Frequency slack is just over 0.00048 Hz. Peak change of jerk reaches about 1,024 and 570 m/s⁴, respectively. Requiring 132.101 Hz rather than 132.001 at the same two times raised the numerical 32-per-second objectives to 8.36 and 4.64. A 133.001 Hz stress test produced about 496 and 6.83. Those extra discrete diagnostics have no global lower-bound guarantee. The result depends on the phase freedom and model assumptions. It cannot identify a location, the true timing, oscillator behavior or flight dynamics.

## Reproduction and controls

Run `git clone -q --no-local . ../fresh && cd ../fresh && sh replay.sh && git status --porcelain`. Keep the sibling paths listed in INPUTS. The interpreter defaults to ../../env/bin/python with Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1, pyproj 3.8.0 and python-flint 0.9.0. Without regenerating optimization results, run `../../env/bin/python certify.py` and `../../env/bin/python witness.py` for certificate checks. Plan commit 2e96008 precedes the time scan.

The initial dual-simplex scan returned an indeterminate status at an infeasible-looking point. The permanent scan uses the interior-point solver and requires explicit success or infeasibility. Empty [scan](scan.csv) entries only concern the finite family. [Controls](controls.log) include 8,320 cubic injections across every coverage cell, 1,664 at adversarial phases and acceleration boundaries, three altered certificates and the archived 303.5 s reference contrast. [Radio injections](sweep.log) recovered 8,192 randomized signals and rejected all reversals. The broad gate accepted 2,617 and 2,651 out of 4,096 scrambled pairs per ephemeris, confirming poor specificity before time selection. The wider search offers additional opportunities to fit unrelated data. No external actions.
