# Drift cannot resolve these two origins

Private exploratory analysis, 14 December UTC. The two releases A (34.81045°S 92.69278°E) and SE (35.87°S 92.435°E) are about 120 km apart. The ocean grid can switch which one sends more floating objects toward Western Australia. There is no basis here to rank search areas. We have neither a count of objects initially afloat nor a detection model.

## Late 2014 in the west

Mean proportion of simulated positions in 110–122°E, 20–35°S, September 25 through January 3 inclusive. Each column uses 12 runs of 2,048 objects from each 10 km disk. The model includes 1.2% downwind motion, no explicit wave term, 100 m²/s diffusion and midpoint stepping. Retain dry stops at the last modeled point. [Water-only and other definitions](late.csv) give the same ordering for the two main cases. The full published region extends to 200°E. [CSIRO panel transcription](../../flapfig/src/README.md) shows substantial variation with longitude. These narrower simulations cannot reproduce the published geographic averaging.

| Current sampling | A | SE |
|---|---:|---:|
| 0.4°, every third day resetting monthly | 9.43% | 19.46% |
| 0.4°, daily | 5.60% | 7.24% |
| 0.1°, every third day resetting monthly | 17.17% | 13.94% |
| 0.1°, daily | 14.06% | 8.52% |
| 0.1°, daily, 3 h step | 13.85% | 8.28% |

[Requiring both ocean grids to be wet](sharedlate.csv) at steps and midpoints leaves 9.39% vs 19.20% coarse and 14.05% vs 8.51% native. The sign survives all 12 seeds on each extreme grid. Changing wind direction can reverse it. [Monthly SODA at 5.03 m](monthlycheck.csv) with the same NCEP wind gives 0.56% vs 2.30%. Forcing the first eight days with daily BRAN changes that to 0.82% vs 4.30%. SODA is a different model, depth and cadence. Its monthly nodes start on March 16.

[ASCAT cache test](MONTHLY.md) failed for a continuous series. May 2014 is empty in both components. The strict twelve-month spatial intersection therefore has no valid cells. The resulting 100% missing rows have no measured information. An exploratory [92-day interpolation](bridgecheck.csv) drops April and May and can reverse the daily-grid result depending on opening-week wind. Permanent checks cover the missing plane, intact June and restored baseline. See the separate [coordinator audit](../../reconcile/coordinator/WIND.md). This material stays outside blind sessions.

## Other outcomes

- [Coast approach](rates.csv) with waves and no additional wind term by day 270 within 50 km of the mainland. Coarse 204 vs 374 of 24,576. Native 585 vs 184. Opposite signs on all 12 seeds each. [Paired bootstrap](effects.csv) estimates a 2.32 percentage point change in A minus SE (2.08 to 2.58 from simulation noise alone). Independent [coast audit](../../flapwestref/src/README.md) checked the initial 221,184 trajectories, matching the separate [segment counts](check270.csv) for all 108 groups. The approximate spherical method is within one on those counts. Dry stops, geographic exits and discrete time sampling limit the results. The fastest wind cases have severe losses.
- [Réunion](m17-counts.csv) uses a separate flaperon proxy with ERA5 Stokes plus 0.10 m/s at 20° left of downwind. The native 508-day count within 100 km was 254 vs 260 of 4,096. SE minus A was 6 with Monte Carlo standard error about 22, then −17 with a new seed and −12 with a three-hour step. The [common mask](common-counts.csv) gives 246 vs 253. Censoring allows far larger differences in either direction. The original coarse 220 vs 266 did not survive [16 new paired seeds](repeat.csv), with SE ahead in only eight. One meter of initial displacement retained about 24% of individual coarse hits. No beaching or discovery time is inferred.
- [March 18–19](air.csv) retrospective overlay. Neither A nor SE overlaps either reported [search polygon](../../flapsorties/src/README.md) in the tested 12 cases even with 100 km expansion and ±6 h timing shifts. For 37.5°S 89°E on March 19 the daily wave case gives 402 of 2,048 overlaps but 9 to 1,978 at ±35 km. Area overlap cannot establish flight tracks or visibility.

## Reproduction

Use fresh sibling clones on this machine. [Manifest](manifest17-1-1.csv) lists 34 validated U/V inputs totaling 1,988,874,706 bytes. BRAN2023 daily 2.5 m currents, CSIRO Bluelink, [source](https://doi.org/10.25914/2wxj-vt48), CC BY 4.0. See [upstream](../../flapnative/src/README.md) for winds and waves. First 16 months in ../../flapnative/validated and July 2015 in ../validated. Initial data, arrays and settings are private. Preserve ../raw and ../west. Keep runs sequential when writing these shared intermediate arrays. From a sibling clone set P=../../flaphold/env/bin/python. Use the sibling environments with Shapely and the compiled shoreline helper in ../../flapwest/src.

    "$P" -B transfer.py 13
    "$P" -B replicate.py
    sh replaywest.sh
    sh replayfinal.sh
    "$P" -B common.py
    "$P" -B monthly.py
    "$P" -B monthly.py bridge
    git diff --exit-code --stat

The sequence was replayed in separate clean clones by stage. The staged checks cover 8,192 forced and 8,192 null crossings, dry and bounds behavior, static mask equality, 16,384 mask samples, 16,384 monthly node samples and exact old coarse counts. The air polygon input was pinned after map revision. Freeze files PLAN, STABILITY, WEST, FACTOR, NOVEMBER and MONTHLY document which checks were defined after earlier results.

## 14 December UTC update

The unshifted wind comparison above is historical. See ../../flapwindqc/src/README.md for the six-hour lead. Run sh phase.sh. In phase.csv the corrected row is +6, with 12 matched seeds. WA occupancy A vs SE is 9.609 vs 18.354 percent on the coarse grid and 14.087 vs 8.405 percent on the daily native grid. Every seed has opposite order across grids. Earlier time-resolved products including Réunion require separate checks. Apply the offset once only.

See ../../flapdaily/src/README.md for seven charts. maptime.csv bounds the southern lobe to March 31 or April 1. In the nominal daily wave scenario 47 of 2048 A trajectories and zero SE intersect that mask. Moving the boundary ±15 km gives 1–201 for A. These are neither actual flights nor a detection model.

## Forecast timing and resolution · verified follow-up

The [complete source audit](../../flapwindqc/src/README.md) verified the six-hour forecast lead across all 4,144 records. The archive versions disagree at 114 times. The following checks compare both versions at six-hour cadence with the original 12-hour subsample at corrected times. The two archive versions share a model and cannot serve as independent observations.

| Corrected wind series | Coarse A vs SE near Réunion | Daily native A vs SE near Réunion | Coarse WA A vs SE | Daily native WA A vs SE |
|---|---|---|---|---|
| NOAA 12 h | 6.00 vs 6.59% | 6.467 vs 6.464% | 9.61 vs 18.35% | 14.09 vs 8.41% |
| NOAA 6 h | 5.94 vs 6.62% | 7.35 vs 7.05% | 6.36 vs 14.90% | 11.34 vs 5.96% |
| NCAR 6 h | 6.01 vs 6.86% | 7.35 vs 7.17% | 6.34 vs 14.97% | 11.40 vs 5.86% |

Near Réunion means model distance ≤100 km from 55.5 E, 21.1 S at any sampled step by day 508. Sixteen matched seeds of 2,048 trajectories per origin and variant. NOAA 12 h native gives 2,119 vs 2,118. Each daily native 95% resampled interval for the difference includes zero. The coarse preference also occurs at the control point 4.5° farther east. See [densesummary.csv](densesummary.csv). WA is the late-2014 occupancy definition above with 12 matched seeds of 2,048. Every seed reversed ranking between current grids on every wind input. The same wet-mask rule was applied separately to each grid, without harmonizing land cells. No search ranking follows. For actual [drifter approaches](../../flappassage/src/README.md) the center differs by about 4 km. Never equate these approaches with landfall.

Use a fresh sibling checkout. Run ../../flaphold/env/bin/python -B validtime.py then shasum -a 256 -c dense.sha256 then ../../flaphold/env/bin/python -B dense.py. Verify git diff --exit-code. All historical 12 h arrays and the no-extra-wind checks in validtime.py pass at the specified seeds. Timing and archive density stages both reproduced.

## First shoreline contact and the flaperon experiment

The simulated origin ranking changes with the treatment of coastal grid cells, transport direction and arrival window. No tested scenario establishes the aircraft's location. The first geometric intersection of a modeled segment can precede discovery, follow an unrecorded encounter outside the domain or miss a real contact between samples.

1. [TOUCH](TOUCH.md) used the [validated intersection routine](../../flapsegment/src/README.md) on accepted six-hour segments with unchanged trajectory hashes. On native currents, 2,408 A and 2,311 SE paths approached within 100 km. Only 29 and 24 had their first mapped land intersection at Réunion. The grid halted 514 and 484 nearby without an island touch. See [counts](touchsummary.csv).
2. [CENSOR](CENSOR.md) changed only the treatment of dry ocean cells near the island. [Nearest water](censorsummary.csv) gave 397 and 341 first hits. Zero current gave 434 and 394, reweighted corners 402 and 351. The 100 km approach counts stayed fixed. The local continuation is an extrapolation.
3. [VECTOR](VECTOR.md) used 1,310,720 runs with matched starts across five formulas, two current grids and two dry-cell policies. Each comparison has 32,768 starts per origin. Repeated starts and shared flow fields preclude treating the runs as independent observations. [CSIRO Report II](https://www.atsb.gov.au/sites/default/files/2024-02/mh370_ocean_driftii_final.pdf#page=16) describes measured leeway relative to undrogued buoys and a model increment relative to wind. The [independent film reading](../../flapfilmref/src/README.md) confirms that the scalar speed difference and vector difference differ. The modified test article was a separate B777 part. The two measurements use the same film. This comparison cannot validate an ocean model or establish the exact implementation of the historical run.
4. [SECTOR](SECTOR.md) examined [eight directions](sectorcount.csv) with rotated boundaries. At native resolution with nearest water and extra20, north plus northeast yielded 118 vs 91 over 508 days, 91 vs 75 in the last 90 days and 24 vs 31 in the last 30 days. No exact recovery beach or first-contact time was assumed.

| Rule with nearest water | Native A / SE | Native final 90 days | Coarse A / SE |
|---|---:|---:|---:|
| Extra 0.10 m/s left of wind 20° | 397 / 341 | 338 / 277 | 348 / 444 |
| Extra 0.10 m/s left of wind 10° | 457 / 441 | 375 / 382 | 497 / 398 |
| Total left of Stokes 16° | 227 / 159 | 47 / 74 | 147 / 139 |
| Total left of Stokes 20° | 76 / 76 | 12 / 20 | 62 / 53 |
| Total left of wind 16° | 85 / 121 | 62 / 105 | 89 / 102 |

Each total-vector scenario uses Stokes speed plus 0.10 m/s. Only the first two preserve the original Stokes vector as a summand. These are sensitivity tests, with no selection based on agreement with the recovery. Independent trajectories near the shore are needed to assess transport.

Replay after the dense inputs above, using the same sibling layout. Each stage has reproduced in a clean checkout.

    sh touch.sh
    ../../flaphold/env/bin/python -Bu censor.py
    sh vector.sh
    ../../flaphold/env/bin/python -Bu sector.py
    git diff --exit-code --stat
