# What changes when the RAT glide keeps its along-arc displacement?

Adding the paired tangent moved the primary north-minus-south difference by **+0.94 percentage points** with the full transport factors and strip mask. The south still led by 1.61 points. The footprint assumption had a larger effect. The outline mask favored the north by 12.68 points on the same joint trajectories. These are scenario masses on a restricted grid. They do not determine an aircraft location.

## Frozen primary comparison

[Plan](PLAN.md) committed at f44d335 before regional results. The short-path B mix is 25%. The A component uses 25% RAT with equal bank signs, retaining 75% Gaussian spiral. The table uses 150 original matched input pairs. S and N are probability percentages in the template's two 100 km WGS84 disks. South is centered at block (43,8), north at (61,14). The change is joint minus across-only for N−S, in percentage points. Intervals resample complete input pairs 4,096 times. TV is total variation between the two final grids, in percent.

| Transport | Mask | Across S / N | Joint S / N | Change and 95% MC interval | TV | Joint peak |
|---|---|---:|---:|---:|---:|---|
| None | Strip | 10.44 / 10.76 | 10.49 / 10.89 | +0.08 [0.04, 0.12] | 3.37 | (9,8) |
| None | Outline | 6.34 / 11.94 | 6.36 / 12.10 | +0.14 [0.10, 0.18] | 3.75 | (9,8) |
| Full | Strip | 22.07 / 19.52 | 21.54 / 19.93 | +0.94 [0.74, 1.15] | 2.53 | (43,8) |
| Full | Outline | 12.93 / 24.82 | 12.57 / 25.25 | +0.79 [0.60, 0.98] | 2.94 | (63,15) |
| Omit barnacle | Strip | 18.53 / 15.29 | 18.36 / 15.53 | +0.41 [0.31, 0.52] | 2.37 | (34,8) |
| Omit barnacle | Outline | 11.09 / 18.65 | 10.97 / 18.94 | +0.41 [0.31, 0.52] | 2.78 | (30,8) |

The six modal blocks above are unchanged from across-only. Removing barnacle weighting retains the other two transport factors. The MC intervals measure the sampled glide inputs under fixed priors, likelihoods and terrain assumptions. They exclude uncertainty in those assumptions and are not simultaneous confidence intervals.

## Dependence, geography and sensitivity

* In the full/strip primary case, positive bank alone shifts N−S by −0.18 [−0.30, −0.06] points and negative bank alone by +1.88 [1.48, 2.29]. The equal-sign case is a sensitivity assumption. Only the positive sign is present in the original seed.
* Within-site shuffles exchange whole tangent pairs while keeping both across values fixed. The observed shift exceeds the mean shuffled shift by 0.24 points. The central 95% of observed minus shuffled differences is 0.17–0.31 points. Preserving the marginal distributions alone misses this dependence. The permutation range is a diagnostic, distinct from a bootstrap interval.
* Independent seed 129781 crosses 100 input vectors with the six sites and both signs. Full/strip N−S shifts by +0.87 [0.64, 1.11] points with uniform site weights and +0.88 [0.65, 1.12] with starting-latitude gates. Each bootstrap draw retains every site and sign for that input. Each site in isolation favors south after shifting, by 1.87–2.21 points. Under the gated rule, approximately 48.6% of the unrestricted source CDF falls in the 38°S bin and 51.3% in the 34°S bin. The other sites get little or no mass. The 20°S and 25°S bins fall beyond effective support.
* Across 54 paired equal-sign scenarios with positive RAT weight, five peak blocks changed and one regional ordering changed. At 50% RAT, 25% B, full transport and strip, N−S moved from −1.69 to +0.04 points. The exploratory 50% bootstrap interval for that joint gap is [−0.63, +0.71]. The crossed design gives −0.73 points there. Each crossed variant has one separate near-zero ordering change at 10% RAT, 25% B, no transport and strip. These comparisons do not establish a robust reversal.

## Method and checks

For each glide let x be the signed outward normal and y the northeast tangent, both in NM. For each along-grid edge s evaluate the original latitude CDF at the latitude mapped from s − y. For the gated design first clip this source latitude to the site's midpoint boundaries. Difference consecutive edge values and put the resulting vector in the bin containing x. Average across draws and signs, summing the six disjoint contributions in the gated design. Setting y to zero changes only the tangent. The local-plane approximation transports simulated offsets without correcting for curvature, heading or geographic differences within a bin.

The spiral is fixed at N(6.97, 5.6²) NM, with zero along displacement. No simulated spiral endpoints enter. For an upstream check only, the original RAT N(11.91, 14²) recovers the inherited grid with absolute error below 1e−13. Across-only and joint RAT masses before normalization are 99.58% and 98.74%. No draw is individually renormalized after clipping. Each component is normalized after transport, the two components are mixed and the remaining undetected weight is applied before final normalization. The bootstrap uses equivalent linear regional numerators and denominators, cross-checked against direct full-grid calculations.

[Validation](validation.txt) includes 4,096 injected grid cells and 4,096 signed translations. Of these translations, 101 land off-grid and only 16 of the 3,995 on-grid draws retain the correct cell under sign reversal. A separate forward calculation maps 14,745,600 stratified latitude quantiles into bins and differs by 0.000602 in half L1 distance. Shuffled and out-of-bounds controls, exact cell shifts, zero-offset histograms and partition identities are asserted. The finite-grid mass loss and hard 2 NM bins matter for marginal comparisons.

## Files and replay

[Effects](effects.csv) includes all weights, masks, signs, local and fixed sites and the first shuffled realization. [Uncertainty](uncertainty.csv) uses fractional units. The shuffle-minus-across rows compare the real shift with the permutation distribution. Joint-minus-shuffle rows give the difference from the mean shuffled result and its permutation range. [Anchors](anchors.csv) gives disk centers.

The repository includes the two trajectory CSVs. The external grid, terrain and B arrays are pinned in INPUTS.sha256 and accessed read-only in the shared work directory. Run the checkout two levels below that directory with the existing flaphold Python environment (NumPy 2.5.5, SciPy 1.18.1, pyproj 3.8.0). Run `sh run.sh` followed by `shasum -a 256 -c OUTPUTS.sha256` and `git diff --exit-code`. No external service is queried.
