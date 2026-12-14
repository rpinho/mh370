# Private upstream glide audit

**A concentration of simulated endpoints can reflect optimizer ancestry.** Both highest-count 25 km neighborhoods arise entirely from one original Latin hypercube row per class, including every tied maximum. The satellite score leaves the glide direction unconstrained. These results concern the generator, and carry no geographical probability interpretation.

| All viable rows | Full glide 2a | Recovery glide 2b |
|---|---:|---:|
| Distinct parameter vectors, cruise vectors, Arc 7 pairs and endpoint pairs | 2,822 each | 2,907 each |
| Distinct endpoints at 2 / 3 / 4 decimal degrees | 2,662 / 2,820 / 2,822 | 2,652 / 2,902 / 2,907 |
| Surviving original rows of 40,000 | 19 | 19 |
| Largest family | 771 | 1,057 |
| Inverse sum of squared family shares | 7.53 | 5.20 |
| Most rows within 1 / 5 / 10 / 25 / 50 km of a record | 5 / 37 / 112 / 249 / 515 | 9 / 59 / 141 / 363 / 796 |
| Shift of 25 km peak under equal family weight, all ties | 383–388 km | 143–145 km |
| Alternate glides passing latitude filter | 2,821 | 2,905 |
| Min / median / max shift for those passing | 204 / 251 / 340 km | 113 / 143 / 208 km |

With the archive's outside-search flag and clearance ≥15 km, 1,603 and 1,148 rows remain with 16 and 10 roots. The 25 km peaks then contain 223 and 268 rows from two and three roots. Equal family weighting shifts these peaks 260–264 and 135–142 km. The original mask is only a sensitivity subset. No mask was recomputed for alternate endpoints.

## What generated the counts

The sole upstream repository was mh370_piloted_maneuver_escape at bc67b510a6bf9b3fa1a858799da58c094390f8ee. config.py checks SHA-256 for the raw NPZ, wind inputs and generator files. In src/search_runner.py each class has one seeded 40,000-point Latin hypercube, then eight 15,000-child rounds from the global 250 and up to 35 more per latitude stratum. Clipping generates boundary piles including 37 and 88 rows at absolute relative heading 90°. The last stage can retain the top 1,500 plus 1,500 randomly sampled others before viability checks. Selection depends on endpoint latitude and rank. No proposal corrections are stored. Counting rows or applying a likelihood alone does not recover an endpoint posterior. Original-family diversity is a descriptive index. Neither that index nor the number of ancestors measures independent observations.

In src/engines.py the reported chi2_red is the sum over 12 measurements divided by 12. Arc 7 BFO is excluded. The recovery class imposes a 45-second forward segment, with no explicit 00:19:37 descent BFO fit. Both classes propagate glide after scoring. Changing each relative glide direction by −90° if positive and +90° otherwise stays inside the allowed range. Reintegrating these angles preserved every score, fuel margin, Arc 7 position and reachability flag exactly. This tests the published model's ability to identify the endpoint. It does not validate the physical feasibility of sharp turns or provide prior odds for either heading.

## Reproduction and limits

Run `sh run.sh` with Python 3.13.17, NumPy 2.5.5 and SciPy 1.18.1. The method freeze is d1807b5. replay.py instruments the digest-checked upstream sampler in memory, without editing upstream. It carries each original row number through the same elite and child indices, skips geographic classification, and requires exact matches for six fields across all rows before exporting. lineage.csv uses zero-based NPZ indices and class-local original row and last elite slot identifiers. The latter assigns retained elites their own slot. The replay verifies computational correspondence and relies on the upstream model itself for propagation.

The concentration scan uses a spherical Earth and tests centers at each endpoint. Any radius-r ball containing at least one row is enclosed in the radius-2r ball about any contained row, so the latter maximum bounds arbitrary centers. The spherical approximation may affect threshold cases. Equal weighting of surviving roots is a sensitivity test that overweights small families. At 50 km the full glide peak moves only 18 km using the first maximizer. A large shift at 25 km does not generalize to all scales.

Each of 2,000 synthetic trials checks random points, a planted 12-point cluster and its longitude scramble. The 1 km scan recovered every injection and found no 12-point clusters in either control. Chord and haversine counts agree on all synthetic points and at each real winning center. These checks validate distance calculations only. The first instrumentation attempt lacked a time import. Both class launches are now mandatory in run.sh.
Fresh local clone 9ca47f9 reproduced results.json and lineage.csv byte for byte with zero differences for the six matched fields.
