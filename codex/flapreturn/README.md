# Does the first day tell us more than distance?

**Yes for these two large coasts. Transfer to Réunion remains unvalidated.** Private historical drifter test. All labels come from NOAA GDP observations. No debris model or aircraft position is inferred. Evaluating a 15% rule against buoy data cannot establish whether that rate is appropriate for a particular piece of wreckage.

## Test and data

Frozen protocol e066da7, later stress tests 7479bf0 and 3c7ea23. Aggregate outcomes were known from the previous study. The forecast features, training and evaluation use temporal splits of an existing retrospective archive. All prior source links, NOAA attribution, coordinate conventions and raw-file provenance are preserved in SOURCES.md, a copy of the original passage study readme. This study regenerates and verifies its event table directly from the same archived primary files, using copied code from 2d70a03. Six-hourly GDP positions are interpolated. Even a predictor restricted to the observed prefix may indirectly benefit from future observations used in that interpolation. Treat these as historical predictive associations.

First GDP fix within 50 km of the Madagascar main coast or clipped Mozambique mainland, or within 100 km of Réunion center. A local grounding requires death code 1, end position within 25 km of the same shore and date agreement. Event time is the last good interpolated observation. Escape is first point beyond twice the radius. Predict a local flag before escape by day 30. Escape or continued observation through the horizon counts as negative, other stops and ambiguous records censored. A return after escape is a different question. Contacts without a recorded terminal flag are invisible.

For each forward block 2008–13, 2014–19 and 2020–25, train on earlier entrants from both large coasts, withholding every drifter ID that enters any test site in that block. Exclude training entries reaching into the block within 30 days. Predictions for a block never use that block for tuning. As in any expanding-window backtest, later models may use past test years. A stricter challenge in once.csv trains once before 2008, purges all test IDs from all future blocks and never retrains. Block is by entry year. Uncertainty resamples whole IDs or entry years 2,000 times, conditional on fixed predictions. It misses shared weather across ID clusters, training uncertainty and other design choices. Pooled AUC for a block-specific constant can differ from 0.5.

## Forward tests, Madagascar and Mozambique combined

|At-risk clock|known flags / known cases|censored|shore-distance AUC|motion AUC|Brier intercept / shore / motion|
|---|---:|---:|---:|---:|---|
|Entry|97/417|38|0.487|0.543|0.179 / 0.181 / 0.180|
|24h|96/412|32|0.669|0.807|0.179 / 0.168 / 0.142|
|48h|83/369|26|0.724|0.806|0.174 / 0.155 / 0.137|
|Next day, pooled daily origins|97/3,556|38|0.886|0.900|0.0265 / 0.0241 / 0.0236|

The 24h model uses entry and current shore distances, radial approach and net speed, compass sine/cosine and fraction of observed fixes within 25 km. It uses no later minimum distance, identity, site or death information. Fixed ridge penalty 2, scaling from training rows. Compared at that same 24h landmark, entry distance alone gives AUC 0.469. Motion AUC was 0.799, 0.789, 0.831 by forward block and 0.779 on Madagascar, 0.839 on Mozambique. The drifter-cluster 95% bootstrap percentile interval was 0.760–0.849, with paired Brier improvement over current distance 0.014–0.039. These gains do not establish an optimal predictor or isolate a causal effect of motion. The model predicts 89.3 flags versus 96 observed, including 29.0 versus 36 in Mozambique. At daily resolution, the 0.014 AUC gain over distance allows zero by drifter bootstrap, and the model predicts only 71.9 of 97, including 13.3 versus 37 in Mozambique.

Waiting 24h excludes 1 already grounded, 4 already escaped and 6 already censored of the 455 forward entries. Waiting 48h excludes 14, 34 and 12. Those are different survival cohorts. One cannot use the later scores at entry or infer a benefit of waiting from between-row differences. For daily forecasts, each valid start uses just the trailing 24h or the current fix on day zero, and the label covers the next 24h. Days prior to a later unknown termination are eligible. Repeated days are correlated.

## What the 15% rule predicts

For every daily start still at risk, assign 0.15 if inside and 0 otherwise. Below, the forecast total sums those conditional forecasts over known inside-zone days. This uses observed risk sets, never the length of a future visit in a forecast. The sum can exceed the number of drifters when the assumed hazard is badly miscalibrated. It is not a simulated count of distinct beached objects. In the two large-coast cohorts the 100 km zone covers the entire episode by construction. In Réunion this zone is measured to the center. Every 25 km zone uses shore distance.

|Forward inside-zone days|flags / known days|unknown days|observed rate|15% forecast total|drifter bootstrap 95%|
|---|---:|---:|---:|---:|---|
|Madagascar, 25 km|57/1,063|13|5.36%|159.45|4.10–6.89%|
|Mozambique, 25 km|33/202|6|16.34%|30.30|11.27–23.53%|
|Combined, 100 km|97/3,556|38|2.73%|533.40|2.26–3.27%|
|Réunion, 100 km|1/400|3|0.25%|60|0–0.92%|
|Réunion, 25 km|1/66|1|1.52%|9.90|0–5.66%|

Moving daily clocks by 6, 12 or 18 hours changes 25 km rates to 5.08–5.30% in Madagascar and 16.30–18.08% in Mozambique. The 25 km rule assigns zero to seven large-coast flags among 2,291 known outside days. A different diagnostic in scores.csv applies cumulative exposure through the landmark, 1−0.85^n for daily observations already in the zone including the present. This is only a score for comparison with later outcomes. It is not a surviving buoy's probability of future grounding.

The forward test contains a single Réunion positive, too few to assess ranking. Over all years 4/616 known days inside 100 km and 4/119 within 25 km led to a local flag. A separate retrospective, disjoint six-year-block cross-fit using mainland training before or after each block predicted 14.0 positives versus 4 observed among 84 known 24h survivors. Different encounter geometry, sea state, site, drifter type, era and loss of drogues limit transfer.

## Challenges and replay

The once-only pre-2008 model scored 0.793 AUC at 24h. Training only on pre-2008 Mozambique and applying to Madagascar gave 0.728, but Brier worsened to 0.169 versus shore 0.164 and predicted 96.1 versus 60. Reverse transfer predicted 19.4 versus 36. Restricting 24h cases to survivors through 72h dropped AUC to 0.726, a sensitivity conditional on later survival. Requiring end positions within 10 km gave 0.788, and restricting to inbound drifters older than a week gave 0.801. In an added adversarial check, even assigning the 32 unknown 24h outcomes optimally against motion, its minimum AUC was 0.747 versus maximum 0.703 for distance and its Brier advantage at least 0.0158. For each possible number of positive assignments, label the lowest or highest scores positive to achieve AUC extrema. For Brier differences choose the worse label per row. These are sharp for fixed predictions and mutable test labels only, checked by brute force.

Offline replay via `sh replay.sh` in Python 3.12.13 with requirements.txt. SHA-256 checks cover original raw files and every product. flow.csv and audit.csv give exclusions and split supports. windows.csv and pred.csv hold features and predictions, y = −1 when unresolved. scores.csv, uncertainty.csv, hazards.csv, calibration.csv, clock.csv and bounds.csv give calibration, sensitivities and contrasts. challenge.csv and once.csv record restricted fits. Tests include 3,000 synthetic event sets, prefix replacement for every window, test-label flipping, independent daily row and zone checks, direct pairwise AUC checks, tied and planted controls and 3,000 shuffled site-block outcome controls (mean 0.510, maximum 0.636). Those shuffles diagnose alignment and are not inferential p-values.
