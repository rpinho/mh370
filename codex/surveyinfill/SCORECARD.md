# Independent referee, 13 December 2026

| Test | Outcome | Limiting counterexample |
|---|---|---|
| 2018 Site 1 shaded proximity | Favor covered side, unresolved at the point | One-pixel erosion removes both. Ink and interior map dividers can mimic a gap. |
| Ship in vicinity | Yes in 2018 and Feb 2025 | AUV may operate far away. |
| Unseen by every later mission | Unsupported | Feb 24 slow segment 9.07 km outside the proposed bands. |
| Definitively infilled | Unsupported | Exact-passage and >3 km detour paths fit the same hour under 11 kt. Neither specifies sonar. |
| Contract total explains February footprint | Rejected | Ministry excludes pre-signing surveys from its total. |
| Later ship passed directly overhead | Excluded conditionally for three later series | Requires regular timestamps, exact positions and a 20 kt cap. No inference across gaps or by AUV. |
| Aircraft | No evidence | Geography of survey effort alone cannot establish presence. |

- WGS84 is the distance reference. Two spherical methods agree to under 10⁻⁶ km over 10,000 pairs but can differ from WGS84 by 0.56%. Tests separate the threshold by ≥1 km. Near-threshold cases require the ellipsoid.
- Polygon algorithms classify 5,000 inside and 5,000 outside cases correctly. Geometry does not imply survey fidelity.
- Eight manual grid seeds per map refined by dark-cross correlation. UTM 46S beats geographic quadratic, bilinear and affine on held-out errors. Shared systematic errors could persist. Tolerance 45 around [168,206,194] follows the public trace color convention. Blue and perturbation tests are exploratory.
- Each panel passed 4,096 perturbed clear-fill and 4,096 clear-water checks at ±7 px diagonally. All 4,096 cyclically misregistered controls per panel failed. These test gross misalignment, not the true boundary.
- Ship paths omit irregular intervals and >20 kt jumps from interpolation. 2018 includes a 79 h gap and 87 rejected high-speed intervals. Repeats may be stale. Speed tags cannot establish a stop. CAPTION JS and KML share 3,266 co-timed points across four Armada windows and the same provider. Global Fishing Watch also uses AIS.
- Short geodesic segments use ternary minimization screened by target-centered chords assuming ≤1 km projection error near nearest segment. The triangle inequality is independent. The 11 kt cap fails in some intervals and is illustrative only.
- Via-site tests passed 4,096 feasible injections and rejected 4,096 displaced controls. No turn, dwell or sonar model.

[Four-site results and adversarial checks](EXTENSION.md). Robust mapped 2022 holiday coincidence at C7, later infill unknown. C5/C6 one correlated nearby 2018 ship event, earlier chart gaps outside 2022 review area. No wreckage claims. The 2018 CAPTION layer must subtract the orange envelope. Grid and color controls each recover 5,000 injections and reject 5,000 scrambled matches.
