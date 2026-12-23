# MH370 | Seventh-arc probabilities after two corrections

**This analysis does not locate MH370.** It estimates how the recorded search outcome changes the relative weight of regions under three assumptions about the final minutes. The results depend on a flight model, incomplete coverage maps and assumed detection rates. They provide no basis for telling families that a location has been established.

**The largest change across scenarios is where the remaining probability falls relative to the search footprint.** With a 10 NM spread, 94.86% remains on ground modeled as searched. With a 25 NM spread, the uncovered NW and SE flanks together carry 35.81%. At 45 NM, 44.53% lies beyond the available maps, where coverage is unknown. The southern 39.2–40.0°S band carries less than 0.5% across all offsets in each of these three calculations.

[Reproducible script](scripts/unified_posterior.py) · [Full numerical results](results/unified_posterior.json)

## How much probability remains?

All main results condition on a **seventh-arc crossing at 32–40°S**. Latitude means the nearest point along the reference arc. A seabed pixel's own latitude can differ considerably. The scenarios use a zero-mean Gaussian displacement perpendicular to the arc. The standard deviations describe spread in nautical miles (NM), not maximum glide distances. Each column is a separate scenario.

| Probability | Steep, 10 NM | Moderate, 25 NM | Long, 45 NM |
|---|---:|---:|---:|
| No detection given crossing in 32–40°S | 11.0170% | 25.5111% | 48.7251% |
| Crossing in 32–40°S **and** no detection, relative to the full corrected replay | 10.9257% | 25.2998% | 48.3214% |
| Share of the remaining in-domain probability at 39.2–40.0°S, all offsets | 0.4704% | 0.4103% | 0.3575% |

The first row is the probability left after applying the search likelihood, before renormalization. The second also accounts for the 99.1715% of the corrected trajectory weight inside the domain. No search likelihood was estimated for crossings outside it. The third row and the two tables below condition on no detection as well as the latitude domain.

### Where that remaining probability falls

These rows are mutually exclusive and sum to 100% per column before rounding. “Uncovered” means inside a terrain tile and outside all modeled search footprints. “Off map” means the available tiles cannot establish coverage. Negative offsets point NW toward the satellite.

| Region | 10 NM | 25 NM | 45 NM |
|---|---:|---:|---:|
| **Already searched in the model**, any offset | **94.8645%** | **33.1898%** | **11.8663%** |
| Uncovered within 25 NM, **39.2–40.0°S** | 0.1634% | 0.0535% | 0.0176% |
| Uncovered within 25 NM, 32–39.2°S | 2.5833% | 1.4215% | 0.4858% |
| Uncovered NW flank, 25–45 NM | 1.5035% | 29.8201% | 18.1214% |
| Uncovered SE flank, 25–45 NM | 0.1379% | 5.9871% | 3.9213% |
| Uncovered 45–65 NM, both sides | 0.0040% | 15.4659% | 21.0565% |
| Off map within 65 NM | 0.7434% | 10.4078% | 14.0307% |
| Beyond 65 NM, both sides | <0.0001% | 3.6542% | 30.5005% |

The broader 39.2–40.0°S total overlaps the searched ground and flanks. For example, at 10 NM, 0.2902 percentage points of the 0.4704% southern total fall on searched ground and 0.1634 points fall on uncovered ground within 25 NM. Opus's smaller box C, restricted to uncovered ground at 39.4–40°S within 15 NM, carries 0.1381%, 0.0317% and 0.0096% respectively.

Counting **all** ground at 25–45 NM, including searched and off-map portions, gives NW shares of 1.9428%, 33.0214% and 19.9848%. SE shares are 0.6575%, 10.8538% and 6.7643%. These are alternative summaries and overlap the table.

### Along the arc, including all offsets

| Arc latitude, °S | 10 NM | 25 NM | 45 NM |
|---|---:|---:|---:|
| 32–33 | 3.1821% | 3.8978% | 3.4565% |
| 33–34 | 5.8281% | 7.5076% | 7.0615% |
| 34–35 | 11.1852% | 12.5680% | 12.0214% |
| 35–36 | 19.3132% | 18.6697% | 18.5712% |
| 36–37 | 21.9586% | 21.0882% | 21.8973% |
| 37–38 | 23.2751% | 21.8728% | 22.3746% |
| 38–39 | 13.8366% | 12.9966% | 13.3085% |
| 39–39.2 | 0.9507% | 0.9890% | 0.9515% |
| 39.2–40 | 0.4704% | 0.4103% | 0.3575% |

The search outcome alone is 2.32 times as likely under 25 NM and 4.42 times as likely under 45 NM as under 10 NM. Those likelihood ratios do not establish how the flight ended. No prior odds on the three scenarios or additional final-descent frequency likelihood have been imposed.

## What changed in the calculation

1. **Arc 6 frequency.** The [logged message](../../mh370_megaswarms_1223/corpus_mh370_hub/codex/markclockdata/messages.csv) at 00:10:59.928 UTC on 8 March 2014 records 252 Hz. Following [Astra's replay](../../mh370_megaswarms_1223/swarm_astra63/track1_bto_bfo_radar_kinematics/scripts/replay.py), the script uses all 196,353 retained proposals. The original fuel and distance gates admit 120,123. Starting from log weight `−log_q − χ²/2`, it adds `[r² − (r − 12/4.3)²]/2`, where `r` is standardized residual column 10, counting from zero. Only that observation changes. Mean crossing latitude moves from 33.4833°S to 36.2905°S. Effective sample size falls from 78,128 to 39,521. The corrected 39.2–40°S weight is 0.3240% of the full replay, or 0.3267% conditional on 32–40°S.

2. **Terrain and detection.** The [Opus calibration](../../mh370_megaswarms_1223/swarm_opus56/track2_sonar_gaps_bathymetry_search/scripts/02_pod_calibration.py) uses 531.73 km² of shadow and terrain gaps and 2,510.09 km² of low-confidence data. Against a 95% flat-ground probability of detection (POD), the equivalent terrain loss is `0.95 × 531.73 + (0.95 − p) × 2510.09`. This gives **1,132.666 km²** at p = 0.70 and **1,634.684 km²** at p = 0.50. The script reproduces **14,408.897 km²** under the old terrain law over 119,778.94 km² of modeled imagery. These figures express reductions in expected detection as equivalent area. They are not mapped holes or measured chances of recognizing debris.

3. **Separate the flat-ground assumption.** Opus fits the fractional terrain penalty. The multiplier on both terrain scales is 4.498623 centrally and 3.715501 at the low-confidence floor, versus 1 originally. The main run follows the [Opus synthesis](../../mh370_megaswarms_1223/swarm_opus56/synthesis/BLIND_SYNTHESIS.md) and holds flat-ground ATSB POD at 90% to isolate the terrain correction. At 90% the same fractional penalties imply 1,073.052 and 1,548.648 km². Both 95% runs below retain the catalogue's absolute loss figures.

| Probability of no detection within 32–40°S | 10 NM | 25 NM | 45 NM |
|---|---:|---:|---:|
| 240 Hz, original terrain, 90% | 21.8389% | 37.8890% | 58.7956% |
| 252 Hz, original terrain, 90% | 21.8515% | 33.9872% | 54.4136% |
| 240 Hz, calibrated terrain, 90% | 11.5228% | 30.6709% | 54.2251% |
| **252 Hz, calibrated terrain, 90%** | **11.0170%** | **25.5111%** | **48.7251%** |
| 252 Hz, low-confidence floor, 90% | 11.4005% | 25.8086% | 48.9241% |
| 252 Hz, calibrated terrain, 95% | 6.5689% | 22.1474% | 46.4733% |
| 252 Hz, low-confidence floor, 95% | 6.9725% | 22.4599% | 46.6823% |

## Map and numerical checks

The calculation uses 7,634,953 [Opus terrain pixels](../../mh370_megaswarms_1223/swarm_opus56/track2_sonar_gaps_bathymetry_search/scripts/01_build_grid.py). The 2014–17 mask takes the maximum of four imagery fractions at a 50% threshold. The 2018 mask uses traced Ocean Infinity shading. The inferred 2025–26 footprint covers 8,512.04 km² on these tiles, using 3.2 km around slow vessel fixes with at least three fixes within 15 km. This proxy cannot confirm actual sonar deployment or acceptance.

At a covered pixel, POD is `p₀ exp(−[(slope/θ)² + (relief/h)²]/k²)`. The ATSB scales are 15° and 150 m. The 2018 scales are 25° and 220 m with p₀ = 0.92. The later proxy uses a constant 0.92. Overlapping campaigns multiply their miss probabilities, which assumes independent misses. Shared terrain or interpretation errors could violate that assumption.

For each 0.01° crossing interval and 0.5 NM offset interval the script multiplies the corrected trajectory weight by the Gaussian CDF difference and allocates that mass by pixel area. It extends only the grid geometry beyond the tile edges to count missing area. Off-map ground and Gaussian tails beyond ±65 NM receive zero detection credit. At 45 NM, conditioning on the mapped pixels alone would raise the searched share from 11.87% to 21.39%. The wide scenario is particularly sensitive to unknown coverage.

The script sums prior mass times miss probability and divides each regional sum by that total. The [original Opus mapping](../../mh370_megaswarms_1223/swarm_opus56/track2_sonar_gaps_bathymetry_search/scripts/05_posterior.py) uses 0.25° × 2.5 NM cells, idealized areas and edge clipping. Its direct replay with the 252 Hz prior and the requested 32–40°S limits gives the following comparison.

| Direct Opus mapping | 10 NM | 25 NM | 45 NM |
|---|---:|---:|---:|
| Probability of no detection | 11.0570% | 25.5734% | 48.7580% |
| Searched share after no detection | 94.4610% | 33.0747% | 11.8479% |
| Uncovered 39.2–40°S within 25 NM | 0.4359% | 0.1413% | 0.0464% |
| Uncovered NW flank, 25–45 NM | 1.5767% | 29.8217% | 18.1239% |
| Uncovered SE flank, 25–45 NM | 0.1491% | 6.0025% | 3.9255% |

The primary grid places a boundary exactly at 39.2°S. The original quarter-degree cells spread weight across that cutoff and across a steep drop in trajectory density near the search edge. At 10 NM the uncovered southern share is 0.4359% with the original mapping, 0.1746% at 0.05° × 2.5 NM with explicit missing area, and 0.1634% on the primary grid. The three replay seeds separately give 0.0980–0.2130% on the primary grid. This spread is a stability check, not a confidence interval. Only about 142 effective draws support 39.2–40°S and about 24 support 39.4–40°S.

The numerical sums are deterministic for this discretization. Extra digits allow auditing. They do not represent physical accuracy. The inherited fuel model, flight-path assumptions, cross-arc spread, coverage proxies and local detection rates all remain uncertain. No other latitude priors were multiplied into this replay.

## Reproduce offline

Run from this directory with the existing Opus environment (Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1).

```sh
../../mh370_megaswarms_1223/swarm_opus56/track2_sonar_gaps_bathymetry_search/.venv/bin/python scripts/unified_posterior.py
```

The script reads the archived draws, calibration, pixel tiles, message log, reference arc and vessel fixes. It writes `results/unified_posterior.json`. Use `--data-root` for a relocated open-science tree and `--output` for a separate run. The JSON records input SHA-256 hashes, versions, per-seed checks, the direct Opus comparison, sensitivities and region totals as fractions. Within each `primary` scenario, `prior` precedes the search update, `remaining` includes the miss likelihood, and `posterior` divides by `p_no_detection`.

Checks cover the archived and corrected means and effective sample sizes, terrain losses, footprint area, arc geometry, Gaussian tails and mass conservation. The direct comparison agrees with an independent call to Opus's prior function to within 10⁻¹² in probability. Repeated runs produced byte-identical JSON.
