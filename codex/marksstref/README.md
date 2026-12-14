# Private MH370 barnacle evidence audit

**Decision. Use a flat barnacle factor in the main analysis.** The 450-day template depends on invented timing and interpolated observations. A genuine thermal record exists for a late part of the drift. No tested method links it to a well-calibrated March 2014 latitude. Retain scenarios separately. Do not multiply these records together or use them as independent confirmation of drift evidence.

## Provenance

[ATSB final report, Appendix F](https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf#page=293) figures 13–15 plot magnesium/calcium proxy measurements against ablation time or distance. Sections 7.1–7.2 discuss unknown age and settlement, growth, limited calibration and organic contamination at the ends. Section 8 separately discusses an expected 18°C for a high-latitude March origin with prompt settlement. [Nesterov 2018, pp. 388, 396](https://os.copernicus.org/articles/14/387/2018/os-14-387-2018.pdf#page=2) describes a warm–cold–warm sequence of 24, 18–20 and 25°C with age unknown. Neither provides a dated independent 450-day isotope series. Appendix F includes A2-G1, also used by the French isotope team. The assumption of independent shell generations has no demonstrated basis here.

The supplied source `mh370_debris_barnacle_sst/src/unblind_targets.py` converts 28 points on a cosine interpolation through 24/18/26.2/25°C at shell fractions 0/.35/.78/1 back to isotope values using fixed water 0.45‰ and an acorn-barnacle quadratic. It assigns 450 days and a 30-day age scale. The shorter proxy uses 20 points on a 27 to 24.5°C cosine. Model C uses five age offsets within ±30 days, rounds attachment to tens of days, tries four growth sensitivities, and accounts for correlated errors. Replaying these assumptions via an independent cumulative-product growth calculation recovers both JSON summaries. Matching them establishes implementation fidelity only.

[Al-Qattan et al. 2023](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2023AV000915) eq. 2 gives T = 19.0 − 4.63 × (δc − (δw − 0.27)), calibrated over 14–26°C. Use of 27°C extrapolates slightly. For the final Table S7 point −0.89‰ and assumed water 0.40‰ the equation yields 23.723°C. The supplied quadratic without the offset yields 27.894°C. The proxy replay both generates and fits synthetic values with the quadratic, so this discrepancy is not an additive correction to that fit. The Argo code's linear 5.09 − 0.23T + δw also differs from eq. 2.

[Herbert v4](https://doi.org/10.17632/nr4vt4h8gt.4) provides 77 A2-G1 isotope rows in Table S7, 49 irregular SST values through day 153 and 155 interpolated values through day 154. Five irregular values occur after day 57. The minimum of the 49 is 22.84°C, the final value 23.6°C. On those dates the nominal cosine in elapsed time differs by 2.85°C RMS. The daily file differs by up to 0.53°C from straight interpolation on the published day column. For April 2 the two files give 23.02 and 23.55°C. Treat the daily file as a derived series.

Chronology remains uncertain. Regressing Table S1 capitulum length on b–c scutum length in 45 rows gives slope 1.15745, intercept −0.57454, consistent with S9. If 18.18 mm distance from the umbo in Table S7 is that length, S9 and S10 imply 47.21 days. The reported 154 days would require 25.01 mm. Geometry or an undocumented transformation could reconcile these quantities. [Poupin, Table 1](https://www.mot.gov.my/my/Laporan%20Siasatan%20Mh370/02-Appendices/Appendices%20Set%207%20-%203%20Appendices%202.6A%20to%202.6C/Appendix2.6A-Marine-BiologistReport1.pdf#page=8) also gives the S10 relationship. The 47-day case is a stress test.

## Scenarios

Each row normalizes its own weights on 31 equally weighted latitude nodes 25–40°S at 0.5° spacing. South means strictly farther south than 36°S. These are conditional comparisons, not crash probabilities.

|Treatment|Mean °S|South share|
|---|---:|---:|
|No thermal input|32.50|25.81%|
|Extended proxy, Model C replay|30.94|0.53%|
|Grid's Student t approximation to extended proxy, renormalized here|31.25|6.49%|
|Late cosine proxy, Model C replay|30.84|11.13%|
|USF irregular series, scaled to 115 days|32.27|15.97%|
|USF irregular series, 154 days|29.34|6.68%|
|USF irregular series, scaled to 193 days|33.20|31.31%|
|USF 154 days with larger error|30.80|15.53%|
|Table S7, S9–S10 age curve rescaled to 154 days with GISS water|30.87|19.84%|

The same supplied 6,200 paths are forced to approach Réunion via a modeled gyre, random velocity perturbations and an endpoint pull. This conditions the late SST relationship on those path assumptions. No independent hydrodynamic validation was performed. The USF rows compare observed SST directly to trajectory SST, fixing the age and using an illustrative covariance of 0.6°C independent, 1.05°C exponential with 55-day decay and 1°C common errors added in variance. The larger case changes the latter two to 2 and 1.5°C. Day 153 remains a day before the endpoint in the 154-day test. S7 uses the temperature equation and GISS water, hence changes more than timing alone. Result file includes per-node weights, sensitivities and effective path counts. The grid's scale is hypot(2.689, 1.20645) = 2.947°, implying 5.105° untruncated standard deviation at three degrees of freedom. The reconstructed factor is normalized here on a different support from a spatial search map.

An alternative preserves only temperature order. Maximizing Nesterov eq. 21 over triplets with thresholds ≥23, ≤19, ≥24°C gives positive scores for 36/6200 paths over 508 days, 16 over 450 and zero over 193 or 154. Raising the cold threshold by 2°C for the last 154 days admits 40 paths, mean 33.90°S. This checks thermal sensitivity without applying the distance factor again to endpoint-conditioned trajectories. Sparse support prevents a reliable exclusion.

## Argo and independent tests

The Argo input compares temperature and salinity from float profiles with OISST and GISS. Model C uses floats alone. At known dates and longitudes it synthesizes calcite with a salinity approximation and inverts a latitude transect. Independent interpolation and root finding reproduce 7,595 valid profiles from 256 platforms. Average Argo minus OISST temperature is +0.0583°C over 7,850 matches. The combined latitude error averages +1.20645° using the crossing nearest the known true latitude and +0.98536° using the blind estimator. SST alone gives +0.19668°, salinity substitution alone +1.16568° with the local rule. 11.2% of combined profiles have multiple crossings, 13.4% have none. The signed point error lacks a demonstrated interpretation as independent crash-latitude scatter.

The [USF archive](https://digitalcommonsdata.usf.edu/datasets/nr4vt4h8gt/4) February simulation starts on 25 February 2015, 354 days after disappearance, at 14.88–27.84°S. It does not simulate the competing March 2014 origins. The named ID join of the two February files has unresolved issues. The five best posted IDs end 277–1,480 km from (21.1°S,55.5°E). Ten scores fall below the endpoints-only lower bound for [raw unnormalized DTW](https://tslearn.readthedocs.io/en/stable/gen_modules/metrics/tslearn.metrics.dtw.html). For example, ID 7228 ends at 19.1084°C, an absolute error of 4.492°C versus posted score 3.041. Comparing 00 UTC daily SST and the daily published series within a three-day Sakoe–Chiba band gives rank correlation 0.00132 for 49,173 jointly finite scores. Results may depend on ID mapping, run version, temporal aggregation or preprocessing. This check cannot establish an error in the paper. Re-interpolating and using direct irregular-date RMSE also produce weak agreement.

Controls use 3 seeds × 1,550 held-out trajectories, with 150 fitting members per latitude and 50 saved for testing. Across these overlapping splits same-simulator MAE is 2.77–2.85° versus 3.87° constant-center. A deliberately large injected 2°C per latitude degree gives MAE 0.47–0.49°. Absolute scrambled correlations stay below 0.054. In a separate test of 2,048 groups of 16 USF tracks each, DTW recovers all known tracks injected with 0.2°C independent noise. Removing the true candidate gives 2.57° MAE in February starting latitude. Unrelated targets select the designated slot 6.64% against 6.25% chance. No independent real crash ground truth is available.

## Replay

Use Python 3.12.13 with requirements.txt. From this directory run `./replay.sh`. The script verifies cached input hashes, runs the models, checks ten regression tests and compares the four numerical reports against the local commit. Original implementation hashes are in source.sha256. The supplied JSON inputs came from work/markgrid/src/raw. Ensemble and ocean inputs came from the sibling upstream studies' results and data/raw directories, respectively. The trajectory reduction retains all 309 half-day SSTs per track and both coordinate pairs. To recreate it separately run `python extract.py ../usf/feb_all.csv` against the original 1,829,389,816-byte file. The script requires the archive SHA-256 and verifies every ID and timestamp. The USF manifest lists the file IDs and archive checksums.
