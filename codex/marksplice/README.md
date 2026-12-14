# Case 04 vertical splice

**The broad exact example can be extended through all 454 chart heights with continuous velocity, acceleration and jerk.** Its two fitted burst states survive the splice unchanged. The rapid acceleration changes remain necessary even after removing endpoint freedoms. This is a mathematical continuation of a selected radio fit. Whether an aircraft could follow it remains unresolved.

The [private precommit](PLAN.md) fixed the broad input, reference spline, seams and local acceleration limit before inspection. Inputs are the archived Case 04.csv heights in ft and the saved [broad exact curve](../../markaltjoint/src/broad_0_6.csv), pinned in [INPUTS](INPUTS). No new radio fitting or location search. The model's horizontal assumptions, timing and startup terms are unchanged. The original [failed specificity control](../../markaltjoint/src/CONTROL.md) still applies. This result does not make that case predictive.

## Witness

[exact.csv](exact.csv) stores rational knots in seconds, metres and successive SI derivatives. Between 288 and 327 s interpolate jerk linearly and integrate three times. On each one-second interval outside that window use the unique polynomial of degree at most seven matching height, velocity, acceleration and jerk at both ends. A degree-five interpolating spline through the whole chart supplied those exterior derivatives. Rounding those derivatives to ten decimals enabled exact rational arithmetic. Its degree-seven representation differs from the nominal quintic at the sampled checks by under 4×10⁻⁹ in each of the four quantities.

| Seconds | Source | Absolute acceleration upper bound m/s² | Peak absolute jerk m/s³ |
|---|---|---:|---:|
| 288–298 | New bridge | 6 | 9.74743 |
| 298–317 | Supplied curve with rounding repair | 6 | 25.08601 |
| 317–327 | New bridge | 6 | 12.80082 |
| Outside | Rounded reference derivatives | 10.482 | ≤8.066 |

All four seams match through the third derivative. At 303.5 and 311.527 s the stored decimal values of all four variables are exact, as are all chart heights. Tiny discrepancies in the supplied decimal curve prevented treating every printed knot as exact. The local repair changes intermediate heights by at most 7.8×10⁻⁸ m and jerk by under 0.000131 m/s³. This is a new curve closely following the printed one. [Repair sizes and peaks](stats.csv). The local cap of 6 m/s² cannot hold for the full chart. The second difference centered at 450 s alone forces at least 8.8392 m/s² somewhere between 449 and 451 s.

## Could another smooth interpolation reduce the peak?

Hold the same burst height and velocity, the two bracketing chart heights and the local absolute acceleration cap of 6. The following [necessary jerk bounds](bounds.csv) apply even if all other samples and both outer seams are ignored.

| Burst time s | Free burst acceleration, m/s³ | Fixed burst acceleration, m/s³ |
|---:|---:|---:|
| 303.500 | ≥18.81926 | ≥24.99332 |
| 311.527 | ≥18.64137 | ≥24.64310 |

For signed offset e from a burst to either neighboring sample, set d=|e| and B=2(h(t+e)−h(t)−ev(t))/d². This is the average of acceleration against weight 2(d−u)/d² on 0≤u≤d in that time direction. With acceleration a at the burst and jerk bounded by J>0 the largest possible B uses min(6,a+Ju). Integration gives U(a)=a+Jd/3−max(0,a+Jd−6)³/(3d²J²). Thus −U(−a)≤B≤U(a) on each side. Since U is nondecreasing, the two sides restrict the same a to two intervals. The verifier uses rational bisection with outward rounding and direct piecewise integration to check that these intervals are incompatible at the quoted lower bounds. This argument does not exclude a different radio fit with other burst heights or velocities.

For scale the reference quintic sampled at 64 Hz over 288–327 s has peak jerk about 3.155 m/s³. The witness changes jerk very rapidly, reaching about 1,605.5 m/s⁴ in the original interval. Even without prescribing a particular interpolation, keeping the two supplied burst accelerations and jerks requires jerk Lipschitz constants of at least 89.19 and 100.26 m/s⁴ respectively. In the direction of falling acceleration the initial slope −|j| forces a drop of at least j²/(2S) over |j|/S for Lipschitz limit S. This must fit inside the available margin a+6. Both test intervals lie within the neighboring samples. No flight-specific response model, force vector, attitude or empirical jerk ceiling was assumed. Continuity by itself permits extremely fast changes.

## Reproduction

Run `git clone -q --no-local . ../replay`, then `cd ../replay && sh replay.sh && git status --porcelain`. Keep the pinned sibling files in place. GEO selects Python 3.12.13, NumPy 2.5.5 and SciPy 1.18.1. No network. The independent arithmetic checks in [verify.py](verify.py) require only the standard library and the saved inputs and outputs.

[LP sensitivity](scores.csv) includes mesh size and alternate seams 302 and 313. The primary 32-cell-per-second bridges enforce the acceleration bound using quadratic Bernstein coefficients with a 0.00001 m/s² margin. They minimize maximum absolute jerk within that discrete family. A coarse alternate solve failed the integration tolerance before equation scaling, so all solves now check quadrature residuals explicitly. [Exact repair](exact.py) corrects three interior jerk values between successive mandatory knots to enforce three independent moment constraints. [Checks](checks.log) independently verify all local recurrences with exact Simpson quadrature, all exterior endpoint derivatives using Bernstein differences, and interval upper and lower bounds. [Controls](controls.py) cover 8,192 synthetic steps at five durations with shuffled and mistimed negatives, 16 positive and 16 impossible bridges, and 4,096 analytic ramp integrals. [Output hashes](OUTPUTS).
