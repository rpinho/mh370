# Necessary vertical jerk in one fixed Case 04 geometry

Private mathematical sensitivity test. The two velocities, heights and accelerations at 303.5 and 311.527 seconds are all free. The horizontal motion, epochs and error model stay fixed. For a shared fit under **both** satellite interpolants, the following numbers are certified **lower bounds** on peak absolute vertical jerk in m/s³.

| Local acceleration cap, m/s² | Exact integer-second heights | ±0.499 ft | ±0.5 ft |
|---|---:|---:|---:|
| 6 | 23.85255 | 7.87806 | 7.85866 |
| 8 | 16.43769 | 7.18255 | 7.16720 |
| None | 15.17178 | 7.18046 | 7.16510 |

For the cap of 6, the earlier exact C³ splice in marksplice reaches 25.08601 over the local window. This brackets the exact optimum within about 5.2% of the lower bound. The earlier ±0.499 ft numerical curve from markaltjoint reaches about 8.346. Both give a worst-case contrast of 132.100 Hz on reevaluation. A common first-only 6 Hz term admits a shared offset of about 71.09–71.18 Hz for the exact splice. These witnesses demonstrate why relaxing the jitter in heights matters. The old 18.819 bound presupposed fixed burst heights and velocities.

A shared fit across orbit models is a strong assumption. If each model is fitted separately, the corresponding bounds at 6 m/s² for exact heights and ±0.5 ft are 20.83436 and 6.53108 for linear, 21.56987 and 6.86555 for Hermite. No result extends to a continuous family of other satellite trajectories, arbitrary horizontal transports, shifts in phase or larger startup changes. The local acceleration cap is an assumption about the vertical coordinate only. It fails over the entire chart for exact heights, as the 450 s second difference alone reaches 8.8392 m/s². No empirical ceiling on jerk is inferred.

## Frequency inequality

Use 20 observations from 298 to 317 seconds in the archived Case 04.csv. Coordinates use componentwise horizontal PCHIP in chart seconds, 1852 m per nmi, subtraction of final chart coordinates and the supplied markaltcontinue terminal translation, unreflected rotation by 145° and WGS84 direct placement from 92.4070625 E, −35.8235625. Horizontal derivatives use rotated chart components as local east/north velocities. The chosen geometry is inherited. The predicted frequency F = B + c v includes the 112 Hz bias and the fixed markradio15 link and orbit constants. If observations 182 and −2 Hz equal F plus common offset, errors in [−28,18] and a first-only 0–6 Hz term, any fit requires F₁−F₂ ≥ 184−46−6 = 132 Hz. The same offset for both ephemerides means each first prediction must meet that contrast with each second prediction. Hermite first and linear second give the strongest result. Timing, absolute frequency and any upper contrast constraints can only further restrict a fit.

For each burst a fraction d through a second, linear height interpolation has error ≤ E+A d(1−d)/2, by bounding the second derivative by A and endpoint uncertainty by E=0.1524 m. The velocity differs from the observed secant by ≤ 2E+A(d²+(1−d)²)/2, by integrating the velocity difference. Both velocities stay negative. For the uncapped result, suppose J ≤ 32, since larger cases already exceed all tabulated bounds. Triangular averaging of acceleration centered at each interior integer gives its true second height difference. The nearest interior integer is within one second of any point, and the triangle's mean absolute displacement is 1/3. Hence A ≤ 4.8768 + 4E + 32(1+1/3) < 60 suffices for the radio envelope alone.

[radio.py](radio.py) uses 140-bit Arb intervals to enclose B and c with these height ranges. The geodesic step is justified in ambient ECEF coordinates. For unit speed U=X′, D=diag(1,1,(1−f)⁻²), n=DX and q=U·DU, surface normal acceleration gives X″=−q n/|n|². Here |n|≥6.35×10⁶ m, q and |n′|≤1.01 and |q′|≤2(1.01)²/(6.35×10⁶). Differentiation bounds |X‴|≤5(1.01)²/(6.35×10⁶)² < 2×10⁻¹³. Each of 768 steps encloses X and U with the respective Taylor remainder balls. Final component radii are below 9 mm. Negative vertical velocities allow the one-sided relaxation C·v ≥ D₀ with C=(c₁ lower, −c₂ upper) and D₀=132−B₁ upper+B₂ lower. The stored intervals include rational outward rounding.

## Continuous-time certificate

Assume absolutely continuous vertical acceleration with |a′|≤J almost everywhere. Let L weight integer heights and M be a signed measure weighting acceleration in the same window. The identities ΣL=0, ΣtL=ΣC and Σt²L/2 + ∫dM = ΣtC remove all initial height, velocity and acceleration terms. Twice integrating a and interchanging integrals gives

    C·v = Σ L h + ∫a dM + ∫K(s) a′(s) ds
    K(s) = Σ Cᵢ(tᵢ−s)₊ − Σ Lₖ(k−s)₊²/2 − M((s,317]).

Consequently J ≥ (D₀−ΣL H−εΣ|L|−AΣ|M|)/U, for any upper bound U on ∫|K|, nominal heights H and height tolerance ε in metres. Without a fixed acceleration cap, M is zero.

[optimize.py](optimize.py) finds candidate weights via linear programming on a grid with piecewise constant jerk. The grid constrains this search only. Multipliers are rounded and three weights corrected by rational Lagrange moments. [kernel.py](kernel.py) independently verifies exact annihilation and integrates the continuous kernel using fractions. M either consists of point masses, or spreads each mass having neighbors one mesh step either way uniformly over a centered cell one step wide. This conserves total weight and bounds variation by the same sum of absolute masses. Both options are valid. The smaller certified area gives the stronger inequality. On each open interval, K is quadratic. Its absolute integral is at most interval length times the mean absolute Bernstein coefficient by positivity of the basis. Eight recursive subdivisions reduce excess on mixed-sign cells. Every candidate uses exact rational arithmetic after the radio envelopes. A regression guard rejects floating-point contamination from integer division. In [bounds.csv](bounds.csv) use the downward rounded lower column. The discrete lp column is a search diagnostic. A cap of zero denotes no cap.

## Controls and reproduction

[regression.log](regression.log) records 49,152 direct comparisons against pyproj and an independent frequency calculation, 8,192 propagated trajectories checking the two kernel identities with scrambled jerk negatives, two corrupt certificates, and 4,096 injected frequency pairs. Reversals all fail but **3,369 of 4,096 shuffled pairs pass the one-sided contrast**. The earlier broad full gate also failed its specificity diagnostic, rejecting only 1,381 of 4,096 shuffled pairs. Neither gate supports location inference. The subject here is a necessary condition for one supplied geometry.

From this folder run `git clone -q --no-local . ../fresh && cd ../fresh && sh replay.sh && git status --porcelain`. Keep siblings listed in INPUTS. The local interpreter is ../../env/bin/python with Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1, pyproj 3.8.0 and python-flint 0.9.0. No network. For a solver-free exact check of [duals.json](duals.json) given [radio.json](radio.json), run `python3 kernel.py` with the standard library. The precommit is [PLAN.md](PLAN.md).
