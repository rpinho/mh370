# Can the same starting state reach SE at 501 seconds?

**The closest of nine flexible glides ended 448 m short.** This tests a hypothetical endpoint and time against a fixed earlier flight in a still-air model. It is neither a position measurement nor an exclusion of that endpoint. A mean change of roughly 0.91 m/s in horizontal velocity over the last 493 seconds would span this gap. That is a sensitivity scale only. It does not model wind shear or show such winds existed.

The original SE flight reached the point after 524.331 s. Earlier work matched the 501 s target by changing the initial position or altitude. Here the original model state is held fixed through the second satellite transmission, 8.027 s after the first. Its chosen descent, wind, lift, drag, energy and signal assumptions remain in force. The same starting position and velocity and the same pre-burst model equations give an identical earlier history. All later controls are hypothetical.

The eight initial two-angle glides failed the joint time and position check. The least-squares optimizer traded timing against position, giving a best case 5.68 s late and 505 m away. See tests.csv. The exploratory search then held duration fixed, minimized along-track shortfall with cross-track and sea-level constraints, and varied bank hold and 5, 8 or 12 inclination angles. The angles interpolate with zero derivative at each knot. All nine paths reached the sea within 0.002 seconds of the requested 501 seconds in the independent replay.

| Recovery | 5 angles | 8 angles | 12 angles |
|---|---:|---:|---:|
| 10 s | 540 m | 508 m | 448 m |
| 12 s | 521 m | 495 m | 451 m |
| 25 s | 785 m | 765 m | 718 m |

The shortest case reaches 1.995 g and 329 knots calibrated airspeed. The numerical optimizer targeted those margins inside the original 2 g and 330 knot limits. Interpolated peaks in some cases slightly exceed the inner margins, by under 0.0001 g and 0.001 knots. The terminal angle hits its lower bound of 0.05°. This is an extreme near-level trajectory. No pilot, controller, stall, wave elevation, fuel, structural, or turbulence evidence establishes it. The fixed bank law, finite knot count, local optimizer and drag law limit the conclusions. None of the distances can establish a global minimum. Event 11, its propagation model, SE and 501 s were selected in previous work. No probability for a source is inferred.

## Reproduction

From an expendable copy in its own directory run sh replay.sh with a C++17 compiler and Python 3.12, NumPy, SciPy and PyProj. It builds a temporary shared library in the parent directory. The initial tests recovered 3,072/3,072 analytic injections, 0/3,072 unrelated and 2/3,072 shuffled matches. Rate integration passed all 4,096 ramp checks with maximum discrepancy below 1.5e-11, with three matches after shuffling. The ramp controls check the interpolation. Independent Python integration with adaptive DOP853 separately checks the optimized C++ RK4 solutions and actual sea crossings. It gives distances within 0.22 m of the refined predictions. A second Python step cap changed endpoints by at most 0.16 m.

The initial RK4 design treated a millimetre-scale altitude residual as negligible. One independent trajectory crossed 0.031 seconds late. refine.py now tests that failure, adjusts a single interior angle with 0.02 s integration steps and keeps the original failed approximation in opt.json. independent.py tests the time tolerance at the actual crossing. The clean replay compared all numeric fields across all 17 cases to 0.0001 in their native units. See reference.csv and original.csv.

### Corrections after independent review

Two previous fine corrections moved a knot below 0.05° by at most 0.000050°. The new root finder changes only a knot with available margin and tests every corrected angle. I also used two different local origins in a cross-track diagnostic. At the original endpoint the mixed-frame component was 0.023 m, while a common origin gives −1.259 m. The corrected table projects both geodesics from the starting position. The closest miss remains 447.93 m. The former outputs are retained as previous.csv and previous.json. Regression checks are in corrections.py and refine.py. The [separate review](../arc_referee/REPORT.md) uses a different control family and reduces the shortfall to 241 m.
