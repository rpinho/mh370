# Spatial sensitivity of a fixed radio example near 1005

**Timing constrains the cross-arc direction much more strongly. The radio pair gives little leverage for distinguishing nearby points along the arc.** For the frozen example a shift of 120 m along the first timing contour changes the modelled frequencies by at most 0.00090 Hz and the times by at most 0.000116 μs at the two tested endpoints. All 34 image witness centers within 120 m pass. A strict frequency cutoff still rejects most distant points because two predictions were fitted to within 0.05 Hz of opposite edges under different satellite models. The passing set is highly sensitive to the exact choice of edges. No preferred location follows.

## What was fixed

The [plan](PLAN.md) and initial [input hashes](INPUTS) preceded measurements in commit e3fdc59. Freeze the supplied 1005 example at 92.4070625° E, 35.8235625° S. Read height and velocity directly at seconds 303.5 and 311.527 in markaltjoint's broad_0_6.csv and common 71.1353163 Hz plus first-only 6 Hz from fits.csv. Use the exact-height case, 32 steps per second. Keep the Case 4 horizontal PCHIP, previous continuation endpoint, 145° clockwise rotation and WGS84 projection fixed. Translate the endpoint, recalculate the two radio locations and local frames, and retain east/north velocity components at each location. No parameter or trajectory was refitted.

[model.py](model.py) computes horizontal cubic coefficients, ellipsoid positions, velocity projections, satellite states and both timing and frequency predictions independently. The same raw inputs, constants, model prescription and geodesic library are shared with the original. Require both Hermite and linear satellite models, both specified timing calibrations including individual and combined residual limits, and each observed-minus-predicted frequency residual between −28 and +18 Hz inclusive. The residuals are (+17.9500, −27.7242) Hz for Hermite and (+17.6450, −27.9500) Hz for linear at the anchor. Worst standardized timing magnitude is 0.549262.

## Directional response

The positive normal points southeast, increasing first Hermite timing. The positive tangent points northeast. Coordinates are kilometers in a geodesic chart centered on the anchor. Hold first Hermite timing fixed by solving a small normal correction at each tangent coordinate s. Then add n in the original normal direction. Thus s approximates distance along the contour. It is a projected coordinate. A constant sea-level range through the anchor and a geodesic tangent serve as separate checks. The contour crosses the frozen model prediction of 18,370.37 μs, distinct from nominal sea-level 18,400 μs.

| Hermite prediction | Along per km | Across per km |
|---|---:|---:|
| First timing, μs | 0 by construction | +5.20846 |
| Second timing, μs | +0.000963 | +5.20943 |
| First frequency, Hz | −0.007122 | +0.044914 |
| Second frequency, Hz | −0.007442 | +0.073250 |
| Second minus first frequency, Hz | −0.000321 | +0.028336 |

[Directional calculations and robustness checks](scan.log) include both satellite choices, east/north derivatives and steps from 5 to 500 m. Maximum derivative sensitivity to step size was under 0.000000014 in tabulated units. Scaling rows by timing widths (63,43) or (94,30) μs and frequency half-widths (23,23) Hz gives largest/smallest singular value ratios of about 327 or 406. Those are descriptive and depend on scaling. Both timings mostly repeat one direction and both frequencies move together along the contour. On the 3,600 tested directions at radius 120 m the largest change was 0.626 μs or less and below 0.009 Hz. At 200 km the linear approximation can err by 16.71 μs or 0.186 Hz. [Nonlinear tests](circles.csv) use direct predictions.

| [Section](cuts.csv) | Timing pass in km | Joint pass in km |
|---|---:|---:|
| Normal at s = 0 | −3.478 to +6.959 | −1.113 to +0.683 |
| First timing contour | full tested ±200 | −6.720 to +7.013 |
| Geodesic tangent | full tested ±200 | −6.685 to +7.038 |
| Sea-level range through anchor | full tested ±200 | −7.177 to +7.310 |

Allowing simultaneous shifts in both coordinates makes a large difference. At s = −25 km, n from −3.474 to −1.849 km passes. At s = +25 km, n from +2.867 to +3.235 km passes. The [sampled grid](sweep.csv) admitted 15,318 of 1,922,801 points with s from −40.75 to +31.25 km. Separate bisections of the lower and upper constraints detected a strip narrower than the 25 m mesh at s = −41 km, now a permanent test. [Estimated limits](edges.csv) are −41.133 and +31.396 km. The southwest end is limited by combined timing and the linear second frequency, the northeast by first Hermite and second linear frequencies. [Post-measurement tests](FOLLOWUP.md) verified monotonicity at every normal grid step and tested 0.1 km on each side of both ends. There is no proof between samples or outside the tested domain.

## Why the narrow cuts do not establish geographic precision

[All image witness centers](witness.csv) were counted separately using the archived 1005 spans at their native cell centers. The counts measure transfer across this irregular set. Its shape and the anchor's proximity to the edge matter. This denominator differs from the unrestricted grid. The centers are neither independent observations nor an area-weighted sample.

| Conditions | Passing centers out of 1,202,534 |
|---|---:|
| Both timing models alone | 757,002 |
| Joint, Hermite satellite alone | 191,436 |
| Joint, linear satellite alone | 16,899 |
| Joint, both satellites | 16,899 |
| Both, frequency edges moved inward by 0.05 Hz | 0 |
| Both, frequency edges moved outward by 0.05 Hz | 39,679 |
| Both, frequency edges moved outward by 1 Hz | 757,002 |

The nearest rejected witness is 0.685 km away. The farthest accepted witness is 11.019 km away at 92.5093625° E, 35.7695625° S. [Examples](examples.csv) use total normal coordinate before subtracting the contour correction. [Gate sensitivity](sensitivity.csv) keeps offsets and trajectory fixed throughout. At ±0.05 Hz the original fit margin and rounding matter, and a ±1 Hz change is small relative to the 46 Hz permitted interval. On the first timing contour alone widening by 1 Hz extends the passing interval to −144.5 through +143.9 km.

## Controls, limits and offline replay

[Control results](controls.log) compare 8,192 off-center injections to the archived implementation. Maximum discrepancies were below 0.000000001 μs and 0.000000000001 Hz. All injected east/west timing signs and deliberately in-band pairs passed. Reversed frequencies, a 47 Hz offset and a 120 μs timing shift were rejected. Independently shuffling the second in-band frequency retained 8,192/8,192 because the gates are separable. Random location substitutions passed 187/8,192 times and second-burst substitutions passed 186/8,192 under the chosen synthetic design. These controls test code and susceptibility to pair mixing. They cannot estimate a real search false-positive probability. [Alternate calculations](challenge.log) independently recount all centers using the original radio functions after the primary scan.

This is a retrospective, preselected trajectory and clock with a short vertical curve optimized to the same observations. Startup offsets, the altitude and orientation assumptions, the fixed projection, satellite prescription and the chosen gate widths are conditional inputs. No calibrated noise model, prior, complete physical trajectory, ground truth, coverage status or aircraft identification is implied.

Run `PYTHON="$PWD/../../markoperator/src/.reg/bin/python" sh clone.sh` from this folder in the private workspace. The clone links only hashed local inputs under a separate ignored replay directory. Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1, pyproj 3.8.0. The clean clone at 0e5dbe0 reproduced all 11 output hashes and left the checkout clean. No publication or contact.
