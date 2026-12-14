# Western Australian non-recovery and MH370

Private methods audit. The observable is zero **reported, attributable** recoveries in WA against western Indian Ocean (WIO) finds. A model of that split may weakly disfavor the far southern arc. These records do not distinguish 32–36°S at two-degree resolution and do not establish a calibrated positional likelihood.

## Data

* [Malaysia Safety Investigation Report, tables 1.12A and 2.6A](https://www.mot.gov.my/en/MH370%20Investigation%20Report/01-Report/MH370SafetyInvestigationReport.pdf#page=438) lists 3 confirmed, 7 almost certain and 8 highly likely items. Two additional items are likely. The source K=18 matches the first three grades combined. Items 11 and 15 were found together at Riake on 6 June 2016 and 16 and 18 together at Antsiraka on 12 June. Collapsing those pairs gives 16 collection events at most. This does not establish how many independent ocean routes occurred. Items 2 and 27 also come from the same named fairing. Recovery dates bound possible beaching dates from above. The report describes a selected examination series, with no census denominator for either coast.
* [CSIRO, section 3.2](https://www.atsb.gov.au/sites/default/files/2024-02/mh370_ocean_driftv29.pdf#page=23) describes a trade-off between WA observer density and reporting awareness. It identifies anti-correlated east/west destinations. Field trials support undrogued drifters for some low-windage fragments, while flaperon motion differs. Neither the number of litter items collected nor population per km measures the chance that an arriving part survives, is seen, reported, recognized and attributed within the observation window. No paired estimate of this probability was present in the inputs.
* NOAA AOML [Global Drifter Program](https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.html), Lumpkin and Centurioni (2019), [dataset DOI](https://doi.org/10.25921/7ntx-z961), accessed 2026-12-13, CC BY 4.0. This study used data collected and made freely available by the NOAA Global Drifter Program. The two fresh ERDDAP queries in fetch.sh yield ends.csv and event6.csv. All 526 daily-track IDs match a unique metadata record after applying the cache's Blake2b hash. Code 1 indicates a buoy judged aground. End location is the last good fix and can differ from the grounding site. These additional fields validate the proxy on the same buoys. They do not supply independent MH370 observations.
* wa_beach_unblind.json is the designated frozen input, byte identical to the local source cache. Only A and B counts are used. Full replay uses hash-checked original daily fixes and monthly mean U in mh370_drift_bayesian/data. The proxy uses the original first entry in each ±2° latitude by ±3° longitude box followed by a fix within 1,095 days in a 2-cell expansion of missing grid values or a WIO island rectangle. Two 0.25° cells correspond to about 56 km in latitude alone. Missing grid vectors need not indicate land. The daily cache stops at 120°E, short of the classifier's 125.25°E boundary. The end metadata use the full region. The source WA box also omits much of the eastern south coast. Source geometry retained for comparison.

## What the data support

The independent extraction recovers all 33 counts across 11 latitude bins. There are 1,894 entries and 526 distinct drifters. Among 43 different IDs with at least one WA proxy hit, 23 have a corresponding WA grounding within the window for at least one such entry. WIO gives 66 of 104. Unmatched outcomes include lost transmissions and cannot all be classified as errors. Repeating each ID across bins is legitimate for marginal summaries, but treating these as independent observations or shuffling individual entries is invalid.

For a comparison without duplicated IDs, take each drifter's first daily fix within a radius of any waypoint, breaking simultaneous matches by smaller distance. This rule uses no future path. It can preferentially select the edge of a sequence of waypoints. Distances use local equirectangular geometry, and event6 independently uses great-circle distance. Broad groups and radii are exploratory and were chosen during the audit.

| Radius | 20–30°S | 32–36°S | 38–40°S | One-sided exact p |
|---|---|---|---|---|
| 100 km | 1, 31 of 144 | 0, 9 of 52 | 10, 22 of 139 | .0575 |
| 150 km | 1, 29 of 151 | 1, 8 of 43 | 14, 28 of 181 | .1801 |
| 200 km | 1, 27 of 147 | 1, 9 of 48 | 19, 30 of 223 | .0776 |

Numbers are WA, WIO groundings of total distinct entries. Tests compare the WA share among known destinations for the middle and southern groups. The 100 km comparison conditional on entry year gives p=1/7 (.14448 in 50,000 scrambles). Only five years have both a middle-group observation and a WA grounding. These tests assume exchangeability within the chosen strata and exclude unknown outcomes. The test assesses historical drifter destinations, not a crash latitude. Undrogued at entry gives 0, 8 of 33 vs 8, 21 of 115. February–April only gives 0, 2 of 15 vs 2, 1 of 22. At 32°, 34° and 36° separately the 100 km counts are 0/3, 0/4 and 0/2 (WA/WIO). Any rank among them would reflect the sample size and prior. In fresh six-hour data ±45 days around 8 March 2014, one drifter was within 100 km of any 32–40°S waypoint, at 32°S, still drogued. There were no undrogued analogues in those circles.

Of the 335 drifters in the 100 km comparison, 229 stopped transmitting. WA groundings in this sample range from 188 to 606 days and WIO from 192 to 1,021 days. An illustrative competing-risk calculation treating non-grounding losses except pickups as independent censoring changes the southern WA/WIO ratio from 10/22=.455 to .11715/.44568=.263. Aalen–Johansen incidence is checked against inverse censoring weights. Only five southern drifters remain at risk at day 1,095. This adjustment cannot correct informative battery loss, drogue changes or dependence on deployment cohort.

## Likelihood audit

Let x be the WA fraction among WA and WIO landings. Let R be WA/WIO relative recovery efficiency. With independent thinning and exchangeable objects, conditional on K reported finds the zero-WA probability is [(1−x)/(1−x+Rx)]^K. This conditioning removes unknown common abundance at fixed x and R. It is not the probability of zero WA given a known number of launched objects. If K itself is modeled, propagate that model jointly. For free R the observation alone cannot identify x. As R approaches zero all candidate likelihoods approach one. Avoid using the destination count twice in a separate WIO arrival model. A conditional time/location model given WIO destination could be combined coherently if it shares the relevant latent trajectories and selection process.

The calculation integrates x under Beta(WA+.5,WIO+.5), and where indicated ln R under N(0,.97²), as an illustrative conditional predictive model. Quadrature agrees with beta identities at R=1 and with a second higher-order implementation. Beta-binomial concentration 2 represents strong shared dependence, with intraclass correlation 1/3 at fixed x,R. This concentration, the lognormal prior, and relative effort scenarios have no empirical calibration here. For the 100 km middle/south groups, the likelihood ratios are

| Assumptions | Ratio |
|---|---|
| K=18 independent, R=1 | 124.79 |
| K=18 independent, lognormal R | 14.35 |
| K=16 independent, lognormal R | 12.22 |
| K=18, concentration 2, lognormal R | 3.26 |
| K=3 independent, lognormal R | 2.38 |
| K=3, concentration 2, R=.15 | 1.14 |

The lognormal R, K=18 independent comparison at **34° vs 40°** in the original boxes gives 16.56 for the daily coastal proxy and 16.43 for NOAA groundings. The supplied physical simulation instead gives 1.07, higher windage .76, and an eastward 1° shift .86. Simulated particle counts constrain Monte Carlo error only. Their monthly forcing, later climatology, common uncertain drift physics, absorption at coastal proximity, and assumed windage distribution introduce structural errors. Different simulation seeds also differ among scenarios. The physical and empirical proxies share inputs and cannot be multiplied. The 34°/32° contrast gives .86 for the empirical proxy, 1.02 for groundings and .91 for the physical base case.

## Reproduction

Run `./replay.sh full` from a clean clone. Set PYTHON and GDP_DATA for other locations. Without full, the checked-in extracts suffice. Python 3.12, numpy 2.5.5, scipy 1.18.1 and netCDF4 1.7.5.1.post1 were used. fetch.sh optionally refreshes time-varying NOAA data in the parent directory, leaving the pinned inputs intact. Compare before replacing them. Triples in the scenario output are the two marginal zero probabilities and their ratio. The pooled groups are weighted by empirical drifter exposure within each band, without an arc prior. They serve as stress tests only.

Controls use 20,000 simulated datasets per case at the 9 vs 32 known destination sample sizes. One-sided Fisher rejection at .05 is 1.30% at equal .25 shares and zero after scrambling a fixed 10 of 41 WA labels (minimum attainable p=.05754). Power is 19.84% at .08 vs .31 and 99.19% at .02 vs .65. A separate 200,000 independent Poisson pair check gives .261731 conditional zero frequency vs .262144 expected. These checks validate the calculation and show weak power at the observed scale. They do not validate transport or discovery assumptions.
