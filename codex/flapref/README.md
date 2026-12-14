# Day 30 synthetic drift referee

**An apparently excellent classifier accepted the correct disk only 3.3% of the time once it could decline implausible cases.** A model trained on the coarse simulations got 98.4% right when forced to choose between A and SE on daily data at the same spatial resolution. Yet 96.7% of those points were too far from **both** classes under a separately calibrated 95% distance test. High accuracy in a forced choice can hide large model discrepancies.

Private, 13 December 2026. This test uses simulated positions after 30 days. No field observation establishes a release point. The classification percentages cannot be used as probabilities for MH370.

## Different current grids

Each test uses fresh independent draws within each of six 10 km disks. Four disjoint train/test repetitions, each 512 per site for training and 512 for testing. The two-class test uses A and SE, about 120 km apart. The forced classifier chooses the closest simulated endpoint on WGS84. A separate calibrated test holds back half the training data for each label to ask whether the position fits either class. Its columns give the probability of accepting the assigned label and of rejecting both labels in these simulations. A case can accept both.

| Training → test | Forced accuracy | A correct | SE correct | Accept truth | Neither fits |
|---|---:|---:|---:|---:|---:|
| Coarse → coarse | 100.0% | 100.0% | 100.0% | 95.7% | 4.3% |
| Coarse → daily | 98.4% | 96.7% | 100.0% | 3.3% | 96.7% |
| Coarse → finer space only | 53.2% | 45.6% | 60.9% | 20.9% | 78.7% |
| Coarse → native | 69.6% | 93.4% | 45.8% | 5.2% | 87.7% |
| Native → coarse | 67.1% | 72.2% | 61.9% | 14.3% | 72.0% |
| Native → native | 99.5% | 99.1% | 100.0% | 95.7% | 3.8% |
| Native → native, extra turn reduced from 20° to 10° | 79.3% | 100.0% | 58.7% | 12.5% | 75.2% |

Coarse → native median nearest training distance was about 10.2 km, compared with 0.31 km for matched coarse runs. A separate random seed gives 68.1% forced and 85.2% rejecting both. A larger template of 2,048 per class gives 70.3% forced. Chord vs ellipsoid distances agree on all 4,096 primary coarse → native assignments. Using a fourth-order solver or ellipsoidal motion on the native test instead changes matched accuracy by less than 0.1 percentage point. These controls make a numerical or distance-convention explanation unlikely.

Six simultaneous labels expose a second problem. In the coarse → native test accuracy falls to 61.3%. Two easier outlying classes score 100% each, while the other four average 41.9%. Even using native training and native tests A scores only 54.9%. A and index12062 are 3.20 km apart. The planar 10 km disks overlap by 79.72% and one million direct geodesic samples give 79.65%. For equal priors the two overlapping uniform planar disks alone allow only 60.14% ideal accuracy even at launch. A shared deterministic flow or shared observation noise cannot create new information about which disk generated that point.

## How exact does the position have to be?

We injected **hypothetical** Gaussian noise per horizontal coordinate. With native training and native tests the independent-trial kernel classifier accounts for the known noise size. The final column separately bounds the best possible equal-prior accuracy for a hypothetical observation generated from the **finite training mixtures**. This bound refers to those specific simulated clouds and noise, not to all possible endpoints. It uses the average over four folds. No noise level is inferred from actual debris or calibrated from drifters.

| Noise per axis | Nearest | Kernel | Finite mixture best |
|---|---:|---:|---:|
| 1 km | 99.0% | 99.2% | 99.56–99.90% |
| 5 km | 92.1% | 95.5% | 95.47–95.83% |
| 10 km | 81.5% | 88.4% | 89.03–89.39% |
| 20 km | 66.0% | 78.0% | 78.10–78.46% |
| 50 km | 55.5% | 62.3% | 62.39–62.75% |
| 100 km | 52.1% | 54.9% | 55.05–55.41% |

At 20 km the two noisy finite mixtures overlap by roughly 43–44%. The same kernel rule reaches only 65.3% on coarse → native tests. Unknown changes in wind, waves, baseline model, time in water, damaged-object response and systematic current errors would require different tests. The next useful measurement would be independent contemporaneous tracks in this rough region whose day-30 endpoints and release disks are both observed. Matched simulated controls alone cannot establish that transfer.

## Replay

Run `sh replay.sh` in a sibling clone with PY set to the Python interpreter and cc on PATH. The validated raw monthly files, prior compressed meteorological inputs and original reference ensemble stay local. See [methods](METHODS.md), [fresh classifications](scores.csv), [class acceptance](acceptance.csv), [six-way](full.csv), [noise tests](noise.csv), [density integration](grid.csv), [alternative bound](cap.csv), [seed repeat](repeat.txt) and [raw pins](pinned.csv). No external posting.
