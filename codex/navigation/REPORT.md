# MH370 · Which side of the seventh arc deserves another look?

12 December 2026 · Independent geometric sensitivity study. No wreckage identified.

**Recommended first step.** Request an audit of actual sonar coverage and detection quality near 35.65–36.05°S, 92.2–92.8°E and, as a counter-test, near 35.68°S, 91.25°E. The former is a better match to continued forward motion after the last log-on. If the aircraft instead remained in a rapid descent, both areas are difficult to reach in the nominal geometry. In that scenario the first place to check is the existing sonar imagery closer to the seventh arc, including terrain shadows and line-end gaps. The coordinates below are geometric probes for requesting data. None is evidence of an actual aircraft contact.

## What the data distinguish

The [ATSB First Principles Review](https://www.atsb.gov.au/sites/default/files/media/5772107/ae2014054_final-first-principles-report.pdf) prioritized the segment around 33–36°S. Simulations suggested a final position likely within 15 nautical miles of the seventh arc, with a wider search allowance of about 25 NM and some westward adjustment. The [CSIRO flaperon study](https://www.csiro.au/en/news/All/Articles/2017/April/mh370) favors the region near 35°S. [CSIRO Part III, §3.1](https://www.atsb.gov.au/sites/default/files/media/5773371/mh370_csiro-ocean-drift-iiil.pdf) restricted its imagery-origin analysis to narrow strips outside the sonar coverage of the time. Its [three proposed origins](https://www.csiro.au/en/news/All/Articles/2017/August/satellite-images-add-to-weight-of-evidence-locating-missing-mh370) depend on unidentified floating objects actually being debris from this flight. Their distance from the arc is partly built into the analysis. Counting their proximity to reconstructed search boundaries as independent confirmation would double-count the same information.

I reconstructed the final timing arc without the prior search model, then overlaid public coverage polygons as a separate test. At the nominal 10 km transmission altitude and 18,400 μs corrected timing, these are the nearest geodesic distances to that arc. Negative means inward, toward the satellite's ground point. The last column describes a hypothetical cap on the total straight-line distance from final log-on to impact of 25 NM, not the ATSB cross-arc width. It gives the smallest angular difference between the incoming modeled track and **net displacement**, sampled across the feasible portion of the arc. It is neither a measured turn nor a simulated trajectory.

| Probe | Distance in km | Distance in NM | Minimum change in net direction |
|---|---:|---:|---:|
| CSIRO 35.6°S 92.8°E | +42.9 | 23.2 | 22° |
| CSIRO 34.7°S 92.6°E | −42.9 | 23.2 | 114° |
| CSIRO 35.3°S 91.8°E | −42.5 | 23.0 | 113° |
| Western gap 35.68°S 91.25°E | −43.4 | 23.4 | 115° |
| Western gap 35.68°S 91.27°E | −42.2 | 22.8 | 112° |
| Eastern gap 35.94°S 92.34°E | +43.1 | 23.3 | 23° |
| Eastern gap 35.61°S 92.78°E | +42.5 | 22.9 | 21° |
| Seabed test 36.020°S 92.230°E | +43.14 | 23.29 | 22.9° |
| Seabed test 35.697°S 92.671°E | +43.00 | 23.22 | 22.4° |
| Seabed test 35.697°S 91.240°E | −42.55 | 22.97 | 112.7° |
| Seabed test 35.87045°S 92.435°E | +43.02 | 23.23 | 22.5° |
| Seabed test 35.717°S 92.644°E | +43.00 | 23.22 | 22.4° |

The five seabed tests use coordinates provided by the parallel coverage investigation. At the last two eastern points nominal distances differ by only 21 metres, vastly below input uncertainty. The satellite evidence cannot discriminate between them. The final two points would require average subsequent descent rates at most 12,361 and 12,367 ft/min under the scenario below. Area totals below stop at 36°S and exclude the point at 36.020°S.

A spiral, recovery, glide, revised arc, or different heading could reverse that preference. The western 91.25°E probe needs about 96° under a zero-altitude arc with the same timing, or about 77° with that altitude and −60 μs. Zero altitude is a geometric limiting case only. The corresponding distance ranges from 12.8 to 29.7 NM across our nine timing/height scenarios. A point coordinate or one sharp boundary understates this uncertainty.

## A timing perturbation flips the apparent coverage advantage

I used the ATSB and Ocean Infinity layers of [arniXIII's pinned public reconstruction](https://github.com/arniXIII/mh370/tree/56af9a46c34eb6349385c6e5fbec6ea43a856124), without its posterior or scores. These are simplified, partly ship-track-derived **footprints**, not sonar-quality masks. A 2 km exclusion around them asks how much open area survives uncertainty in the edges. That allowance is an analyst choice. The [December search resumption reported by Bernama](https://web26.bernama.com/en/general/news.php?id=2645596) postdates this reconstruction. These figures cannot be treated as current square kilometres remaining.

The table uses 33–36°S, symmetric 25 NM half-width, 10 km altitude. Both columns are areas beyond the footprints and chosen buffer, in km². For comparability the nominal arc divides inward and outward in all rows. The shift moves the strip boundary.

| Footprint buffer | Offset added to 18,400 μs | Inward | Outward |
|---|---:|---:|---:|
| 0 km | 0 | 636 | 639 |
| 1 km | 0 | 216 | 428 |
| 2 km | 0 | 69 | 260 |
| 2 km | −22 μs | 92 | 63 |
| 3 km | 0 | 35 | 103 |
| 4 km | 0 | 13 | 2 |

The crossover is near −20 μs at 2 km, also close to that value when the western half-width increases to 27.5 NM. This perturbation is smaller than the 62 μs R600 measurement noise scale in [DST Group, Bayesian Methods in the Search for MH370, §§5.2, 10, Table 10.1](https://www.prl.res.in/~library/gpdf/e-books/Springer_e-books/Bayesian%20Methods%20in%20the%20Search%20for%20MH370%202016.pdf). DST Group also modeled the anomalous R1200 message eight seconds later with a 43 μs scale, reporting opposing residuals for the pair. We use the first burst only, so 62 μs does not represent uncertainty after fitting all observations. This is a sensitivity test, not a posterior. Equal search area does not imply equal likelihood.

For the nominal **15 NM** half-width, 75.7 km² lies outside mapped coverage across approximately 26,663 km². None survives the 2 km buffer. For 25 NM, 1,275 km² outside drops to 329 km² after the same buffer. The largest remaining component in the nominal 25 NM analysis has a geometrical interior near 35.72°S 92.64°E. This location moves markedly as the timing shifts. At −60 μs the largest surviving region is near 35.68°S 91.24°E. The map can identify where missing survey records matter most, but does not justify routing a vessel to one point.

## Independent checks and assumptions

**Timing and frequencies.** [Ashton et al., The Search for MH370](https://doi.org/10.1017/S037346331400068X), Tables 2, 4, 6 and 9 supply the Perth receiver, satellite ECEF states and velocity, timing observations, and frequency corrections. At each burst I propagated the nearest tabulated satellite state by at most 87 seconds with its published velocity. I solved the timing equation on WGS84, using the published bias of −495,679 μs and 23,000 − 4,600 μs for the last burst. The [public communications log](https://www.mot.gov.my/en/Laporan%20MH%20370/MH370%20Data%20Communication%20Logs.pdf) and [ATSB 2015 report, Figure 10](https://www.atsb.gov.au/sites/default/files/2022-12/AE-2014-054_MH370-Definition%20of%20Underwater%20Search%20Areas_3Dec2015.pdf) give raw and corrected signals.

I fit geodesic ground tracks backward from 131 exact-arc endpoints over 27–40°S to the five other timing bursts from 19:41 to 00:11. No prior map, Doppler values, or drift outcomes entered the fits. A constant-speed track has timing residual RMS 7.0–7.2 km over 32–38°S, changing by only 0.17 km across those latitudes. A speed trend of up to 40 knots or 15% slowdown over the last 509 s changes these residuals markedly. The fitted trend reaches its upper bound. No full flight, wind, fuel, turn, altitude, before-19:41, or aircraft performance model is included. This deliberately simple comparison cannot select an exact endpoint.

I separately evaluated five held-out BFO values, excluding terminal bursts and the 23:14 call. The check reproduced the rounded Table 9 predictions for their reference path within 0.75 Hz. For the constant-speed tracks, the BFO RMS minimum is 3.19 Hz around 36.6°S, but 35°S gives 3.52 Hz and 38°S gives 3.50 Hz. All five offsets lie within the paper's illustrative ±7 Hz at sampled latitudes 31.8–40°S. For the slowdown model this narrows to 38.9–40°S. For the speed trend none meet that cutoff. Small changes in the 19:41 prediction dominate that hard cutoff. These models are diagnostics and do not supersede aircraft-specific DST Group inference.

**Descent challenge.** The [ATSB debris and flight analysis, Table 2](https://www.mot.gov.my/my/Laporan%20Siasatan%20Mh370/02-Appendices/Appendices%20Set%207%20-%203%20Appendices%202.6A%20to%202.6C/Appendix2.6C-Search%26DebrisExaminationUpdateIncRightOutbdFlapAnalysis.pdf) estimates 14,600–25,000 ft/min at the second burst under its boundary assumptions. If the average descent thereafter stayed at least 14,600 ft/min, with 10 km available height, zero height loss for the initial eight seconds and ground speed at most 500 knots, the absolute maximum displacement is 500 × (8/60 + 32,808/14,600) / 60 = 19.84 NM. All twelve probes exceed that nominal radius. Even the shortest route to the western 91.25°E probe would need a mean subsequent descent no greater than about 12,250 ft/min under those speed/altitude assumptions. The observed instantaneous descent need not have persisted. This conditional constraint weakens quickly with different timing, altitude or descent.

## What would resolve the choice

1. Obtain line-level georeferenced sonar swaths with usable ranges, shadow masks, altitude, navigation uncertainty and reacquisition history from the 2018 and 2025–26 campaigns, including December. Compare them to actual 2014–17 sonar quality in the two strips and near-arc terrain. Vessel positions alone cannot resolve this.
2. Jointly refit both final timing bursts with their respective channel calibrations and error dependence, then propagate descent scenarios using feasible terminal trajectories. A credible estimate of the timing correction and terminal altitude is more discriminating for these fragments than finer grid spacing.
3. Re-rank only if the same region remains poorly covered across these tests. An aircraft identification would require actual seabed imagery and authoritative confirmation.

## Reproduction

Run from this directory with Python 3.12. Tested versions are NumPy 2.5.5, SciPy 1.18.1, pyproj 3.8.0 and Shapely 2.2.0. The first four scripts need no external files. The last two read the pinned `atsb_coverage.geojson` and `oi_coverage.geojson` from the repository's `out/` directory via the local sibling directory `../mh370`. The final script verifies SHA-256 hashes, checks map distances against four geodesic calculations within 25 m and repeats the overlay with finer buffer discretization.

    python navigation.py
    python doppler.py
    python displacement.py
    python descent.py
    python gaps.py
    python robustness.py

CSV tables preserve full computational precision for replication. Their decimal places should not be interpreted as observed accuracy. The endpoint profile and Doppler tables use positive southern latitudes. Geographic point tables use signed latitudes.
