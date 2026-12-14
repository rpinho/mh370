# Does a relaxed startup allowance select a position?

**No useful preference for the paired location emerges.** Every one of 4,096 comparison points on the same first timing contour as 671 admitted a fit for every one of six path examples when the rotation could be refit for each path. With a fixed displacement example and rotation from the grid at 671, but refitting the frequency correction, 2,125 of the comparison points still passed. The same pattern occurs for 75. An accepted numerical fit is weak geographic evidence.

[Primary plan](PLAN.md) and [parent motion test](../../markheading15/src/README.md). All comparisons use simulated case 4 at chart time 303.5 s, nominal PCHIP, no reflection, six independent terminal motion examples, both timing calibrations, and both satellite prescriptions. The startup and first-only correction must be shared by the prescriptions with residuals left free within the inherited bounds. The relaxed caps are stress tests. [Restart evidence](../../markstartup15/src/README.md) establishes neither a hard 6 Hz limit nor that a 10 Hz difference occurred.

| Center | Nearby shifts passing at 10 Hz | Same contour passing at 10 Hz | Fixed path and rotation, nearby | Fixed path and rotation, same contour |
|---|---:|---:|---:|---:|
| 75 | 4096 | 4096 | 1632 | 2106 |
| 671 | 3565 | 4096 | 1682 | 2125 |
| 1357 | 1970 | 0 | No center fit | No center fit |

[Controls](stress.csv). Each cell represents 4,096 trials. Nearby displacements are drawn by uniform area on the tangent plane between 2 and 15 km, then placed by geodesic. Contour trials draw absolute latitude changes from 0.02° to 1° with random sign and solve for longitude preserving the first Hermite sea-level timing at the center. This is a local level set, not the nominal satellite arc itself. At 6 Hz no comparison location passed. At 12 Hz all shifts around the first two centers pass after refitting. The repeated values in the fixed10 column refer to the 10 Hz test alone. These comparisons do not condition on survey geometry or prior location probabilities.

[All 15 centers](centers.csv). Of these, 0, 9 and 13 pass the .25° grid at 6, 10 and 12 Hz respectively. Two sites (431 and 1357) miss timing for all six trajectories at that phase. A pass on the sampled grid supplies a witness. A miss cannot establish exclusion. Reoptimized controls use a coarser 2° grid. The fixed comparisons use the best sampled center from the .25° grid. Best refers to the lowest required nonnegative extra frequency correction.

Run sh replay.sh in a sibling clone. The direct link checks used 8,192 Cartesian examples in each orbit and the timing contours recovered their requested delay. All 8,192 injected startup cases passed and all reversed planted pairs failed. Shuffling only the first component rejected 4,182. A trial diagnostic expecting over 8,100 cross-location differences above 100 Hz failed (7,960 and 7,955). That heuristic measures the spread of unrelated signals, not a necessary sign test. It remains printed. For all tested unshuffled values swapping the order reversed the required sign. Keep private.
