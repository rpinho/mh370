# Earlier reciprocal passes, private calibration diagnostic

**Estimate K = 1.01231 + 0.02685i, magnitude 1.01266, clockwise angle +1.5192°.** North + i east. This is a forward response in O = S + K(T − S), where O is observed current, S ship velocity and T true current. Inversion would use S + (O − S)/K. No target-period observations enter. This estimate alone cannot establish stability during any subsequent interval.

## Input and replay

The supplied ship.npz has SHA-256 c3b8436c618ef6ae1cc6736d5b0ec4363b8cd1dede5e9f2227c64abef7c17872. The included prior.npz contains exactly its first 19,507 rows, original indices 1711961 through 1731467 inclusive. To rebuild the prefix use `python extract.py /path/to/ship.npz`. From a clean checkout run `python survey.py | diff -u result.txt -` with Python 3.12 and NumPy 2.5.4. The result file reports ordered sensitivity checks and fixed-seed simulations. The bootstrap columns are real part, imaginary part, modulus and angle in degrees.

## Selection and estimate

Use QC 1 for position, time, depth and both current components. Match actual 24 m depth levels from 52.34 to 532.34 m. Approximate ship velocity using the displacement on a sphere between neighboring fixes over about four minutes. Reject durations differing from 240 s by more than 50 s. Among pairs two to 23 records apart and at most 45 minutes apart, require distance <1.5 km, both speeds >3 m/s, direction cosine <−0.8, speed-vector changes to neighboring estimates <0.6 m/s at both ends and ≥5 common valid depths. Thresholds were chosen after inspecting navigation coverage. Different radii change eligible days.

117 contrasts involve 76 unique records on seven separate days. Each day supplies one short reciprocal episode. Median separation is 1.10 km and 34 minutes, with 17 matched depths and 9.66 m/s ship contrast. For each episode compute 1 − Σ conjugate(x)u / Σ |x|² where x is the ship contrast and u is the mean observed current change over the same valid depths at the two times. Average the seven coefficients equally. This avoids weighting an episode by how often records were reused. An alternative mean of episode medians of individual depth ratios gives 1.01195 + 0.02633i. Using one nearest pair per day gives 1.01087 + 0.02861i. The main estimator has an explicit deterministic sensitivity bound.

## Checks

- Seven episode angles all have positive sign. For independent symmetric episode errors under K = 1, 2/128 sign patterns yield at least the observed mean displacement. A phase scramble gives 0/10,000 under the stronger assumption of rotational symmetry. A 50,000-draw episode bootstrap gives central 95% ranges 1.00692–1.01721 for magnitude and 1.297–1.734° for angle. These are conditional on exchangeability of only seven episodes. They omit systematic bias.
- Moving templates onto other steady passages preserves temporal dependence, available-depth matching and the ship contrasts. The reference radius is .007384. An independent resampling of this same track exceeds it 5.52% of the time. Power at a .01 axial displacement is 86–88%. None of 5,000 draws reaches the observed displacement. Quiet legs often span greater distances, lack turn-specific disturbances, and may overlap or repeat across draws. This is a stress test. A further 2,000 synthetic forward observations recover their injected K within 1e−12.
- Shallow minus deep coefficient displacement on common pairs is −.00080 − .00013i. A shared velocity artifact or coherent real flow cancels in this control. The 52 m estimates alone give 1.00882 + .02906i. ±1 fix timing or 4–12 minute GPS baselines span 1.516–1.536° on the original selection. The first four episodes give 1.571° and the last three 1.450°. Bearings modulo 180° span 74–140°. Direction-dependent response, drift and the geographic change along this route remain confounded.
- Tightening separation to 500 m gives 1.646° over five days. Expanding to 2.5 km gives 1.496° over twelve. Including nonreciprocal contrasts and slow ships with velocity contrast >3 m/s gives 1.419° over 23 days. Results from these overlapping subsets are dependent.

## Deterministic sensitivity

Let A bound the magnitude of the paired true current change after averaging the matched depths, ε the velocity proxy error at each observation, and D any extra additive error in each observed mean. All are in m/s. A separate D is important if navigation error enters the reported currents directly. Let J be the episode mean of Σ|x|/Σ|x|², here 0.109055 s/m. Under a fixed K the triangle inequality gives

    |Khat − K| ≤ J (A |K| + 2 ε |1 − K| + 2 D)
    |Khat − K| ≤ J (A |Khat| + 2 ε |1 − Khat| + 2 D) / (1 − J (A + 2 ε))

The second expression bounds the error after rearrangement when the denominator is positive. The script tests the bound for 2,000 draws. For A = ε = .10 and D = 0 the radius is .01208 or at most .684° of angle error. Raising D to .05 gives .02336, and D = .10 gives .03463, enough to include unity. These are hypothetical bounds, separate from sampling variation. With no additive error, unity requires at least one matched mean change of .2708 m/s or more. A true current proportional to ship velocity with coefficient 1 − Khat exactly reproduces the estimate under unity. The script tests that counterexample. No instrument-only proof excludes such a confounder, turn-related biases, or selection effects from QC.
