# How much first-burst correction survives a four-second time search?

**At most 6 Hz cannot fit either height convention** when peak vertical jerk is at most 3.155 m/s³, acceleration magnitude at most 6 m/s² and the rest of this shared model is fixed. Even allowing half a foot per sample and all three velocity conventions tested here leaves a minimum 0.801 Hz shortfall. The 3.155 figure is a comparison scale. No empirical aircraft jerk limit or oscillator calibration is assumed.

| Horizontal velocity convention | Exact heights, minimum extra Hz | Independent ±0.5 ft, minimum extra Hz |
|---|---:|---:|
| Rotated chart components as local velocity | 8.479733–8.482512 | 6.805129–6.810101 |
| Derivative of WGS84 surface placement | 8.479807–8.484633 | 6.805200–6.812228 |
| Derivative including height above ellipsoid | 8.475927–8.480761 | 6.801326–6.808364 |

Each pair is an outward-rounded mathematical lower bound and a verified feasible upper value. Each velocity convention can have its own correction and shift. The lower bounds cover t=301.5 through 305.5 s continuously. Both upper examples lie within 303.0–304.0 s, so both time windows have the same brackets. With the original chart convention, fixing t=303.5 had required about 9.30 or 7.15 Hz respectively. Freeing time saves about 0.82 or 0.34 Hz. The projection variants have smaller effects. These arithmetic bounds assume the specific inputs and model conventions. They are unrelated to statistical confidence in a location or event.

## Scope

Keep the marktimesweep Case 04 trajectory placement. Interpolate horizontal chart components separately by PCHIP, convert nmi to metres, subtract final chart coordinates and the pinned markaltcontinue translation, rotate 145° without reflection, and map from 92.4070625° E, −35.8235625° on WGS84. The two chart times are t and t+8.027 s. UTC burst times and the satellite states are independent of t. Keep the 112 Hz model bias. Require both Hermite and linear orbit alternatives to admit the same motion, common shift between 17 and 130 Hz and nonnegative first-only extra correction δ. Each observed 182 and −2 Hz burst allows additive error in [−28,18] Hz. Use the two inherited timing calibrations and their joint residual checks. The interval 298–317 s provides 20 integer-second heights. Allow absolutely continuous vertical acceleration with the stated derivative bound almost everywhere. There are no exterior derivative or seam constraints. Different geometry, satellite prescriptions, error bounds, basis interpretation and joint-offset rules require fresh analysis.

## Lower certificates

Subtracting the observations gives F₁−F₂+δ ≥ 138 Hz because errors can differ by at most 46 Hz. Use Hermite first and linear second, a necessary pairing under the shared-offset requirement. Omitting remaining inequalities and absolute timing only relaxes the lower-bound check. [lower.py](lower.py) covers the entire time window with 48 or 50 cells split at both sets of PCHIP knots and adaptively subdivided. [project.py](project.py) extends the pinned marktimesweep frequency envelopes. The WGS84 Taylor integrator and geodesic remainder, secant envelopes, polynomial velocity defect and continuous jerk kernels are documented in [marktimesweep](../../marktimesweep/src/README.md) and [markkinbound](../../markkinbound/src/README.md).

For each cell of length d, use signed lower coefficients C for the two negative vertical velocities. Bound nonvertical frequency contrast by linear interpolation of two endpoint upper values U, including the quadratic horizontal velocity midpoint defect. Each velocity differs from endpoint interpolation by at most Jd²/8. For each convention the necessary correction throughout that cell is at least

    138 − max over endpoints (U + upper bound on C·v) − J d² Σ|C| / 8.

The upper bounds on C·v use exact rational height and acceleration multipliers eliminating initial height, slope and acceleration. Their remaining jerk kernels are integrated with absolute Bernstein upper bounds. A gridded LP finds weights but imposes no discretization on the tested motion. [cert.json](cert.json) contains the weights. The verifier checks moment cancellation and gapless coverage and takes the worst endpoint and cell for each convention.

### Transporting a chart velocity

Write X(s) for the unit-speed geodesic, U=X′, D=diag(1,1,(1−f)⁻²) with WGS84 flattening f, N=|DX|, n=DX/N and E=n×U. The geodesic satisfies U′=−n(U·DU)/N. An azimuth variation Z=∂X/∂θ stays tangent and perpendicular to U, since d(U·Z)/ds=0 by unit speed and normal acceleration. Choose positive rotation from east toward north. Then Z=gE with g(0)=0, g′(0)=1. Differentiate U′ with respect to θ and project on E. Using E′=−n(U·DE)/N gives

    g″ = −κ g,    κ = ((U·DU)(E·DE)−(U·DE)²)/N².

By positive definiteness and the ellipsoid dimensions, 0≤κ≤(1.01/6350000)². Up to the first possible zero, concavity gives g(s)≤s and integration gives g(s)≥s−κmax s³/6. This excludes a zero through 100 km. At displacement length L, the radial velocity maps to U and the transverse velocity maps to (g(L)/L) E, using the resulting interval containment. For altitude h and surface velocity V, add h(DV−n(n·DV))/N. Vertical motion v n remains separate. Apply the resulting horizontal velocity to both Doppler and compensation terms.

## Upper witnesses and controls

[upper.py](upper.py) searches phase and maximizes the relevant contrast on a mesh. [curves.py](curves.py) converts the selected vertical trajectories to exact rational piecewise cubics. Two interior acceleration coefficients per second repair the height and velocity moments. The verifier checks the Hermite integrals, all knot heights, acceleration cap and slopes, and the full timing and frequency gates with 140-bit Arb enclosures.

* [Exact heights](exact.csv) at t=303.177734375 s use a chart-model shift of 65.323735056 Hz.
* [Rounded heights](rounded.csv) at t=303.2900390625 s differ by up to 0.499995 ft with a shift of 67.808654890 Hz.
* The shared residual margins are about 0.00025 Hz. These optimized witnesses are highly sensitive. Acceleration is continuous and jerk may jump. [All corrections](fits.json).

[Controls](controls.log) include 6,272 local cubic pairs under all three mappings, 8,192 independently differenced geocentric velocities with cyclic negatives, three altered certificates, the fixed-time regression and 4,096 radio injections. All reversals failed. Of the shuffled radio pairs, 2,540 passed, so the gate offers poor specificity. The initial independent reference accidentally rotated the chart before componentwise PCHIP. That calculation fell outside the frequency enclosures. The corrected operation order matches all six witnesses. The original order remains a permanent negative control, with discrepancy reaching 0.00254 Hz, exceeding the fitted margins.

## Offline reproduction

The [precommit](PLAN.md) is 3bc1adb. Keep pinned sibling inputs available. From this directory run `git clone -q --no-local . ../fresh && cd ../fresh && sh replay.sh && git status --porcelain`. Defaults use ../../env/bin/python, Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1, pyproj 3.8.0 and python-flint 0.9.0. To recheck the saved certificates and curves without solving the phase search, run `../../env/bin/python lower.py` and `../../env/bin/python curves.py`. Private calculations only.
