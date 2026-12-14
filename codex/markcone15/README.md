# Private case 4 continuation bounds

**The last samples do not determine a unique recovery direction.** At 16 s two continuous, energy-losing paths starting from the same estimated velocity and acceleration finish 2.693 km apart. Both have peak specific force 2.48g. Relative to an otherwise identical recovery with no renewed bank, their endpoint bearings differ by −17.75° and +17.75°. Their contact headings differ from the original horizontal velocity by −48.69° and +54.02°. The corresponding 30 s endpoints are 9.333 km apart.

These are reachable examples for still-air point masses. The force limits, flight durations, contact floor, smooth pullout and ability to bank close to the surface are assumptions. No aircraft control authority, structural envelope, drag polar, waves or bank-clearance model is provided. Longer flights require especially shallow sustained descent. No landing probability or actual flight path is inferred.

## Bounds and examples

All angles below use the projected terminal velocity as zero with positive clockwise, distinguishing bearing of net displacement from direction of final velocity. A backward quadratic through the last three 1 Hz Boeing samples gives height 147.523 m, horizontal speed 307.637 m/s, descent 59.131 m/s and direction 18.929° clockwise from chart +Y. The nominal columns use that state. The broad box permits independent ±2% speed, ±5° dive, ±5° horizontal heading and ±15 m altitude. The secant check also requires the cap over the final observed second and allows 0.5 m coordinate error per sample. It restricts the broad box using the integrated acceleration relation to average velocity.

| Contact by | Nominal max distance km | Nominal bearing bound | Secant bound | Broad bound | Example bearings at deadline |
|---|---:|---:|---:|---:|---|
| 10 s | 3.179 | 14.67° | 20.42° | 25.47° | −4.44°, +9.38° |
| 16 s | 5.086 | 27.40° | 34.50° | 39.46° | −15.21°, +20.29° |
| 30 s | 9.536 | 75.08° | vacuous | vacuous | −43.05°, +48.26° |

Outer bounds round outward. At 16 s nominal absolute sideways travel cannot exceed 2.265 km. The 10 s nominal final-heading bound is 34.19°. At 16 s that velocity cone no longer limits heading. Without a speed floor the velocity can approach zero in the relaxation. The 2g nominal cap gives contact within 3.526 s and at most 1.090 km travel, but even the last estimated specific force exceeds 2g. Treat that cap as a discontinuous hypothetical. See outer.csv for all durations and caps, including extra conditions on reaching 2 or 3 km. A 180° bound is vacuous and “excluded” means the distance condition fails.

The 16 s example reaching +20.29° still gives +20.12° when the pullout is retimed for a 10 m contact floor. Perturbing the terminal state by adding a cubic proportional to t(t+1)(t+2) leaves all three observations at times −2, −1, 0 intact. The two tested perturbations give +20.19° and +20.35°. This small sensitivity is specific to these perturbations. It does not exhaust the unknown terminal state.

In an exploratory variant, tapering the turn at 42 s and continuing to 60 s gives bearings −98.06° and +103.43° and distances over 5.76 km. This shows why long-duration cases cannot be confined to the forward half-plane by these assumptions. Those examples require a sustained 0.227 m/s sink rate just above the datum.

## Analytic envelope

Let H be initial height, d positive initial downward speed, U the horizontal velocity vector, F the specific force cap in m/s², and T the contact time. With acceleration f−g up and |f| ≤ F, the vertical weighted impulse at contact is B = dT + gT²/2 − H. Integrating twice puts the displacement in a disk centered on TU of radius √((FT²/2)²−B²). Clipping by energy gives distance ≤ T√(speed²+2gH). We exclude times after the first enforced ground intersection under maximum net upward acceleration. Bearing limits follow from a tangent to the disk or the circle intersection for a required minimum distance.

For horizontal velocity change project onto any horizontal unit direction. With b = |B|/(FT²), for every nonnegative λ the change is bounded by FT times the integral of √(1+λ²u²) from 0 to 1 minus FTλb. This follows by adding a vertical projection with weight λu and applying the force cap. Test several λ and retain the smallest bound. At any earlier time p the vertical weighted impulse must be at least dp+gp²/2−H. Use its positive part for a similar constraint. Any reduction below Fp in the resulting velocity bound carries forward by the acceleration cap. Integrating that reduction also tightens the displacement disk. The code encloses continuous time in 1 ms bins using the analytic extrema of B/(FT²) and outward padding. These bounds can be loose because vertical motion, horizontal motion and energy are relaxed separately.

## Reproduction

Run `sh replay.sh` in a private clone with GEO set to Python with NumPy and SciPy if needed. The only data read are Boeing case 4 from the original ZIP. PLAN.md predates computation. examples.csv and release.csv list the constructed paths. knots.csv records nominal 16 and 30 s examples. Integrate linearly interpolated acceleration between knots. The force norm is bounded at segment endpoints by convexity and the cubic power is checked at its endpoints and stationary points. The paths descend throughout. The join column distinguishes matching the last quadratic acceleration from an immediate force change. The delta column gives the lateral coefficient of a terminal velocity perturbation in m/s with a compensating vertical component. The stop column gives the turn cutoff, 99 s denoting no release during the example.

Independent controls checked 8,192 random force histories and disk angles, 4,096 over-limit negatives, and adaptive integration of eight constructed paths. All final six-component numerical state discrepancies were below 0.00012 in SI units. A clean private clone reproduced all four output hashes.
