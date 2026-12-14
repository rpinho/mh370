# Terminal radio changes in ten end-of-flight simulations

Private referee, 13 December 2026. The observed frequency change **can occur in five simulations, but only with little recorded flight left**. This is a test of a radio model against one-second simulation files. There is no aircraft telemetry in those files and no new evidence of wreckage or of search coverage.

## Results

* The final request and acknowledgement measured 182 and −2 Hz, 8.027 s apart. The simulated **difference alone** crosses 184 Hz for cases 3, 4, 5, 6 and 10. This holds for any common heading rotation or reflection, either branch of the first timing arc and any fixed latitude 25–39°S in the model below. The phase depends on heading and geometry. It says nothing about matching individual frequencies, the second timing, alignment to fuel exhaustion, or an actual flight path.
* With 500 μs tolerance on the first timing and Hermite ephemeris, cases 1, 2, 7, 8 and 9 cannot exceed **71.23 Hz** across the five interpolants. The most generous paired restart and noise assumptions still require 132 Hz. In any case with ≥496.75 s of recorded continuation the change cannot exceed **115.47 Hz**. This rises to 121.42 across tests that change the simulated separation to 7, 8 or 9 s. At 7 s case 5 loses the guaranteed crossing. Its bounds straddle 184.
* For 8.027 s, a change ≥132, ≥152 or ≥184 requires ≤171.973, ≤136.473 or ≤135.473 s of recorded continuation after the second burst, respectively. These are outer bounds. The previous long recovery examples need ≥556.756 s. Even the weakest differential screen leaves at least 384.78 s unrecorded. The 496.75 s comparison allows a hypothetical 60 s tail. No file ends at zero altitude.
* **Additional check after the planned differential test.** Fix the net reference calibration at 112 Hz and allow any nonnegative warm-up. At ≥496.75 s remaining, predicted second frequency is at least **82.55 Hz** across these interpolants and both ephemerides, or 54.55 with the worst −28 Hz noise, versus −2 measured. With that calibration and the differential screen, the 132 Hz cases have ≤144.973 s left. A sufficiently negative extra common bias can defeat this absolute check. It cancels from the differential.
* **Between-sample loophole.** Even without choosing an interpolant, to satisfy the second frequency at ≥496.75 s remaining with the same calibration, a smooth path must attain a local vector acceleration of at least **31.71 m/s²** within its one-second cell, and jerk of at least **95.14 m/s³** in the two adjacent seconds used to interpolate velocity. This allows ±0.5 ft height and ±2 m per horizontal coordinate at each sample. These necessary values are changes in ground-coordinate velocity and acceleration, not measured structural loads or asserted physical limits. Relaxing the calibration, the differential alone requires acceleration ≥2.96, ≥8.56 or ≥17.52 m/s² in at least one of the two burst cells for 132, 152 or 184 Hz. Smoothness alone is insufficient. Adding 0.24 sin(36πt) m to altitude preserves all integer samples and changes velocity difference at phase zero by 54.18 m/s, with an extreme 3,070 m/s² peak acceleration.

### Nominal illustration

The [full table](bounds.csv) includes Hermite, 150 μs half-width, and two-second centered slopes. Below, each pair brackets the greatest change over all supported phases for any fixed continuous geometry in this model. Bounds rounded outwards to 0.1 Hz.

| Case | Lower | Upper |
|---|---:|---:|
| 1 | 58.2 | 62.2 |
| 2 | 58.9 | 62.9 |
| 3 | 319.0 | 341.8 |
| 4 | 215.0 | 239.5 |
| 5 | 204.4 | 213.9 |
| 6 | 300.2 | 325.6 |
| 7 | 56.8 | 60.7 |
| 8 | 62.0 | 66.0 |
| 9 | 55.9 | 60.7 |
| 10 | 336.5 | 356.6 |

## Bound

Let H denote horizontal east/north velocity and Z upward velocity, in m/s. Let u point to the satellite from the aircraft, i toward the ideal satellite at 64.5°E from surface level and g to the actual satellite from Perth, all unit vectors. Let E rotate local velocity into ECEF, n be the geodetic up vector and v the ECEF satellite velocity. With K and L the uplink and downlink frequencies divided by light speed, the steady model is

    F = B + K[(u−i)·EH + (u·n) Z − u·v] − L g·v.

Use horizontal velocity at altitude for compensation. The earlier surface-scaled alternative would need new bounds. B can be any common offset. A 0–6 Hz larger warm-up on the first burst reduces 184 to 178–184 before independent errors. Errors ±13, ±6.5 and −28 to +18 imply respective minima 152, 165 and 132. This assumes a pairing of historical startup bounds, no unknown channel jump, and the same timing model. Other differential offsets could change the answer. These tolerances are sensitivity assumptions, with no fitted probabilities.

Write Δ as first minus second. For the 150 μs Hermite case,

    ΔF = c ΔZ + error,   3.41149 ≤ c ≤ 3.51494
    |error| ≤ 0.062464 ‖ΔH‖ + 0.001383 ‖H₂‖ + 0.008680 |Z₂| + 0.45309.

[bounds.py](bounds.py) computes unrounded coefficients. For geocentric aircraft radius r, satellite radius S and first slant distance D, the radial projection is (S²−r²−D²)/(2rD). It decreases with r and D over the domain. Use r in [6,356,752, 6,391,137] m at ellipsoidal heights 0–13 km. WGS84 geodetic up differs by at most arcsin(e²/(2−e²)) < 0.00336 rad from the radial vector, maximized on the surface. Slant distance comes from corrected 18,400 μs ± tolerance and the −495,679 μs gate convention. For all tested parameters the arc admits both longitude branches here.

The change of a normalized vector is bounded by the vector change divided by the shorter length, by the cosine law. This bounds both ‖u−i‖ by the satellite separation plus height divided by minimum range, and changes in u, i and g separately. Permit 4 km chord motion, 4 km surface motion, and latitude below 40° in magnitude. The frame changes in operator norm by at most the sum of latitude and longitude changes, bounded by 4000(1+sec 40°)/6,330,000. Applying the triangle inequality after factoring out the first velocity coefficients yields the displayed bound. The horizontal term uses the same orthogonal map for both velocities. Arbitrarily rotating the two headings separately raises the rounded secant upper to 138.38 Hz in the long subset. This would forfeit that 132 Hz exclusion. All modeled velocity controls stay below 400 m/s. A change to wind, height convention, oscillator, compensation or satellite path outside these assumptions requires re-evaluation.

For the absolute test, latitude at burst two is at least 24.9°S. Thus the vertical ECEF component of u is at least (satellite z + 6,330,000 sin 24.9°) divided by maximum range. Bound its horizontal dot product with satellite velocity by the horizontal speed. This gives a stationary floor of 239.00 Hz before the aircraft motion terms. [level.py](level.py) uses the upper and lower projected coefficients expanded for frame motion. Allowing the two tests to use different phases within the same polynomial cell only weakens exclusion.

## Continuous phase and checks

Slopes over 1, 2 and 4 s are linear between centers, with no extrapolation. Two other models differentiate componentwise PCHIP and cubic splines. Combine all knots with a copy shifted by the lag. On every resulting cell both velocities are quadratic or simpler. Their paired Bernstein control vectors enclose the curve in a convex hull. The upper envelope is convex, the lower concave. Testing all three controls thus gives outer bounds even for noninteger lags. Actual endpoints provide lower witnesses. An upper below 184 at the start and lower above 184 later imply a crossing by continuity, conditional on continuously positioning the simulated trace on the first arc. The first longitude and subsequent displacement can both vary continuously. No absolute fixed crash coordinate is imposed. Velocity interpolants need not integrate back to exact positions. Derivative-based splines offer an alternative that does. A cell cut by the duration threshold is retained in full in [stress.csv](stress.csv). −1 denotes no support. Lag perturbations change only the two sampled trace velocities, retaining actual radio epoch separation.

For arbitrary interpolants with vector acceleration bounded by A, any velocity within a second differs from its secant by at most A/2 by integrating the Lipschitz bound. For jerk bounded by J, centered one-second averages differ from midpoint velocities by ≤J/24 via Taylor's integral remainder. Linear interpolation of midpoint velocities adds ≤J/8, so the combined error is at most J/6. Cauchy–Schwarz converts these vector errors to Hz. [hidden.csv](hidden.csv) uses both possible separations of integer cells. [levelhidden.csv](levelhidden.csv) and [jerk.csv](jerk.csv) use the absolute test. The arbitrary-path tests still require the stated height, chord and surface-motion bounds. The rounding allowances are a stress test and are separate from the nominal interpolants.

## Source and replay

* [Victor Iannello's 2018 archive page](https://mh370.radiantphysics.com/2018/08/19/end-of-flight-simulations-of-mh370/) links [the ten simulator traces](https://www.dropbox.com/s/8m4tiesn2wi0jgu/2018-08-19%20EOF%20Sims.zip?dl=1). Private archived copy via edgeprior, 15,669 one-second rows. Treat projected distance as NM and altitude as feet. This secondary source lacks fine-rate telemetry, event markers and bank angle. The 556.75631911 s comparison is a prior model input from edgeprior/sim.txt, with no observation imposing it.
* [ATSB log, p. 41](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf#page=41) via warmref, [ATSB gate calibration](https://www.atsb.gov.au/sites/default/files/investigation-reports/ae-2014-054_mh370_-_definition_of_underwater_search_areas_18aug2014.pdf#page=60), [Ashton et al.](https://doi.org/10.1017/S037346331400068X), [Holland](https://arxiv.org/pdf/1702.02432#page=7). The 00:10 and 00:20 UTC satellite vectors, Perth and frequencies follow arc_referee/prior.py. Use reception times as proxies, Hermite interpolation or constant velocity extrapolated from 00:20. Only the first timing arc is imposed.
* Run `sh replay.sh` offline. Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1, pyproj 3.8.0. The checks precede regeneration. SHA-256 checks cover every CSV. 16,384 direct Cartesian checks include both branches, random reflections, common shifts and forced 184 Hz differences. All 32,768 ±400 Hz controls fail as intended. 15,822 of 16,384 shuffled pairs fail, with accidental overlaps expected for similar velocities. A further 25,600 random phases test the polynomial enclosures and 4,096 harmonic controls test the acceleration and jerk inequalities.
