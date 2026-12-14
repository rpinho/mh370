# MH370 grid audit · the broad region repeats, the individual square moves

Private, unblinded follow-up to the [Antigravity grid](https://doi.org/10.5281/zenodo.25172634), upstream commit 9c200c9. The original estimate puts its leading 10 by 10 nautical mile square near 32.64° S, 97.35° E. Four fresh optimizer runs produced four different leaders. Retain the region as a hypothesis. No direct observation here identifies wreckage, intent or a search priority.

## What repeats

The upstream [trajectory replay](../../markendref/src/README.md) recovered all 5,729 glide records. I integrated Gaussian cell probabilities for both flight scenarios and applied the three latitude factors at cell centers. I reused the upstream probability-of-detection array. My calculation reproduces 75.98% modeled detection, a 66.69% glide share conditional on missed detection, and 14.43% mass in the original ten squares. Total variation from the distributed final grid is 0.00627. Reconditioning its stored prior directly agrees with its posterior within 1e−9 per cell. This verifies the arithmetic under those assumptions. It cannot establish that the detection rates or flight scenarios are correct.

I then repeated the adaptive trajectory generator from scratch with four new seed pairs. The exact original run served as a control. All model choices, including the search mask and the 75% unpiloted / 25% glide mixture, stayed fixed. [Restart results](restarts.csv) and [circle comparisons](broad.csv) show where the model is stable.

| Run | Distance from old leader to new leader | Rank of old leader | Original ten squares, total weight | Inside 100 km of old leader |
|---|---:|---:|---:|---:|
| Original reconstruction | 0 km | 1 | 14.43% | 31.81% |
| 1 | 152 km | 17 | 5.81% | 26.03% |
| 2 | 38 km | 36 | 7.73% | 29.54% |
| 3 | 227 km | 5 | 8.19% | 29.18% |
| 4 | 174 km | 34 | 4.90% | 28.67% |

The average of the four new glide grids, mixed before transport weighting, puts the original square second. The full 100 km circle covers about 31,400 km². These circles use cell centers, WGS84 distance and no partial-cell weighting. The 100 km test was added after seeing the peak moves. All runs share model structure. Their spread describes numerical sensitivity, not a confidence interval for the crash.

## Why individual squares are fragile

- Each glide class has descendants from just 19 starting rows. In [families.csv](families.csv), recovery-glide root 35624 (encoded as 135624) accounts for 87.94% of glide weight in the original first square after transport and search conditioning. Omit it and that square ranks 118. Inverse family size weighting moves the maximum 151 km. Neither alternative is a corrected posterior. The optimization kept the best fits population-wide and within latitude bins, then resampled their descendants without a stored proposal density. A hundred million draws from that distribution do not repair that selection.
- Satellite scoring in this implementation ends before the glide and omits the descent-affected last frequency reading. With the same cruise and fuel scores, replacing the selected final track changes by uniform one-degree midpoint integration over ±90° retains the original leading square, but the original ten collectively fall to 6.31%. Centering that distribution on zero with a 15° standard deviation moves the peak 101 km. Turning every track 90° within the allowed range retains none of the ten. The latter is a counterexample, not a claim about the pilot. Alternate headings inherit cruise-path selection. The script reuses the upstream wind integrator, which advances time by a batch average. Its baseline discrepancy is under 0.00001° per coordinate. Half-cell spacing and alternating angle checks are in [comparison.csv](comparison.csv).
- Shifting 10 NM square boundaries on the stored grid moves the leader over 100 km in 4 of 25 alignments. Changing the assumed recent operation swath from 3 to 8 km leaves it first. Removing the Australian beach factor moves it 186 km. Restricting glide rows to nonnegative nominal fuel margins moves it 114 km. Negative margins are allowed under upstream fuel uncertainty. [Tests](origins.csv) use complete squares only.
- The model’s inference that glide outweighs unpiloted descent after missed detection depends on the assumed starting mixture. The break-even glide fraction is 14.27% at baseline detection. At the published mixture, reducing all detection probabilities to 86.18% of their assumed values removes the glide majority. Reducing them to 75% moves the leader 355 km. These are sensitivity thresholds. There is no measurement that fixes this multiplier.
- The upstream code separately normalizes latitude-weighted maps before imposing the 75/25 pre-search split. If the same split were instead imposed before those latitude factors, the glide share after missed detection would be 90.03%. These answer different questions. Neither is an observed probability of a piloted glide.

[Separate coverage check](../../marknewcoverage/src/README.md) places both leading centers outside the examined Phase 2 layers and the 2018 chart. A 10 NM radius around the second crosses the chart edge. A disk is larger than the ranked square. Missing high-resolution bathymetry for 62.2% of weighted grid mass is a data limitation. No inference that a site was never searched follows.

## Reproduction and next tests

Run sh replay.sh from a fresh sibling clone using the local Python environment. config.py pins upstream code and wind data. INPUTS.sha256 covers the copied seventh arc, transport summaries, reference grid and endpoints. seed.py instruments the locked search routine to retain family IDs. rank.py independently reconstructs the grid, tests 4,096 planted and shifted cell assignments, 8,192 odds identities, and reports all variants. The upstream armada mask remains an assumption. Full seed runs are in seeds. The code has no publication step.

The next discriminating test is a fresh trajectory calculation with explicit sampling weights and a likelihood for the terminal frequency sequence. Check descent, recovery height and turn feasibility independently before allowing glide headings to concentrate. Compare the region against authenticated underwater navigation and reacquisition records if available.
