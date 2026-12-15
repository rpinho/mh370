# Referee batch: MH370 analysis studies (blind)

Referee date 2026-12-15. All reruns used `venv312/bin/python` (Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1, Pillow 13.0.0) inside copies under `_scratch_referee/`. Study folders were not modified. No network was used.

**Verdict rule.** The brief says FAIL when "the result can't be checked from what is here", and I applied that literally. Four studies were staged without their raw or intermediate inputs: excluded by staging, or kept in sibling project folders that are not in this batch. For those four I could only check that the README matches the shipped result files and the code. Their FAILs are about **reproducibility, not demonstrated errors**. In every one of them the README numbers I checked match the shipped outputs exactly. Each section says what the verdict would be if the inputs were supplied.

| Study | Question | Headline | Verdict | Numbers rerun | Notes |
|---|---|---|---|---|---|
| shelljoinref | Can any relabeling/join of the 50,000 USF v4 Feb-25 trajectories reproduce the published DTW scores? | No consistent join was recovered. Under the stated DTW model, a permutation-independent lower bound (min 3.3515 at ±3 days) exceeds all five published winners (2.769–3.071), so no permutation can work. | **PASS-WITH-NOTES** | Full `run.sh` on the 1.8 GB release. Output is **byte-identical** to results.txt. I wrote my own lower-bound code, and it reproduces all three table rows (6.58753536/384/224; 4.92545508/7014/41; 3.35154156/43676/8). | The bound holds only for unnormalized √Σ(Δ²) DTW, a band of ≤3 days and the unmodified 155-day `Isotope_day_interpolate` profile. The README states this. The S4 image test uses hand-calibrated constants and is a diagnostic only. |
| dnbside | Can a known surface light (flare/beacon) produce the dark-flanked VIIRS DNB spot? | "Yes in a brightness-rescaling experiment, but with limited support." 6 joint hits among 211,566 distinct-center injections, 0 among 24,210 nonoverlapping. | **FAIL** (not checkable) | None possible. All scripts need `sites.npz`, which staging excluded (18 MB), and `RAW` is excluded too. Every README number matches the shipped CSVs. | The "Yes" rests on 6 correlated hits (≈3 in 100,000) using thresholds set on this same target. The zero for disjoint windows is uninformative: about 0.7 would be expected at the same rate. |
| marktrackref | Do slow (≤3 kt) AMSA surface reports within 5 km pick out the disclosed contact locations (Q1 2018)? | "A slow surface report within 5 km is a poor exclusion rule": it finds P11 but misses U2a/U2b. | **FAIL** (not checkable) | `controls.py` reran and its output is byte-identical to controls.log (hash matches outputs.sha256). `compute.py` and `compare.py` need the AMSA data, `signed.csv` and `marktrackpositive`, none of which are here. The README table, sensitivity, edge and support numbers all match the CSVs. | "Poor exclusion rule" is a judgment drawn from 3 labelled points whose ground truth is not stated here. At all speeds, U2a has 4 reports within 1.45 km. |
| markepochtrade | With the burst time free over 301.5–305.5 s, how small can the first-burst Doppler correction δ be? | At J=3.155 m/s³ and \|a\|≤6 m/s², δ≤6 Hz is infeasible: δ ≥ 8.4759 Hz with exact heights and ≥ 6.8013 Hz with ±0.5 ft, so the minimum shortfall is 0.801 Hz. | **FAIL** (not checkable) | No script runs: all of them import sibling modules that are not present (`marktimesweep/certify`, `kernel`, `radio`, `envelope`) and need `python-flint`. As a partial check, I confirmed with exact rationals that both witness curves meet the acceleration cap, the jerk limit (3.15499 ≤ 3.155) and the Hermite identities, and that cert.json covers 301.5–305.5 with no gaps for both cases. Table numbers match the logs and fits.json. | The certificate verifier (`certify.bound`) is missing, so the lower bound itself is unverified. The claim is conditional on J, which is a "comparison scale" and not a physical limit. |
| flapcolor | Do Mar 8–14 2014 ocean-color images (Aqua, VIIRS) favor the HYCOM or BRAN currents for the FD0078 release? | Neither selects a model. Only Mar 11–12 passes for both sensors, and on the same 55 points Aqua favors HYCOM and VIIRS favors BRAN. | **FAIL** (not checkable) | None possible: the raw `.nc` files, the `../*.npz` caches and the HYCOM/BRAN/NCEP subsets are absent. Every number in the table and bullets matches the shipped CSVs (jackknife, colocated, swap, available, sameday, controls, summary). | The headline is appropriately negative. Its rankings are descriptive: the study's own null control gives a spurious joint winner 47–62% of the time. |

## FATAL items

1. **dnbside: inputs missing, nothing can be rerun.** `sites.npz` (the 283 cutouts that every script loads) and `RAW` (the hash list of the 36 DNB granules) were excluded by staging. `replay.sh` stops at its first `shasum -c SHA256SUMS`, because SHA256SUMS lists `RAW`, `sites.npz` and the EOG CSVs, none of which are present. The README link to `RAW` is dead.
2. **marktrackref: primary data missing.** The AMSA CTS regional CSVs and monthly ZIPs (`../../aislater`), the site coordinates (`../../markmaptruth/src/signed.csv`) and the comparator (`../../marktrackpositive/src/summary.csv`) are all absent. `replay.sh` also needs a git repository, which was excluded. Only the synthetic-control script can run.
3. **markepochtrade: verifier missing.** The lower-bound certificate cannot be checked because `certify.py`, `kernel.py`, `radio.py`, `envelope.py` and `sweep.py` (from the sibling projects marktimesweep and markkinbound) and all INPUTS files are absent. The headline is a mathematical bound, so this is the central claim.
4. **flapcolor: imagery and current fields missing.** `../raw/aqua.nc`, `../raw/viirs.nc`, the derived `../aqua.npz`/`../viirs.npz` caches and the HYCOM, BRAN and NCEP subsets (`../../flapnative`, `../../flapfront`) are absent. The ERDDAP queries in requests.txt could rebuild the imagery, but not the pinned velocity fields.

No fatal **scientific** error was found in any study. shelljoinref has no fatal items.

---

## shelljoinref (PASS-WITH-NOTES)

**Question.** Can any join or relabeling between the 50,000 simulated trajectories in the USF v4 release (`feb_all.csv`) and `DTWscore_fromFeb25.csv` reproduce the published DTW scores?

**Rerun.** I copied the folder to `_scratch_referee/shelljoinref` and ran `sh run.sh <abs>/_data/usf_v4` (Apple clang 21, C++17). All 8 input SHA-256 hashes verified and every assertion passed. `diff results.txt replay.txt` is empty: all 45 lines are byte-identical. Wall time was about 10 s with the file already cached. The temporary `dump.bin` was removed by the trap.

**Independent check of the lower bound.** I wrote a separate implementation (`_scratch_referee/lbcheck.py`). It uses explicit per-day windows with index clipping, not the study's `sliding_window_view` with edge padding, and maps the scores by ID independently. It gives:

| ±days | min LB | particle | published below |
|---|---:|---:|---:|
| 0 | 6.587535358 | 384 | 224 |
| 1 | 4.925455082 | 7014 | 41 |
| 3 | 3.351541560 | 43676 | 8 |

This is identical to the README. The five published winners are 2.76859–3.07119.

**Lower-bound argument against the code.** The argument is sound.
- With a Sakoe–Chiba band r=3, every simulated day i is matched to at least one isotope day j with |i−j|≤3. Each matched cell costs at least the squared distance from a_i to the isotope interval [min, max] over that window. The path visits every i, so the total cost is at least the sum of those per-day minima. This is the standard LB_Keogh argument, applied with the roles reversed.
- `box(iso,3)` builds that interval. Edge padding only repeats endpoint values, so the interval is never widened illegitimately.
- Widening each simulated value to its ±k-day range, and setting a day's term to zero if any reading in the window is NaN (`min`/`max` propagate NaN and `nansum` drops it), can only lower the bound. Its use as a "local resampling or convex weighting" relaxation is therefore valid.
- The bound is a minimum over all 50,000 particles, so it does not depend on any ID mapping.
- The C++ DTW was cross-checked in code against a full DP at r=0, 3 and 18. The bound was also asserted to hold on every complete real series in all five daily conventions.

**Other README statements checked against the output:**
- 6,233 launch locations, 8 repeated blocks and 135 differing lag comparisons.
- 49,248 complete midnight tracks; the minimum is 6.85995 at ID 384, and ID 384 is first in all five conventions.
- 312 arrangements per convention, with at most 1 agreement at 1e-6.
- The ID correlation is 0.00862, and 95/49,925 scores agree at 1e-6 under nearest-neighbor matching.
- The black S4 trace is visible on 133 days, 4 of them more than 0.3 °C off.
- The S4 conflict table matches.

All of these match.

**Caveats a reader needs:**
1. The bound applies only to unnormalized DTW (√ of the sum of squared differences), a band of ≤3 days and the released 155-value `Isotope_day_interpolate.csv`, in °C. It fails under any of these: path-length normalization, a wider band, z-scoring or scaling, dropping or compressing missing days, or a different isotope profile. The release also contains `Isotope_day2.csv`, which is neither hashed nor tested. The README states these limits; the headline "even an arbitrary permutation fails" must be read with them attached.
2. The S4 image comparison relies on hand-set calibration constants (x0=3752 px, 22.806 px/day, 170 px/°C, 28 °C offset). The code checks them only through the black-line fit. The README correctly calls this a diagnostic, not a reconstruction.
3. The "312 arrangements" and "2,048 injections recovered" figures are software checks, not statistics, as the README says.
4. Pinned versions: the README asks for `uv`/Python 3.12. NumPy 2.5.5 and Pillow 13.0.0 in my venv matched requirements.txt.

## dnbside (FAIL: not checkable from what is here)

**Question.** Can a known compact surface light (an upstream gas or oil flare from VIIRS Nightfire, or a charted beacon) produce the candidate DNB spot's features? Those features are the bright strongest neighbor (≥4.894 scales) together with negative left/right flanks (≤−1.612 scales).

**Why FAIL.** `test.py`, `degrade.py`, `report.py` and `bias.py` all start from `np.load('sites.npz')`, which staging excluded as too large. `grab.py` would rebuild it, but needs 36 local NASA granules and the `RAW` hash list, which was also excluded. `replay.sh` would fail at its first checksum step. Nothing could be rerun.

**What I checked (all consistent):**
- The injection table matches the `unique.csv` aggregates exactly: 211,566/475/77,479/6 (unique), 24,210/19/8,966/0 (disjoint) and 66,415/211/24,242/4 (day66).
- The s_4548 rows match `variants.csv`: native unique 39,098/215/616/1, disjoint 4,480/11/85/0, swapped unique 39,101/394/576/3.
- The duplicate counts reconcile: 5,788 − 1,373 = 4,415, and 505 disjoint windows (25,250/50).
- The injection checks match: 1,498 for candidate-like, 0 impulse, 0 positive wings, 55 for two adjacent.
- For s_4548:
  - z ranges from 82.9 to 1,159 with distances ≤298 m.
  - The excess is 48.15 against the candidate's 0.724, a ratio of 66.5, which the README rounds to "about 67".
  - 0 of 3,961 shifted comparisons pass.
- 71/96 site passes against 2,537/48,090 shifts, 56 main and 50 templates.
- The minimum flank fraction is 1.48%, against the candidate's −12.84% (−1.6124/12.559).
- 17 templates have dark backgrounds, 5 of which are split.
- Perak on March 6 (doy 65): 0.729, 520 m, z 9.05, neighbor 7.98.
- The code matches the methods text (8σ MAD detection, 3–5 ring, 11×11 with ≥118 valid, row 9 mod 16, median 0.166–0.366, scale 0.03–0.10, peak 8–20).

**Wording.** The body is carefully hedged ("not six independent observations", "neither a p-value", "thresholds arose from a previous exploratory result on this very target"). If the inputs were supplied I would expect **PASS-WITH-NOTES**, with these notes:
- The "Yes" headline is an existence result. It rests on 6 hits in 211,566, using thresholds tuned on the target, and those hits come from 5 templates against overlapping backgrounds.
- "The same experiment on nonoverlapping backgrounds yields no such combination" is true but carries no evidential weight. At the overlapping rate, about 0.69 hits would be expected among 24,210.
- The single fixed-light witness (s_4548 March 2 template, background row 585 col 1217) is one background patch that appears in two anchor extracts.

## marktrackref (FAIL: not checkable from what is here)

**Question.** Do AMSA Craft Tracking System surface position reports (Jan–Mar 2018) within 5 km, in particular slow ones at ≤3 kt, coincide with the disclosed contact locations (U2a, U2b, the "1005 example", P11, P13, P14)?

**Rerun.** I ran `controls.py` in a copy (0.2 s). Its output is byte-identical to `controls.log`, with SHA-256 4a6c69b3…, matching outputs.sha256. `compute.py` and `compare.py` need `../../aislater` (AMSA CSVs and ZIPs), `../../markmaptruth/src/signed.csv` and `../../marktrackpositive`, none of which are present. `replay.sh` also needs the excluded `.git`.

**What I checked against the CSVs (all consistent):**
- Every cell of the README table matches the `wide` rows of scores.csv.
- Every endpoint shift leaves the 5 km counts unchanged.
- 17.939 km for the example when 22 January is dropped, and 61.663 km for P13 when 31 March is dropped.
- At 120 m, U2a has 3–4 reports, U2b exactly 1 and the example 0. At 1 km, U2b has 0–1 and the example 0–2 in Q1. Slow counts are unchanged at every site.
- P14 is 38 m inside the threshold.
- Clearances are ≥163 km in the regional crop and ≥370 km in the wider crop.
- Support within 25 km: the example has 6 reports on 2 days in its short window, and 5 slow reports on a single day in Q1. P13 and P14 have no reports in their northern half.
- The distance code (pyproj, with cross-checks against Vincenty and Earth-centered chords) and the triangle-inequality bounds are correct.

**Wording.** The counts are stated with proper limits ("cannot establish underwater acquisition…"). However, the headline judgment "a slow surface report within 5 km is a poor exclusion rule" generalizes from three labelled cases. The study does not establish here why U2a and U2b *should* be flagged, and that reasoning lives in the unstaged markmaptruth. It is also specific to the ≤3 kt filter: at all speeds U2a has 4 reports within 1.45 km. With inputs supplied I would expect **PASS-WITH-NOTES**, with the note that "poor" rests on n=3 with unstated ground truth.

## markepochtrade (FAIL: not checkable from what is here)

**Question.** If the burst epoch is allowed to vary continuously over 301.5–305.5 s, how small can the extra first-burst correction δ be under a shared two-ephemeris Doppler model? The motion model caps vertical jerk at J=3.155 m/s³ and |a| at 6 m/s².

**Why FAIL.** Every script imports modules from `../../marktimesweep/src` and `../../markkinbound/src` (`certify`, `sweep`, `kernel`, `radio`, `envelope`). It also needs `python-flint`, `boeing.zip` and the trajectory CSVs. None of these is here. The headline is a mathematical lower bound whose verifier (`certify.bound`) is absent, so it cannot be checked.

**What I checked:**
- **Table against logs.** The table matches `lower.log` and `upper.log` (fits.json): exact 8.479733/8.479807/8.475927 against upper values 8.482511/8.484632/8.480761, and rounded 6.805129/6.805200/6.801326 against 6.810101/6.812228/6.808363.
- **Fixed-time comparison.** The fixed-epoch values are 9.3017 and 7.1532, so the savings are 0.82 and 0.34 Hz. The minimum shortfall is 6.801326 − 6 = 0.801 Hz.
- **Witness curves.** In exact rational arithmetic (`exact.csv`, `rounded.csv`, 1,217 knots each), both satisfy:
  - |a| ≤ 5.99999;
  - peak jerk 3.15499 ≤ J;
  - the Hermite velocity and height identities.
  The rounded heights differ from integer feet by ≤0.5 ft.
- **Certificate coverage.** `cert.json` covers [301.5, 305.5] with no gaps: 48 cells for exact and 50 for rounded, matching lower.log.
- **Geodesic transport bound.** The bound g(L)/L ∈ [1−κL²/6, 1] is correct, with κ ≤ (1.01/6.35e6)² ≥ the maximum Gaussian curvature of WGS84 (≈ 1/6.357e6²), and the code implements exactly that interval. The linear-interpolation remainder J·d²/8 is the standard bound.

**Wording.** The wording is properly conditional ("assume the specific inputs and model conventions", "unrelated to statistical confidence"). It openly reports that the radio gate has poor specificity: 2,540 of 4,096 scrambles pass. With the sibling inputs and verifier present I would expect **PASS-WITH-NOTES**, with these notes:
- The result depends on the choice of J. J=3.155 is a comparison scale, and a larger J would weaken the bound.
- The witnesses have margins of only about 0.00025 Hz.

## flapcolor (FAIL: not checkable from what is here)

**Question.** Do daily Aqua MODIS and VIIRS chlorophyll images from 8–14 March 2014 near the FD0078 site favor HYCOM, BRAN or no motion, when the later image is advected backward?

**Why FAIL.** `paths.py`, `compare.py`, `controls.py`, `referee.py` and `cross.py` need `../raw/{aqua,viirs}.nc`, the derived `../{aqua,viirs}.npz` and the pinned HYCOM, BRAN and NCEP subsets in `../../flapnative` and `../../flapfront`. None of these is present. The ERDDAP queries could re-download the imagery (I did not, since no network was used), but not the pinned current fields.

**What I checked (all consistent):**
- **Table.** All six rows match `jackknife.csv`, `colocated.csv` and `swap.csv` (mid frame, 07 UTC). The correlations select the same winner as RMS in every row.
- **Overpass hour.** The opposite ranking holds at 05 UTC (49 points) and at 09 UTC (53 points).
- **Cross-sensor swaps.** With Aqua earlier and VIIRS later, BRAN wins. In the reverse direction RMS favors HYCOM (.0492 against .0498) while correlation favors BRAN, as the README says ("splits").
- **Leave-one-tile-out.** The winners are stable when any one tile is dropped.
- **Availability.**
  - No finite pixels lie within 50 km on 13 and 14 March.
  - Aqua passes 1 test and VIIRS 4: VIIRS gives H, S, S and B.
  - Upstream separations are 8.7–13.2 km.
  - Under the strict mask, the single VIIRS pass favors S.
  - At 200 km, S has the lowest error for both sensors.
- **Same-day spread.** .0545 and .0567 between sensors, against .0570 between models.
- **Controls.** 77.8–100% with no growth, 37.8–80.1% with growth 1, and 46.6–61.5% for the null joint H or B win.

**Wording.** The headline is negative and adequately hedged ("No location or debris origin follows"). If the inputs were supplied I would expect **PASS-WITH-NOTES**, with these notes:
- "Favor opposite currents" is descriptive only. The study's own null control produces a spurious joint HYCOM-or-BRAN winner 47–62% of the time.
- The opposite ranking appears only after restricting to the 55 co-located points. On its own valid set, VIIRS favors static.
- The VIIRS product's long_name refers to Kd490 (the README discloses this).

---

Scratch copies and the independent check script are in `_scratch_referee/`. That folder holds the full shelljoinref rerun (`replay.txt`), a marktrackref copy, and `lbcheck.py`. The parse binary was rebuilt there; the temporary dump.bin was deleted.
