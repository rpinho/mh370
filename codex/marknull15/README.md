# Case 4 frequency difference and coordinate transport

**The gap survives all tested coordinate choices for the recorded rows. It need not survive uncertainty in the vertical derivative.** Across the same anchor, orbit, handedness and derivative the largest spread between optimized coordinate methods was 0.01189 Hz. The smallest remaining gap on the supplied samples was 2.142 Hz. A change of less than half a foot at just eight altitude rows reverses this scalar test at three anchors.

This is a conditional frequency-difference test. The arithmetic minimum of 132 Hz is 182 − (−2) − 46 − 6. Ordinary errors are allowed to differ by at most 46 Hz (each −28 to +18). The common startup term cancels. The extra 0–6 Hz on the first burst is a modeling assumption inferred from longer ground interruptions, without a validated hard upper limit here. If zero startup difference is required, the threshold is 138 Hz. Neither passing this test nor failing under one interpolation establishes a flight path. No simultaneous timing, level, track, power-loss, force or post-record constraints were imposed.

## Recorded samples

The first chart time ranges over 244.36599 ±60 s. The second follows 8.027 s later. Each pair shares a yaw and optionally a reflection. We relocate the final chart row to each test center, or the nominal anchor at 87.82659136° E, 37.94004827° S. These are coordinate anchors only. There is no appended travel or height offset.

| Anchor | S1 best Hz | PCHIP linear Hz | PCHIP Hermite Hz | Gap to 132 Hz | Extra first-burst term needed, Hz |
|---|---:|---:|---:|---:|---:|
| 671 | 128.394 | 129.145 | 129.066 | 2.855 | 8.855 |
| 674 | 128.373 | 129.123 | 129.044 | 2.877 | 8.877 |
| 1357 | 127.770 | 128.517 | 128.438 | 3.483 | 9.483 |
| Nominal | 129.102 | 129.858 | 129.778 | 2.142 | 8.142 |

Entries maximize over the five geometries and handedness. S1 uses a one-second secant at each interval midpoint and interpolates those velocities linearly. PCHIP uses the derivative of a shape-preserving cubic through the samples. S1 peaks at 303.5 s and PCHIP near 303.501 s, roughly 59.14 s after the reference. At the unshifted reference the best difference across the grid of models is −24.00 Hz. The best cubic spline gives 129.652 Hz within the window. Two-, four- and eight-second secants give at most 127.562 Hz. See [optimized comparisons](comparison.csv) and [all evaluations](sweep.csv), including unreflected results.

## Derivative counterexamples

At 303.5 s hold the yaw fixed at the optimum found on the original samples for that time and model. Add 0.49 ft times (+, −, +, −) on rows 302–305 and (−, +, −, +) on rows 310–313. Every height still rounds to its original integer foot. PCHIP velocities change from −51.708 and −88.304 to −51.262 and −88.753 m/s. These alternating signs were chosen adversarially using the uniform-grid harmonic PCHIP slopes. They supply interior witnesses under nearest rounding. The archive does not specify a rounding rule or an error distribution.

| Anchor | PCHIP with modified rows, Hz | Smooth example through original rows, Hz |
|---|---:|---:|
| 671 | 132.086–132.234 | 132.897–133.045 |
| 674 | 132.063–132.212 | 132.875–133.022 |
| 1357 | 131.444–131.592 | 132.252–132.399 |
| Nominal | 132.836–132.970 | 133.653–133.786 |

Ranges encompass five geometries, two orbits and two handedness choices. For example, 671 without reflection, using WGS84 at altitude and the Hermite orbit, changes from 129.00584 to 132.09704 Hz. The same altitude changes under S1 reach at most 131.124 Hz across all anchors. A failed witness at 1357 leaves other perturbations untested.

The smooth example adds the following height in meters to a cubic spline, with the derivative changed consistently.

    −0.6 sin(2π(t−303)) cos(π(t−303.5)/8) / (2π)

It vanishes at integer seconds, stays within 0.096 m, and adds +0.600 and approximately −0.591 m/s at the two epochs. Its acceleration magnitude is bounded by 4.26 m/s² by the product rule. It is a mathematical demonstration of unresolved motion between samples. No evidence here establishes such oscillations, or that this curve is dynamically attainable. See [explicit witnesses](witnesses.csv) and [height stencils](corners.csv).

## Coordinate convention and numerical checks

The [Boeing CSV archive](boeing.zip) has X and Y in nautical miles and integer heights in feet. All 15,669 rows agree with the previously inferred latitude −37° + Y/60 and relative longitude X/(60 cos(latitude)), on angular lattices of 2⁻¹⁸ and 2⁻¹⁷ degrees respectively. A fixed cosine fails on 15,659 rows. The file headers, ZIP comments and [ATSB extract](extract.pdf) pp. 7–8 do not establish an absolute origin or a specific projection. Longitude zero is arbitrary. Interpreting the inferred lattice geographically remains conditional.

- Plane uses the chart X/Y displacements, with velocity components read as local east and north. Transport keeps those displacements and carries the rotated velocity from the receiving anchor along the geodesic to each epoch.
- Sphere, WGS and height first differentiate recovered angular coordinates. Use local metric radii on a 60 NM per degree sphere, WGS84 at ground, or WGS84 at chart height. Carry velocities back along the source geodesic to the last row, rotate or reflect them with the endpoint-relative offsets, then transport to the relocated epoch on WGS84. Height remains a separate vertical component. Geodesic parallel transport is a mapping choice. It need not equal the derivative of an arbitrary displacement projection.
- Satellite constants and nominal receiver reference follow the supplied simsmall specification. Epochs are −30.584 and −22.557 s relative to its state origin. The model uses an independent local line-of-sight calculation, including nominal horizontal compensation at sea level, a fixed 112 Hz term and ground-leg Doppler. An independent ECEF projection verified the signs and scale.
- The numerical search splits at derivative and position knots of both epochs. It samples each segment and refines local winners, fitting common yaw by Fourier interpolation then Newton iteration. Doubling the phase grid and increasing yaw samples gave a fine-grid shortfall of at most 0.000018 Hz against final S1 and PCHIP peaks. This is a resolution check, without interval certification. The explicit witnesses do not depend on search completeness.

The [protocol](PLAN.md) was frozen at 848c8ea. The three centers and one reference were extracted from markheading15 and simsmall respectively. Run `sh replay.sh` offline with GEO set to a Python interpreter if overriding the local default. Tested with Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1 and pyproj 3.8.0. The replay checks four inputs, four outputs, 8,192 geodesic transport controls, randomized yaw and independent Doppler checks, 16 corners and 8,192 interior height stencils per epoch, and a smooth derivative check.
