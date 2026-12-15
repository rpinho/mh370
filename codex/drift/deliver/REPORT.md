# Can ocean drift distinguish the northern survey gap?

**12 December 2026. No.** Surface drifters show a route from the southern Indian Ocean toward Réunion from several candidate areas. The evidence does not justify locating the aircraft in a particular survey gap. Keep the northern gap on the list for a sonar records check. Give it no extra weight from these tracks.

![Two measured histories from other years, including buoy 64052 near two candidate areas](tracks.png)

## One buoy, two apparent origins

NOAA buoy **64052** passed within 3.1 km of the western sample W on 10 April 2007, then within 14.9 km of the northern sample A on 2 May. It eventually came within 227 km of Réunion. Start the clock at the first six-hour position within 50 km of each sample. The time to first come within 300 km of Réunion is 522.25 days from W and 495.75 from A. A 500-day cutoff scores only A. A 525-day cutoff scores both, from the same trajectory. A tighter 200 km destination radius scores neither. [Exact times and distances](examples.csv)

Buoy **300234066023030** came within 11.5 km of the southeastern sample in October 2022 and 164 km of Réunion in February 2024. Both buoys had lost their underwater drogues before the local passages. Neither reached Réunion. Both moved east over the first 30 days from the relevant circles, so immediate westward travel is a poor requirement for a later trip west. The examples were selected after examining outcomes to expose weaknesses in a cutoff rule.

The flaperon was found on Réunion on 29 July 2015, **508 days after 8 March 2014**. Discovery could lag beaching. No inference that a drifter followed the flaperon's route is warranted. [ATSB account and CSIRO reports](https://www.atsb.gov.au/csiro-mh370-drift-reports)

## What was observed in 2014?

The [NOAA six-hour archive](https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.html) has no position in the entire 31–39°S, 88–97°E box between 7 February 00 UTC and 22 April 06 UTC 2014, exclusive. At 00 UTC on 8 March, the nearest position in the wider regional query to each candidate belonged to buoy 101706 at 33.637°S, 98.879°E with drogue attached. A trajectory from a different year cannot fill this gap. Separate search buoys deployed by AMSA, satellite altimetry and ocean models are outside this NOAA test.

| Sample | Latitude south | Longitude east | Distance to A | Nearest NOAA fix at 00 UTC, 8 March 2014 |
|---|---:|---:|---:|---:|
| A | 34.81045° | 92.69278° | 0 km | 583 km |
| B | 34.81773° | 92.70389° | 1.3 km | 583 km |
| C | 34.78569° | 92.62271° | 7.0 km | 589 km |
| W | 35.697° | 91.241° | 165 km | 735 km |
| SE | 35.870° | 92.435° | 120 km | 639 km |

[Position check](march_summary.csv) · [Wider regional snapshot](march.csv)

## Temporal holdout and sensitivity

The [test plan](PLAN.md) used one first encounter per buoy per site. The primary test asks how many buoys were west of their entry position after 30 days. A start within 50 km is an area analogue. A and B shared 50 IDs out of 51 distinct IDs across their circles. A and W shared 29, A and SE shared 27. Sample columns cannot be treated as independent.

| West after 30 days | A | W | SE |
|---|---:|---:|---:|
| All 50 km encounters, 1990–2017 | 9/36 | 11/36 | 8/32 |
| Later years, 2018–24 | 2/13 | 5/12 | 2/8 |
| All years, only earliest of these three areas per buoy | 4/13 | 11/40 | 5/23 |
| Undrogued, February–April only, 50 km | 5/10 | 6/13 | 4/8 |
| Undrogued, February–April only, 125 km | 6/19 | 7/19 | 8/23 |

The initial apparent advantage of W over A reverses on retaining one area per buoy. In the seasonal, undrogued 50 km subset only **one** later-year buoy contributed usable tracks, visiting both A and SE. At 125 km there are eight such later-year buoys across the three areas. No stable site ranking survives these choices. At the broad northern and southern controls, respectively, the historical west fractions were 15/38 and 3/33. In later years they were 8/22 and 8/20. Even this broad historical contrast failed to repeat on that measure.

Only 23 of the 51 starts at A, 17 of 48 at W and 19 of 41 at SE have the full 500 days of tracking. Among these the counts reaching within 300 km of Réunion were 1, 0 and 1. Counts inside a rough Western Australia approach box (22–35°S, 110–116°E) were 0, 1 and 2. Survival selection, instrument loss, joint circulation and measurement type preclude fitting crash likelihoods from these counts. A box entry need not lead to beaching.

[Individual entries](passes.csv) · [All filters and retention](summary.csv) · [Cross-site overlap](overlap.csv)

## What the 2014-specific modelling adds

1. [CSIRO Part I](https://www.atsb.gov.au/sites/default/files/2024-02/mh370_ocean_driftv29.pdf) §§2.4–3.2 used a 0.1° current grid, roughly 9 by 11 km locally. Its quantitative comparison grouped starts along the seventh arc in 48 latitude bands covering 26–42°S. Each spans about 37 km north to south. A/B/C fall in the same band, W/SE in a different shared band. Bins are reporting units. Their widths give no guarantee of position accuracy.
2. In §3.2 the absence of reports from Western Australia weighs against a broad 33–35°S region relative to 35–36°S, a caution for A at 34.81°S. The full study favored a broad region near 35°S. An abrupt boundary at exactly 35°S cannot be inferred. African and Australian destinations compete for the same drifting debris, and reporting probabilities are uncertain. These diagnostics cannot be multiplied as independent votes.
3. [CSIRO Part II](https://www.atsb.gov.au/sites/default/files/2024-02/mh370_ocean_driftii_final.pdf) tested a real modified B777 flaperon and modelled extra motion of order 10 cm/s at an angle to the wind. At a constant heading 10 cm/s covers 259 km in 30 days, a scale comparison only. Wind direction varies. A GDP buoy cannot reproduce that object-specific behavior.
4. The original work already conditions on satellite arc geometry, calibrates with historical GDP records and considers surface-search evidence. Reusing that record as independent confirmation would count evidence twice. The post-2017 holdout supplies distinct dates and other ocean states, never a rerun of March 2014.

**Decisive next data.** Request the original launch coordinates, trajectories and ensemble settings from [Griffin’s CSIRO collection](https://data.csiro.au/collection/csiro:22476). On this check the [public API](https://data.csiro.au/dap/ws/v2/collections/22476/data) returned an empty file array despite the catalog description. Verify local currents with withheld 2014 AMSA tracks before comparing broad bands under multiple leeway laws, entry dates and reporting models. Compare only drift-specific likelihoods before introducing sonar and flight evidence. Obtain actual sonar coverage records to address kilometre-scale distinctions.

## Replay and attribution

NOAA subset accessed 12 December 2026. Lumpkin, Rick and Centurioni, Luca (2019), [Global Drifter Program quality-controlled 6-hour interpolated data from ocean surface drifting buoys](https://doi.org/10.25921/7ntx-z961), NOAA NCEI. [Variable metadata](meta.csv). Local query includes 161,057 six-hour positions for 381 buoy IDs in 1990–2024. Full track downloads cover 212 IDs with a qualifying passage at any of the seven sites including controls. ISO UTC timestamps, spherical distances at radius 6,371 km, eastward displacement scaled by cosine of entry latitude. Group assignment uses UTC entry date. The drogue flag is evaluated at entry. The scripts use all seasons for first encounter, then filter by February through April. The holdout splits passage dates, not model predictions. The 50 km A/W/SE samples share no IDs between the two date periods.

From this directory run Python 3.11+ with the standard library. The archive contains the original tabular subset. If absent, use `python3 fetch.py` in place of the first command. NOAA's live records may be revised.

```sh
python3 archive.py
python3 test.py
python3 examples.py
python3 verify.py
```

Optional figure regeneration uses `python3 plot.py` with Matplotlib installed. Inputs are checked against [SHA-256 values](inputs.sha256). Negative longitudes and latitudes in source tables denote west and south.
