# Printed satellite states can change a marginal frequency fit

The public position and velocity columns do not fix the last two frequency predictions to 0.05 Hz. At the fixed 1005 example, independently rounding the end positions can move a Hermite frequency by 1.24 Hz. That large effect includes implausible changes of motion. Linking position changes to the integral of velocity reduces it considerably. Even then **two strictly interior sets of inputs allow disjoint common corrections** when also requiring agreement with the frozen-velocity extrapolation. No aircraft location follows.

## Source and conventions

[Precommit](PLAN.md) 2fb12eb. Read Table 4 on PDF page 10 of [Ashton et al.](../../markstartup15/src/raw/inmarsat.pdf) directly. The 11 Earth-fixed states span 16:30 to 00:20 UTC. The last two are 600 seconds apart. Treat the 100 m and 0.01 m/s last printed steps as hypothetical nearest rounding. This does not measure ephemeris accuracy. Freeze the [markaltref](../../markaltref/src/README.md) Case 04 placement and velocities, both observation times, error box, 71.1353163 Hz common correction, 6 Hz first-only term and compensation. The original joint rule requires a single correction under cubic Hermite interpolation and under linear extrapolation of position with velocity held fixed at its final value. These are alternative approximations to one orbit.

The displacement printed in the table minus the integral of linear velocity between knots is (−30, 27, 27) m. For fraction t of this 600 s interval, Hermite adds 6t(1−t)/600 times that discrepancy to the linearly interpolated velocity. A few tens of metres of rounding can therefore affect the modelled Doppler. Integrated quadratic and cubic velocity through the final three or four rows instead give displacement mismatches near (−30, 27, 34) m.

## Size and origin of the effect

| Satellite prescription | First frequency change, Hz | Second change, Hz | Contrast change, Hz |
|---|---:|---:|---:|
| Hermite with printed values | 0 | 0 | 0 |
| Fixed final velocity extrapolated back | +0.3050 | +0.2258 | +0.0792 |
| Linear velocity integrated back | +0.0878 | +0.0657 | +0.0221 |
| Quadratic velocity integrated back | +0.0914 | +0.0684 | +0.0231 |
| Cubic velocity integrated back | +0.0923 | +0.0690 | +0.0233 |

All five nominal prescriptions pass the selected broad conditions at the same offset. [Nine withheld interior states](withhold.csv) give median Euclidean velocity discrepancies of 0.0203, 0.6612, 0.3696 and 0.0232 m/s for Hermite, linear velocity, quadratic and cubic respectively. Those gaps are longer and heterogeneous. They cannot establish the actual instantaneous velocity within this 600 s interval.

[Independent corners](extremes.csv) vary both positions by ±50 m per coordinate and both velocities by ±0.005 m/s per coordinate. The first Hermite frequency varies by up to 1.3575 Hz, the second 1.0476 Hz and their difference 0.3228 Hz on these 4,096 corners. At 777 corners and 5,386 of 16,384 uniform draws both prescriptions pass at the original correction. The largest normalized timing residual stays below 0.56. These counts describe a designed stress test. The velocity implied by a random pair of perturbed positions can vary far too rapidly.

[Linked endpoints](linked.csv) require the displacement to equal 300 times the sum of the two velocities. Given their perturbations each coordinate of the final position is drawn from the intersection of the two admissible position intervals. This gives Hermite exactly linear velocity. All 512 unique boundary cases and 16,384 interior draws pass for integrated velocity alone. The second prescription reduces the passing count to 384 distinct boundary cases and 13,497 interior draws at the frozen offset. Each tested case permits some common offset when refitted.

Two examples strictly inside the rounding intervals suffice to rule out one universal offset for this joint test. Add +0.00475 m/s to every velocity component at both knots, then place the endpoint at the interval midpoint. Admissible shifts from the fitted common correction are [−0.01487, +0.17276] Hz. Instead add (−,+,+) and (−,−,−) times 0.00475 m/s, respectively, and use the same midpoint rule. Admissible shifts are [−0.25092, −0.07137] Hz. See the final lines of [run.log](run.log) for both position pairs. Neither construction claims to solve the equations of satellite motion.

## Checks and limits

For integrated linear velocity alone, even the full rounding box has a positive conditional frequency margin. Each component of a velocity perturbation stays below or equal to 0.005 m/s by convexity. Position perturbation has norm ≤D = √3(50 + 31 × 0.005) m relative to the nominal backward integral. For each link let n be the nominal unit ray, R its range and v its nominal relative velocity. The shift in radial velocity is bounded by

    0.005 ‖n‖₁ + D (‖v‖₂ + √3 × 0.005) / (R − D).

This uses the derivative norm of vector normalization along the segment. The two link terms scaled by carrier frequencies give radii 0.13370 and 0.13391 Hz. Remaining margins are about 0.00410 and 0.07628 Hz. The first falls below 0.005 Hz, the initial regression threshold. The code tests 0.004 Hz. Numerical evaluation uses binary64 without formal outward rounding. The assertion checks the analytic calculation and cannot certify orbital physics. This result does not extend to the second prescription.

Run sh replay.sh from a sibling clean checkout. The clock regression spans midnight. The polynomial derivative agrees with SciPy and central differences. Independent path differences check frequencies on 4,096 cases to within 0.000002 Hz. Of 4,096 injected velocity shifts all were recovered, no sign reversals passed and two shuffled pairs passed. The calculations share source data and aircraft geometry. There is no distribution for rounding, oscillator correction or actual orbital errors. Obtain unrounded operator ephemeris, frequency-control history and higher-cadence velocity data to test the choice. Keep private.
