# Case 04 vertical interpolation, ten terminal heights

Private mathematical sensitivity check. Only the final ten one-second height samples of Case 04.csv were used, times 444–453, after [precommit](PLAN.md). The last sample is 484 ft = 147.5232 m. The 691→484 ft last difference gives −63.0936 m/s averaged over a second. It is not the terminal vertical velocity. Rounding is a sensitivity test, with each sample independently allowed within ±0.5 ft.

**A one-second continuation at the terminal acceleration can still admit a minimum above 10 m.** In this idealized projection the critical jerk lies between 2.96 and 2.97 m/s³ with exact heights, and between 2.18 and 2.19 m/s³ with rounding. Enlarging the jerk limit preserves all earlier feasible trajectories. The upper and lower limits below bracket the *best* attainable minimum. Other trajectories satisfying the same samples fail at every listed limit. Negative heights are mathematical extrapolations only.

| Maximum absolute jerk, m/s³ | Exact best minimum, m | Rounded best minimum, m |
|---:|---:|---:|
| 1 | −27.816 to −27.791 | −13.655 to −13.647 |
| 1.5 | −13.809 to −13.785 | −1.628 to −1.618 |
| 2 | −3.402 to −3.374 | 7.285 to 7.295 |
| 2.5 | 4.343 to 4.376 | 13.899 to 13.909 |
| 3 | 10.379 to 10.409 | 19.053 to 19.070 |
| 4 | 19.438 to 19.459 | 26.871 to 26.892 |
| 5 | 26.222 to 26.249 | 32.843 to 32.859 |

[Verified intervals](cert.csv) and [exact witnesses](rational.csv). Terminal motion is upward positive with |a+g| ≤ 2.5g, g = 9.80665 m/s², so a ranges from −3.5g to +1.5g. Acceleration is continuous, Lipschitz with constant J, and may change slope within each sample interval. This does not constrain horizontal force, speed, aerodynamic response, structure or attitude. Neither the altitude datum nor actual future controls have been established. The thresholds describe a model with a fixed hold, without assigning physical likelihood.

## Value of extra observations

At J=3 the two exact samples alone permit terminal v from −80.255 to −55.739 m/s, using the last average plus one half of any constant allowed acceleration. The acceleration range then fills the entire cap. The numerical outer ranges at 16 cells per second, rounded outward, show strong improvement from a third sample, with smaller further gains from the final ten.

| Sample model | Vertical velocity m/s | Acceleration m/s² | Best lagged minimum upper estimate m |
|---|---:|---:|---:|
| 3 exact | −60.132 to −58.130 | 4.924 to 10.926 | 12.265 |
| 10 exact | −60.071 to −58.226 | 5.047 to 10.733 | 10.409 |
| 3 rounded | −60.742 to −57.520 | 4.314 to 11.536 | 19.289 |
| 10 rounded | −60.741 to −57.533 | 4.317 to 11.511 | 19.070 |

The ten exact sample velocity range is about 8% narrower than for three, versus under 1% with rounding. [Full terminal extrema, no-lag controls and lagged heights](mesh16.csv) give both attainable and relaxed extrema for every tested cap. Marginal extrema need not coincide. The two-sample relaxation can slightly exceed the exact velocity limits because it relaxes integration within a cell. A diagnostic 0.1 g/s exact case has no witness at 16 cells, so the relaxed values alone cannot establish feasibility. Fixed jerk within each full second of recorded history is a much narrower model. [That restriction](mesh1.csv) at J=3 gives about 5.68 m best lagged minimum for exact heights, below 10 m. No-hold best minimum at J=2 with exact samples is about 10.56 m, compared with −3.39 m under the one-second hold.

## Checks and bounds

For cell length d and endpoint accelerations a,b define Δ=b−a, V=v₁−v₀−d(a+b)/2 and Y=h₁−h₀−d(v₀+v₁)/2+d²Δ/12. The inner LP uses |Δ|≤Jd and V=Y=0, exact for constant jerk on each cell. For the outer LP write jerk j(u) on normalized cell time 0≤u≤1. Then V=d²∫(1/2−u)j(u)du, Y=d³∫(1/12−u/2+u²/2)j(u)du. Integrating absolute weights gives |Y|≤Jd³/(18√3). Likewise ±V+zdΔ/2≤Jd²(1+z²)/4 for z in −1,−0.5,0,0.5,1. These inequalities remain necessary for arbitrary admissible subcell variation.

After lag L, the maximal acceleration trajectory is min(1.5g,a+J(t−L)₊), pointwise optimal for height at all times. Its minimum occurs when velocity reaches zero. Height at each fixed future time is concave in the terminal state. Its tangent globally bounds the minimum from above. The LP optimizes the joint state with these supporting planes. [Verification](verify.py) regenerates a fixed-time upper plane and rationalizes nonnegative LP dual weights. It checks the resulting inequality with fractions, relaxing 1/(18√3) to 0.0321. Remaining free-coefficient errors use absolute variable bounds of 10,000, conservative because one-second differences are below 126 m/s, |a|<35, elapsed time ≤9 seconds and |h₀|<1,005 m. The lower witness adjusts two acceleration nodes per second with equal opposite changes, correcting height without changing velocity, and checks every sample, jerk, force and integrated step as fractions. A bracketed zero-velocity root gives an error under 10⁻¹⁵ m on the continuation. The adverse column gives separate feasible examples. Only the one-second ten-sample brackets in cert.csv receive these arithmetic checks.

## Reproduce

Use `git clone -q --no-local . ../replay`, then `cd ../replay && sh replay.sh && git status --porcelain`. The sibling pinned archive in [INPUTS](INPUTS) must remain in place. GEO selects Python 3.12.13 with NumPy 2.5.5 and SciPy 1.18.1. [Controls](controls.py) check 8,192 subcell injections, 46 shuffled survivors, zero survivors after a larger perturbation, 4,096 continuation and tangent checks and 24 synthetic LP comparisons. An alternate solver without presolve handles uncertain solver status. Mesh 1, 4 and 16 run before arithmetic verification. Results remain private.
