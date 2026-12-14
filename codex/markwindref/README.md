# Private windage audit

The 12 debris records provide information about drift. The latitude supplied to fusion is a model output. The original forward model multiplies 12 scores assuming conditionally independent finds, then normalizes over **21 equally weighted one-degree latitude nodes on a prescribed spherical arc from 40°S to 20°S**. No further flight-path, fuel, BFO or search prior enters that multiplication. The hierarchical alternative in `model/model_c_hierarchy.py` provides a separate evidence calculation. The reported latitude uses its common-origin case.

The relative scores are recoverable on those nodes because the prior is constant there. There is no constraint from this calculation on the shape between or beyond nodes or away from the arc. Models A, B, reverse drift and the pure-climatology variant reuse the same finds. Combining them as independent evidence would multiply the same observations again. A separate analysis using the Réunion flaperon also shares that object's recovery history. The data here do not identify the resulting correlation.

## What changes the estimate

| Calculation | Mean °S | SD ° | Highest node °S | Weight on 35°–40°S |
|---|---:|---:|---:|---:|
| Original forward B | 32.41 | 4.65 | 40 | 33.0% |
| B excluding Réunion | 33.24 | 4.82 | 40 | 41.4% |
| B excluding both airfoils | 33.36 | 4.97 | 40 | 42.5% |
| B restricting delays to 0–180 days | 30.40 | 3.45 | 29 | 18.3% |
| B pooling six simulation seeds | 34.66 | 3.69 | 36 | 62.7% |
| Pooled B restricting delays | 33.77 | 3.60 | 36 | 56.9% |
| Pooled B without the recovery divisor | 26.15 | 3.31 | 24 | 1.6% |
| Empirical drifter model A | 29.15 | 3.99 | 30 and 29 tied | 8.0% |
| Student t with 3 df fitted from B, sampled and normalized at nodes | 31.77 | 4.44 | 32 | 28.7% |

**Selection.** Each class divides the time series of particle densities by its total occupancy in a western Indian Ocean window (cell center ≤66°E and 38°S–0°, at days 300, 330, …, 930). A single particle can contribute at many snapshots while afloat, then once as newly beached. The divisor can exceed one. There is no explicit recovery effort model. The spatial kernel can draw on cells outside this window. Whether this observation rule represents the collected finds is unresolved.

For example, compare pooled scores at 35°S and 25°S. Ratios of class divisors at 25°S to those at 35°S are 6.555/5.083, 3.819/1.796 and 5.077/3.455. Raising these ratios to the corresponding item counts 2, 6 and 4 and multiplying yields **717.9** using unrounded inputs. Undoing the division on each score including its floor takes the relative score at 35°S versus 25°S from 30.00 to 0.0418. Removing the divisor before adding the fixed floor gives 0.0829. Neither alternative establishes how the debris was actually found. This example measures sensitivity to selection.

**Time and smoothing.** The original kernel uses a 60-day exponential with a 180-day nominal cutoff, rounds the oldest snapshot down and the newest up, and assigns zero lag to future snapshots. All 12 finds get 29.2%–39.7% of their *time weights* from snapshots 1–29 days after discovery. Newly beached particles may have arrived earlier in that monthly interval. Restricting timestamps to the nominal window is a sensitivity test. The fixed spatial Gaussian width is 2.5° with longitude scaled by cosine of latitude. Changing the additive floor from 10⁻⁷ to 10⁻⁵ shifts single-seed B from 29.66°S to 34.64°S but pooled B from 34.51°S to 34.83°S.

**Simulation noise.** Six base seeds with 1,000 particles per class per node produce six different highest nodes (40, 33, 28, 38, 36 and 32°S). The southern six nodes carry 13.9%–82.4% across seeds. The pooled diagnostic reconstructs integer counts using the known unit initial mass, sums counts across seeds, and conditions once. It reduces sampling noise without resolving drift physics, class properties, shared forcing, beaching, discovery effort, status labels or selection. A class-weighting stress test uses each class's average log score to limit the influence of correlated records. It shifts pooled B to 32.11°S. The catalog and atmospheric and ocean fields are treated as supplied, without independent validation of physical accuracy or object attribution.

**Approximation.** Using −32.4062 and 4.6524 as t location and scale is a downstream modeling decision. The normalized t score differs from B by total variation 0.347 across the same 21 nodes. The scale of a t distribution with 3 degrees of freedom gives a continuous SD larger by √3. The t's continuous tails extend beyond the input grid. The one-degree scores should not be interpreted as an exact location or used to select a narrow search zone.

## Checks and files

- `nodes.csv` lists signed latitude in degrees north, original B, B excluding the flaperon, B excluding the entire airfoil class, the cached A column at source precision and each B item score. All scores are normalized across nodes to within rounding. Exclusions preserve all remaining class seeds. Multiplying item scores and normalizing reproduces B.
- `B_inputs.csv` and `B_pool_inputs.csv` list signed latitude, class occupancy divisors in snapshot counts per released particle, then natural log scores per item including the floor. `time_check.csv` provides the time-weight diagnostic.
- `profiles.csv` lists normalized node scores and `sensitivity.csv` gives summaries. A_raw is the reconstructed empirical-drifts result. B_pool uses all six seeds. The source_confirmed_tags subset follows the supplied labels. The unconditioned column keeps the numeric floor fixed while unconditioned_matched_floor rescales it with the density.
- `controls.json` reports 4,096 simulated catalogs with a uniformly selected common origin. Held-out seeds supply independent samples of western Indian Ocean occupancy per item. Positions get 2.5° Gaussian noise and are snapped to the grid. Delays are exponential on 0–6 monthly steps. The other three seeds supply the scoring densities. These are same-physics tests on exact monthly dates. They do not test the real collection process or validate the off-grid time rule. Mean absolute error was 2.635° versus 5.237° for constant 30°S. Only 46.3% fell within 2°. Correlation was 0.830 versus −0.032 for random pairs and −0.006 after independent item scrambling. None of 4,096 permutations reached the matched correlation.
- `study.py` checks the raw input hash, catalog, grid, reconstructed log evidence, per-class and combined scores for A and B, B leave-one-out means, wait variants, integer recovery and timing boundaries. Independent tensor contractions agree with the source B score code. Maximum combined node discrepancies versus the rounded source were 4.944×10⁻⁷ for A and 4.922×10⁻⁷ for B.

## Local replay

The input JSON is byte-identical to `results/unblinded_results.json` in the local `agy_swarm_1213/mh370_windage_class_backtrack` cache at revision `a925e9f91bcf5c03e89798b529411d394574b1ff`. The original source modules are in `model/`. The five field and trajectory files and checksums are in `raw/`. The frozen command in `raw/original_command.txt` uses 1,000 particles per node with seed 42, overriding a default of 1,200. The study uses only the A and B forward methods and replays the frozen B settings. Other cached model variants were inspected as supplied.

From a fresh local clone, use CPython 3.12.13 with the versions in `requirements.txt`, activate the environment and run `./replay.sh`. The replay checks its final outputs against Git. It reuses any existing ignored `cache1000/` in the current checkout. All reported checks used macOS arm64 with one numerical-library thread per worker. Cross-platform floating point differences may affect trajectories.
