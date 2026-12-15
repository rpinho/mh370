# Referee batch: MH370 studies (mh370_w4)

Referee date: 15 December 2026. Each folder was reviewed blind against its own README/REPORT, code and result files. Raw downloads were not staged in any folder; see each folder's `_STAGING.txt`. Reruns were done one at a time in copies under `/tmp/ref_mh370/` with `venv312/bin/python`. No study folder was modified and no network was used.

Every `SHA256SUMS` file was checked. Every staged file listed in one matches its pinned hash. The only failures are files that were not staged (raw data, `.gitignore`, large arrays). `flapfront/SHA256SUMS` pins only raw inputs, so its outputs are not hash-pinned.

"Rerun" below means one of three things:
- **script rerun**: the study's own script was run and its output compared.
- **independent recompute**: I wrote my own code to derive the headline numbers from the staged intermediate tables.
- **consistency check**: the README figures were matched against the staged result files.

## Summary table

| Study | Question | Headline claim | Verdict | Numbers rerun | Notes |
|---|---|---|---|---|---|
| alternate | Does the 754 m HYCOM drift match from FD0078 to PHR4 object 19 hold up when other current fields are used? | No. BRAN2020 and BRAN2023 miss by 264 km and 151 km, so the coincidence is not a robust reason to prioritize FD0078. | PASS-WITH-NOTES | Consistency check only. No script can run because velocity.npz, the .dods files and the .ascii files are excluded. Every table value matches comparison.csv, sensitivity.csv, nearby.csv, drifter*.csv, buoys.csv and departure.csv. | BRAN2020 and BRAN2023 are related versions, not two independent votes (the report says so). The target pair was chosen after seeing HYCOM's result. HYCOM's buoy skill is the worst of the three, and this agrees with flapdepth. `check/` is an identical duplicate. |
| drift | Can NOAA drifter history single out the northern survey gap (A/B/C) against the W and SE alternatives? | No. Drifters show routes toward Réunion from several areas, and no stable site ranking survives the choices. | PASS-WITH-NOTES | Independent recompute of every assertion in verify.py, plus the retention, Réunion and WA counts, the overlaps and the counterexample times, all from summary.csv, passes.csv, overlap.csv and examples.csv. Everything matches. | test.py, examples.py and verify.py cannot run because near.csv, the tracks*.csv files and observations.tar.xz are excluded. The "no 2014 position in the box between 7 Feb and 22 Apr" claim cannot be checked here. Statements about the CSIRO reports were not checked (no network). `deliver/` and `checked/` are identical copies. |
| flapcalcite | Was MODIS PIC (calcite) in 89–94°E, 37–39°S during 22–29 March 2014 anomalous against 2003–2023? | No. Z = +0.555 and rank 9/21. | PASS-WITH-NOTES | Independent recompute of Z, the population-divisor Z, the rank, the reference mean and SD, and the valid count from annual.csv. All match to 1e-12. | Not rerunnable (../raw is missing). Leap-year windows start one day earlier. Processing versions differ for 2021–23. 2020 covers only 22.7% of the box. The result is a null descriptive rank, and the wording matches it. |
| flapdepth | At 15 m, does BRAN2023 or HYCOM better predict 12 held-out GDP drifters over 15 days from 8 March 2014? | BRAN2023 beat HYCOM for all 12 buoys at day 15. Median errors were 97.5 vs 183.3 km. | PASS-WITH-NOTES | Independent recompute of summary.csv: medians, wins, beats-stationary counts, leave-one-out range, the sign-flip count of 64/4096, the reset results, the stress.csv day-14/day-15/mean/shift wins and the surface.csv medians and wins. Everything matches. | The scripts cannot run because acquire.py needs the excluded `hycom_axes` at import. The 12 buoys form only 4–8 spatial clusters. HYCOM is no better than a stationary point at day 15. The result does not carry over to undrogued (surface) buoys (2/6 and 3/6). The buoys are far from the site. The "previous" pair agrees with alternate's buoy table. |
| flapearly | Was surface POC in the FD box already elevated before 8 March 2014 (1 Jan–5 Mar)? | Yes. About +20.4% over same-date medians, rank 2/22, with the west and north boxes ranked 1. | PASS-WITH-NOTES | Independent recompute from weekly.csv: level ratio and rank for all 5 boxes, the pixel-median variant, all 8 leave-one-date-out results, the revision splits, the 2014 table and the paired 20/21. Everything matches. | The study's own preregistered anomaly rule **failed**. The README says so in its body, but not in the bold headline. Under the null, rank ≤2 occurs about 9% of the time. Power at a true ×1.2 is 34%. Version and year effects cannot be separated. The data end 5 March, so the March 8 sentence only says the elevation predates that date. |
| flapfront | Could along-track altimetry tell HYCOM and BRAN drift paths apart before they diverged? | No. The paths were already 61 km apart by 14 March, before the first retained altimeter pass within 100 km of either moving position. | PASS-WITH-NOTES | Consistency check of every README table value and timing statement against score.csv, timing.csv, inventory.csv, measurements.txt, controls.txt, breakdown.csv and repeat.csv. Everything matches. | Not rerunnable (../raw and ../../flapnative are missing). The "before" claim depends on the 100 km threshold: there were passes 115–142 km away on 8 and 13 March. The model–observation comparisons favor BRAN only in some subsets and are fragile. Both models assimilate altimetry. |
| flapopticalhistory | Was MODIS Kd_490 in the box unusual during the five 8-day windows from 6 March to 14 April 2014? | 2014 ranked first in all five windows. The five-window mean of 0.061135 m⁻¹ was 18.1% above the runner-up (2020) and 31.3% above the median. | PASS-WITH-NOTES | Independent recompute from composites.csv: per-window ranks, the five-window mean, runner-up, percentage over the median, the adg ranks and the 103/103 and 85/85 pairwise wins. Everything matches. | Not rerunnable (../raw is missing). The title "Forty days of …" claims more than the data show. Two windows cover only 32–34% of the box. The strict spatial-balance test failed for 3 of 5 windows. On the 190 pixels seen in all five windows, the ranks fall to 3 and 2. The study was chosen after a prior 2013/14 look. |
| flapradar | Did any archived SAR, or the L-band salinity sensors (Aquarius, SMOS), observe the FD0078 area early enough to choose between HYCOM and BRAN? | Unresolved. No local SAR was found in the subset checked. The salinity tests lack power. The closest SMOS sample (00:06 UTC) is before the 00:20 release. | PASS-WITH-NOTES | **Script rerun**: score.py and independently.py were rerun from samples.csv and smos.csv. score.txt, stress.csv and independently.txt reproduced byte for byte. An h5py stub was needed because h5py is not in the venv and its functions are not called. All README numbers match these outputs, plus verify.txt, ellipse.txt and archive.txt. | archive.py, sample.py, smos.py, ellipse.py and verify.py cannot run (../raw and ../local are missing, and shapely and h5py are not in the venv). The "BRAN better at 100 and 150 km" sentence holds for SMOS only. For Aquarius at 100 km around the launch point, HYCOM is lower. |
| flapwindobs | Build satellite-only (ASCAT) monthly 10 m wind vectors for March–June 2014 over 10–125°E, 52°S–10°N, with a WindSat check for May. | All 122 days from both ASCATs were recovered, and 28 WindSat May days. Monthly fields are "ready to use". The May WindSat/ASCAT median vector difference is 1.101 m/s. | PASS-WITH-NOTES | Independent recompute of the WindSat cross-check from windsat201405.npz: n=32,947, median 1.101, p90 2.081, reversed 12.325, angle 7.37° (n=32,265), the ≥16-day masks and matching NaN masks. Everything matches. Support tables and domain means match the 2014xx.csv files and domain.csv. | **The delivered ASCAT monthly arrays (201403–201406.npz) are not staged**, so the main product cannot be inspected here. wind.py, audit.py and domain.py cannot run. The README makes no aircraft claim. |
| img1855 | At native VIIRS I4/I5 resolution, is there a thermal anomaly at the bright DNB pixel (18:55 UTC, 7 March 2014, off Sumatra)? | No unusual heat or cross-band excess. The nearest sample was 0.033/0.039 K below the local median. | PASS-WITH-NOTES | Script rerun, partial: the referee.py view-ray geometry (8 lines) reproduces exactly, and the script then stops for lack of 2014-03-07.npz. Independent recompute of all "other nights as extreme" counts from observations.csv matches. The 228 permutation hits match the expected value of about 231. | probe.py cannot run because the target-night array is excluded. The 4,096 local-comparison counts cannot be checked. The only positive control is a strong 10 K signal, so there is no detection limit (the study says so). This test is not independent of the M-band test. |
| native_ref | Do the Deep Tow sonar cutouts at the 105 modeled contact positions contain featureless, saturated, dark or striped regions compared with nearby windows? | No center window was flagged. One of the 840 comparison windows (SW of position 10) was dark and striped. A 173-pixel dark region lies 237 m from the nearest point. | PASS-WITH-NOTES | Consistency check of every README number against results.txt, dark.txt and checks.csv (the single flagged row: ratio 0.2009 = 44/219, stripe 51). Everything matches. | Not rerunnable (../powernative with native.npz and mapped.csv is absent). The detector is very selective: a 20-unit bar is caught 6 of 4,096 times. "No flag" is therefore weak evidence of absence (the study says so). |
| thermal1855 | Does the GIBS VIIRS I5 night display show thermal contrast at the reported light (5.36855°N, 94.12915°E) on 7 March 2014? | No. The pixel and the fitted point sit in the same palette bin as the background (296.0–296.7 K), a 0 K difference. No cloud-top height within 4 km. | PASS-WITH-NOTES | Independent recompute from scores.csv: 0 K for both points, offsets 76/80 at least as cool and 71/80 at least as warm, 14 comparison dates, valid4 = 0. Everything matches. | test.py cannot run (the tiles/ PNGs and XML are excluded). The test resolves only palette bins of about 0.6 K. 67 of 80 shifts also give exactly 0, so "all shifts had at least as much contrast" is true for any target at 0 and carries no information. There is no thermal positive control, only geometry checks. |

## FATAL items

None. No study's headline claim is contradicted by its own files. Every number I could recompute or rerun matched. The issues below are serious but not fatal. A reader should not quote these studies without them:

1. **No end-to-end rerun was possible for any study.** All raw inputs were excluded, and for flapwindobs, img1855 and alternate so were key intermediate arrays. The only real script reruns were flapradar `score.py` and `independently.py` (both byte-identical) and the geometry half of img1855 `referee.py`. Everything else was checked against staged intermediate tables.
2. **flapwindobs**: the product it says is "ready to use" (the four monthly ASCAT .npz files) is not in the folder.
3. **flapearly**: the bold headline does not say that the study's own preregistered anomaly rule failed.
4. **flapopticalhistory**: the title "Forty days of unusually strong light attenuation" overstates. The data are five 8-day composites, two cover only about a third of the box, and the strict spatial-balance test failed for 3 of 5 windows.

---

## Detailed notes per study

### alternate — "A close drift match fails the alternate-current test"
- **Claim vs files.** Every table value matches comparison.csv: HYCOM R1 21.81/0.75/37.72 and R2 6.67; BRAN2020 264.56/263.59/237.30 and 258.14; BRAN2023 160.42/150.76/141.90 and 147.95. The frame hits (HYCOM: FD0078 in frame 4, +7.37 km; BRAN2020: FE0150 in frame 1) match. The closest grade-5 approaches of 0.754, 11.307 and 53.961 km match validate.log. Nearby-disk counts (976 frames, 4 within 754 m; BRAN 0 and 0, closest 37.81 and 66.02 km) match nearby.csv. The clock/leeway minima (237.3 and 141.9 km, so both above 141) and the 5.21 km daily-mean HYCOM figure match sensitivity.csv. All 12 buoy-table cells match drifter.csv, drifter15.csv and buoys.csv. "Only BRAN2023 at 15 m beats stationary on both buoys" is correct (153.17 < 181.75 and 113.87 < 151.77; BRAN2020 fails at 157.87 > 151.77). Launch meridional currents of +0.061 m/s (HYCOM) and −0.039 m/s (BRAN2020) match departure.csv.
- **Cross-study consistency.** The 15 m BRAN2023 and HYCOM 10-day errors for these two buoys reproduce flapdepth's "previous" medians (133.52 and 307.93 km). BRAN2023's 1.2% endpoint equals flapfront's BRAN path endpoint.
- **Caveats.**
  - BRAN2020 and BRAN2023 share a lineage; "two reanalyses" is not two independent tests.
  - HYCOM is sampled at 0 m and BRAN at 2.5 m, with different time resolution.
  - The test pair was picked after seeing the HYCOM hit.
  - The buoy checks are two buoys over 98°E, hundreds of km from the site.
  - The conclusion "removes the coincidence as a robust reason" is supported. It is not evidence against FD0078, and the report says so.
- **Rerun.** Not possible: velocity.npz, the BRAN .dods and the .ascii files are excluded. `check/` is identical apart from SHA256SUMS, run.log and mpl/. The staged files pass their hashes.

### drift — "Can ocean drift distinguish the northern survey gap? No."
- **Claim vs files.** I reproduced every assertion in verify.py from the staged outputs:
  - All five west-after-30-days rows.
  - 212 IDs.
  - No overlap between the historical and later 50 km groups.
  - 1 seasonal undrogued later buoy at 50 km (300234063782860, which visits A and SE) and 8 at 125 km.
  - 522.25 and 495.75 days, and 164.01 km.

  Also reproduced: A/B share 50 of 51 IDs, A/W 29, A/SE 27; the controls (15/38 and 3/33 historical, 8/22 and 8/20 later); the 500-day retention of 23/51, 17/48 and 19/41; within 300 km of Réunion 1/0/1; the WA box 0/1/2. Both example buoys were undrogued and moving east at 30 days (passes.csv). 508 days from 8 March 2014 to 29 July 2015 is correct.
- **Caveats.**
  - "Show a route toward Réunion" rests on about 1 buoy per area within 500 days, and none reached Réunion.
  - The March 2014 data-gap statement and the 8 March nearest-buoy distances can be checked only against march_summary.csv. The raw near.csv is excluded.
  - Statements about CSIRO Part I and Part II content are outside what can be checked here.
  - Site samples share most IDs and are not independent (stated).
- **Rerun.** Not possible: the raw NOAA tables are excluded.

### flapcalcite — "Independent calcite audit"
- **Claim vs files.** From annual.csv: Z(ddof=1) = 0.5554392122, Z(pop) = 0.5698686, rank 9, reference mean 1.60499e-4, SD 7.00860e-5, 94,439 valid values, 5,743 in 2014. The sensitivity table matches sensitivity.csv. The mask-loss ranks (8–9 at 1%, 5–9 at 5%) and the random 5% drop (rank 9 in all 4,096 runs) match control.txt.
- **Caveats.**
  - Equal-weight annual means include 2020 at 22.7% coverage. Excluding it gives Z = 0.509.
  - The common footprint is only 46 cells, where Z = 0.115 and the rank is 11.
  - The reference years mix R2022.0, .0.1 and .0.3.
  - The window is DOY 81, which starts 21 March in leap years.
  - The wording is restrained and claims nothing beyond the rank.
- **Rerun.** Not possible: ../raw is missing.

### flapdepth — "A matched-depth comparison of March 2014 drift"
- **Claim vs files.** My recompute from bran.csv, hycom.csv, bran6.csv, hycom6.csv, stress.csv and surface.csv reproduces:
  - Day 15: 12/12 wins, medians 97.509, 183.304 and 181.600 km, median advantage 79.864 km, leave-one-out 77.59–82.14 km, margins 10.90–266.54 km.
  - Stationary beats BRAN 2 times and HYCOM 6 times.
  - Day 10 8/12, day 3 7/12. Reset: 10/12, median 0.409 km.
  - Sign-flip extreme count 64/4096.
  - Day 14 12, endpoint−1 fix 12, daily mean 11, half-day shifts 11 and 12. regions.csv shows 8→4 groups, all favoring BRAN.
  - Surface: lost-drogue BRAN wins 2/6, 3/6 and 2/6, with medians at 1.2% of 165.26 vs 124.48 km.
- **Caveats.**
  - This is a test of 15 m drogued drifters, not floating debris (stated).
  - The effective sample size is the number of clusters (4–8), not 12.
  - HYCOM's median is no better than standing still at day 15. Part of the "BRAN wins" result is HYCOM doing badly.
  - The BRAN predictions existed before; only HYCOM was held back (stated).
  - Possible shared assimilation.
- **Rerun.** Not possible: `hycom_axes` is excluded and is read at import by acquire.py, and the BRAN .dods and HYCOM tiles are missing.

### flapearly — "Elevated surface POC was already regional in early 2014"
- **Claim vs files.** From weekly.csv I reproduce:
  - Center ratio 1.20413, rank 2/22 (2021 first). Pixel median 1.2066, rank 2.
  - West 1.2558 (rank 1), east 1.1069 (4), north 1.3153 (1), south 1.0464 (6).
  - Leaving out date 1, 9, 41 or 49 gives rank 3. Strict R2022.0 (2003–20) gives rank 1; 2007–24 gives rank 3.
  - The 2014 per-date table.

  From the other files: north was rank 1 on 7 dates and rank 2 on 1; the contrast ranks are 15, 7, 21 and 1; paired positive 20/21 (+0.009% vs 2020, and 2021 below); nulls.csv gives 4.38%, 2.30%, 98.5%, 33.9%, 8134/8192, 64.9% and 13.2%.
- **Caveats.**
  - By the study's own frozen rule, 2014 is *not* anomalous (the top-two stability check failed). "Elevated" here means a descriptive +20% and a rank of 2/22. That rank occurs by chance about 9% of the time.
  - "Regional" is fair for the west and north boxes. East ranks 4 and south ranks 6.
  - Processing-version and year effects cannot be separated.
  - The data end 5 March. The sentence about explanations "starting on March 8" holds only on the premise that a later elevation exists.
- **Rerun.** Not possible: raw/ is missing.

### flapfront — "The closest radar measurements came too late"
- **Claim vs files.** Every README table row matches score.csv:
  - FD ≤200: 18 passes, 3.384 vs 3.352, 10 wins. FD ≤100: 8, 3.861/3.870, 5.
  - H ≤100: 9, 4.871/3.402, 7. B ≤100: 7, 4.532/3.919, 5. H gap ≤30: 6, 4.567/2.376, 6.
  - The sensitivity rows: H 150/200 gives 7/20; B 50/100 gives 1/6.

  Other figures:
  - Geostrophic MAE 2.33/3.44 cm/s and model currents 9.28/4.95 cm/s match.
  - Separation of 61.35 km at 144 h (14 March 00:20) matches timing.csv.
  - The first within-100 km retained samples (FD 69.5 km and B 92.9 km on 14 March at 10:06; H 89.2 km on 15 March) match.
  - Closest sample: CryoSat-2 c2p0747 at 6.81 km. SARAL 494 at 26.19 km.
  - The breakdown figures (143.8 + 6.5 vs 150.06 km; 157.3 at 30 km; 160.4–86.9 across radii) match breakdown.csv.
  - The two Jason repeats split between the models.
- **Caveats.**
  - The headline's "before" depends on the 100 km threshold. A SARAL pass was 114.7 km from FD on 13 March, and a Jason-2 pass 141.7 km from the BRAN particle on 8 March.
  - "Retained" means after quality flags.
  - Altimetry is assimilated by both models (stated).
  - Pass-level results are fragile to dropping one pass at the fixed site.
- **Rerun.** Not possible: the raw RADS, HYCOM and BRAN files and ../../flapnative are missing. SHA256SUMS pins only raw inputs.

### flapopticalhistory — "Forty days of unusually strong light attenuation in the measured box"
- **Claim vs files.** From composites.csv: Kd ranks are 1 in all five windows, with the README's values. The five-window mean is 0.061135, 2020 is the runner-up at 0.051782 (+18.06%), and 2014 is +31.31% over the median. adg ranks are 7, 8, 3, 12 and 8, and 5 for the five-window mean (+5.84%). Pairs: 103/103, and 85/85 at ≥25% overlap. spatial.csv shows the common-footprint ranks of 3 and 2, and the 2022 runner-up margins. omit.csv shows rank 1 for every omission. challenge.txt and referee.txt match the stated control results.
- **Caveats.**
  - The title implies a continuous 40-day event, but the data are five 8-day composites. The body itself says they "do not establish a continuous event."
  - DOY 073 and 089 cover 32% and 34% of the box.
  - The strict 16-block balance test left 2014 unrankable in 3 of 5 windows.
  - Within the 190 pixels seen in all windows, the first two windows drop to ranks 3 and 2.
  - Selection effects apply: the study follows a prior 2013/14 look.
  - The ranking is robust to processing version (strict R2022.0 still gives rank 1).
- **Rerun.** Not possible: ../raw is missing.

### flapradar — "Early offshore radar and microwave check"
- **Rerun.**
  - `score.py` was rerun in a copy. Its output is identical to score.txt, and stress.csv is byte-identical.
  - `independently.py` was rerun. Its output is identical to independently.txt.
  - The venv lacks h5py, so I added a stub module. sample.py imports h5py but its functions are not called on this path.
- **Claim vs files.**
  - Aquarius and CAP 120 km and ellipse rows, and the SMOS 50 km and rain-corrected rows, match.
  - Dropping the 15-center A692 pass makes SMOS favor BRAN (0.5764 vs 0.5735).
  - At 100 and 150 km, SMOS favors BRAN for all three widths, both retrievals and all three centers. I checked all 18 cases.
  - Correlated recovery: 61–62% for SMOS at 100 km, 72–73% for SMOS at 200 km, 63.5–64.2% for Aquarius. The 10× controls are at least 99.9%. Scrambled data prefer HYCOM 100% of the time.
  - Nearest SMOS sample: 11.469 km at hour 0.105 (00:06 UTC), observed 34.698 ± 0.723, models 35.202/35.239.
  - The March 13 comparison gives 0.444 vs 0.355 within 50 km and −0.014 within 100 km.
  - The archive counts (434 global records; 257/28/22 SAR, none intersecting; ASF 0 and 85) match archive.txt.
- **Caveats.**
  - The sentence "At both 100 and 150 km BRAN has smaller residuals …" applies to SMOS. For Aquarius at FD ≤100 km, HYCOM is lower (0.16015 vs 0.16140).
  - The SAR search covers a public subset of catalogs. Several catalogs timed out or needed authentication (stated).
  - Salinity is a tracer, not a current, and the recovery tests are well under the study's own 95% bar (stated).
  - archive.py, sample.py, smos.py, ellipse.py and verify.py could not be rerun.

### flapwindobs — "Satellite-observed ocean winds, March–June 2014"
- **Claim vs files.** The support table matches 201403.csv through 201406.csv. The 38,947/39,038 and 16,840/48,984 split counts and the May domain means ((2.230, 0.650), (0.507, 1.343), (2.267, 0.585)) match domain.csv. The am/pm 1.783, platform 1.258 and strict/dry 0.643/1.367 figures match audit.txt. Direction consistency of 0.37–0.39° and scalar speed 0.05 m/s match audit.txt. There are 122 daily files per satellite in sources.tsv. From windsat201405.npz I recomputed n=32,947, median 1.101 m/s, p90 2.081, reversed 12.325 and angle 7.37° (n=32,265). The 16-day minima hold and the NaN masks match.
- **Caveats.**
  - The headline deliverable, 201403–201406.npz, is not staged. Its contents can be judged only through the summary CSVs.
  - The strict mask drops about 37% of cells in May and is strongly biased toward the south (stated).
  - WindSat and ASCAT share RSS processing and NCEP ancillary inputs, so they are not fully independent (stated).
  - The README records a fixed earlier regression (WindSat missing v set to 0). The staged windsat npz has matching u/v NaN masks, so the fix is present.

### img1855 — "A second thermal check at finer resolution"
- **Rerun.** `referee.py` in a copy: the 8-line view-ray geometry reproduces exactly. The script then stops because 2014-03-07.npz is excluded.
- **Claim vs files.**
  - result.txt matches the README: 73.27 m and 147.14 m; −0.033/−0.039 K and +0.013/+0.164 K; 500 m peaks of 0.122 and 0.009 K with 1,952 and 3,324 of 4,096; 1 km I4−I5 of 0.545 K with 193 of 4,096 and 7 of 15 nights.
  - My recompute of the other-night counts from observations.csv matches all four target/radius blocks.
  - The spherical check shifts results by ≤0.0015 K.
  - The 228 permutation hits fit the expected count of about 231, i.e. 4,096 × P(4 drawn of 140 include one of the 2 planted values).
- **Caveats.**
  - The only positive control is 10 K. No detection limit is established for a sub-footprint source (stated).
  - It shares scanner, scene and controls with the M-band test, so it is not an independent replication (stated).
  - The planned viewing-angle stratification is not reported.
  - The 4,096 local comparison counts cannot be checked here.

### native_ref — "A dark region near the edge of one comparison cutout"
- **Claim vs files.**
  - results.txt shows center flags all zero and comparison flags of 1 dark, 1 stripe≥30, 8 at ≥15 and 1 at ≥45.
  - checks.csv shows the single flagged window: row 10, offset (−32, +32), southwest with y positive pointing south. It has min_ratio 0.200913 (44/219) and stripe 51.
  - Groups: 25 and 59.
  - Matched shifts: 713 and 3,564.
  - Bars: 4,083, 20 and 6.
  - dark.txt shows 173 pixels at 237.33 m, touching x=0 and y=100 (left and bottom edges). The threshold 80 split gives 77 and 61; threshold 120 gives 215.
- **Caveats.**
  - The study depends on ../powernative (native.npz and mapped.csv), which is not here. Neither the pixel data nor the "modeled position 10" identity can be checked.
  - The stripe detector catches 20-unit bars only 6 times in 4,096 and misses bars offset by 4 px. A clean result says little about whether objects are absent (stated).
  - Overlapping windows are not independent (stated).

### thermal1855 — "No distinct thermal contrast at the reported light"
- **Claim vs files.** In scores.csv, 2014-03-07 shows pixel and fit in the 296.0–296.7 bin, background 296.35, point_diff = disk_diff = 0 and valid1 = valid4 = 0. Offsets: 76/80 are ≤0 and 71/80 are ≥0, matching the README. There are 14 other dates.
- **Caveats.**
  - The measurement is the palette-decoded display product, quantized at about 0.6 K, not radiances. "No distinct contrast" means "within one display bin."
  - 67 of 80 shifts are also exactly 0. "All shifts and dates had at least as much absolute contrast" is automatically true when the target is 0, so it says nothing.
  - The 4,096-point checks test only coordinate indexing. There is no planted thermal signal, so the sensitivity is unknown.
  - Missing cloud-top height is handled correctly as "unknown."
  - img1855 runs the same question at native resolution, and these two studies are not independent.
- **Rerun.** Not possible: the tiles/ PNGs and XML are excluded.
