# Referee batch: MH370 studies in mh370_w3a

Blind referee pass over the 19 study folders in this directory, refereed 2026-12-15.

**Method.** All reruns used `venv312/bin/python`, one script at a time. They ran in a full copy of this directory at `../_mh370_w3a_rerun/`, so sibling `../<name>` paths resolve the same way, and no study folder was modified. No network was used. "Byte-identical" means `cmp` found no difference between the regenerated file and the shipped one. Two studies import packages that are not available here: `gsw` (closed_clock) and the sibling module `timing` (fastcheck). For those I used an import-only stub that raises an error if any function is actually called. So every number I report from those runs comes from code paths that did not touch the missing package. Where a whole script could not run, I extracted self-contained functions (synthetic controls) or recomputed the summaries from the shipped result CSVs.

**Verdict standard.** As instructed, a study whose sibling inputs or raw downloads were not staged is judged on the code and result files present. Not being able to rerun the generating step is a caveat, not a failure, provided the text matches the shipped outputs and the code supports how they were made. I would give FAIL for numbers that do not reproduce, text that contradicts the outputs, or a claim that nothing present supports.

## Summary table

| Study | Question | Headline claim | Verdict | Numbers rerun | Notes |
|---|---|---|---|---|---|
| allchannels | Can one additive frequency offset fit every satellite channel for 153 frozen route fits? | Timing-only fits: −2 Hz leaves 8 of 51 failing; −1.5 Hz passes all 51; the three per-model common intervals do not intersect | PASS-WITH-NOTES | `controls()` (4,096 interval cases) rerun and passing; table recomputed from common.csv: exact; check.py passes | common.py needs 5 absent siblings. Which model label maps to which fit, and "upper limit from the late phone call", cannot be verified here |
| anchor_ref | Do the "eight passes" survive different handling of the two above-table early legs? | Freezing those legs at the 500 kt rate turns 8 passes into 0 under both fuel laws | PASS | Full audit.py rerun: tests.csv byte-identical, SHA OK; every number in the README checked | Thresholds (roots.csv) are frozen from upstream; baseline cubic margin is only ~0.0005 in rate |
| arcshape | Can the fixed earlier state reach SE at 501 s with flexible glides? | Closest of 9 glides ends 448 m short; ≈0.91 m/s mean wind would cover it | PASS-WITH-NOTES | Full replay (controls, gates, search, C++ build, multi, refine, corrections, independent, comparison): all outputs byte-identical | 448 m is the 10 s "stress" recovery (451 m at 12 s); optimum sits on bounds, so not a minimum (README says so) |
| audit2 | Independent re-integration of 88 bank-hold forks | Result reproduces; endpoints 123.835 km apart; ±1 s moves ≈1.9 km; still ≈6.8 km up at 00:21:06 | PASS-WITH-NOTES | audit.py rerun: replay.txt and replay.csv byte-identical; all REPORT numbers checked | Drift section (drift.py) needs an absent archive; independent code but identical frozen inputs |
| clocklink | Can either radar clock link to the proposed 18:28 route? | Australian clock links under a linear speed change; Boeing clock needs extra speed | PASS-WITH-NOTES | Full replay: cases.csv byte-identical; all four reports match results.txt exactly | "Link" means ≤2 timing widths (none ≤1); every level example misses the 18:27 frequencies by 10–29 Hz; Boeing counterexample is post hoc |
| closed_clock | Do weather-adjusted flights that match the sound also reach SE? | Six flights match the sound within 1 s but end 7.81–8.03 km from SE | PASS-WITH-NOTES | preflight → gates.txt identical; confirm.py reproduces all table ranges; range/bearing recomputed (≤5e-7) | Acoustic travel times (evaluate.py) not rerun: `gsw` missing. The 501 s target was chosen from the sound |
| displaced | How specific is the light-constrained route to its start point? | 126 of 2,048 displaced starts pass all four models | PASS-WITH-NOTES | summarize.py logic recomputed from displaced.csv: every count matches | move.py needs ../lightwind and ../weather; the crossing was chosen to suit the centre |
| dynamics | Can a recovered glide reach the northern gap A from the last two transmissions? | Yes in the model, and equally for every comparison site | PASS-WITH-NOTES | solve, verify, stress, steep, earlier, holdout rerun: 9 outputs byte-identical; regenerated path_B/C/SE/W match the excluded files' SHA256 | Start point back-solved from each destination; terminal timing fit by construction, frequency partly so; earlier fit worst miss ≈2.1× the 29 μs scale |
| early_replay | Can the 18:22–18:28 timings reach the CAPTION 18:28 point? | Yes with a course change: 7 timings within 1.01 widths | PASS-WITH-NOTES | geometry, early, straight, external, verify and optional fit.py rerun: all 12 CSVs byte-identical; verify PASS | Endpoint imposed; 1.01 is just over the 1-width screen; 18:27 frequencies missed by 15–19 Hz |
| edgeconnect | Are the 12 empty disks one region open to the map exterior? | One blank region, connected to the outside of both Phase 1 grids | PASS-WITH-NOTES | `inject()` and backscatter-only check rerun: identical to result.txt; walk.csv verified as a 1,849-step 4-neighbour path to the west edge | depth.npz and global5.npz not staged: the depth, combined-mask and full-extent flood fill cannot be rerun |
| edgepair | Are four survey "leads" really two pairs, and how stable are they? | Holds of 93–98 s give contacts with no Phase 1 or Phase 2 data within 1 km; 90/100 s do not | PASS-WITH-NOTES | Backscatter flags recomputed for all 324 rows (0 mismatches); whole result.txt summary recomputed from cells.csv: identical | depth.npz and ../warmturn absent: depth flags and the 4-anchor check not reproducible |
| fastcheck | Can the last two transmissions fit an 88-s flight to the water? | Only under specific assumptions: 10 km approach fails an energy bound; a low approach works at A and B and at 11 relocations | PASS-WITH-NOTES | 7 of 8 scripts rerun (timing stub): 8 CSVs byte-identical, path_B matches staged hash, stdout = verification.txt | signals.py needs absent ../timing. Nit: bound is 6.70 km, text says 6.71 km. Low-approach examples tuned to z = −1 |
| flowcurve | Does interpolation choice explain the fuel deficit? | Cubic inverse endurance gives the lowest held-out error and a 1,472–2,154 kg deficit; −3% short, −6% passes | PASS-WITH-NOTES | `controls()` rerun; full table recomputed from holdouts.csv and stress.csv: exact | Main script needs ../pressurefuel and ../pressureheight; only 5 held-out rows; 6% stress is post hoc |
| forks | What does one extra second of bank do to the endpoint? | Same history allows endpoints 124 km apart; ±1 s ≈1.9 km | PASS-WITH-NOTES | fork.py rerun: endpoints.csv and branches.csv byte-identical, log identical; table checked against mask.csv | classify.py needs ../joint; Inside/Outside rests on 0.15–1 km margins from approximate public outlines |
| frontier | Can an early impact reach any mapped opening? | Depends on the approach; centred timing at 10 km falls short at 500 kt; −1σ passes the straight test but fails the turn test at 3°/s | PASS-WITH-NOTES | None runnable (needs ../joint and shapely); all tables recomputed from straight.csv, turn.csv, paths.csv, robustness.csv: match | 2-D only; the 10 km counterexamples conflict with fastcheck's energy bound (REPORT says aerodynamics unchecked) |
| fuelanchor | Does the fuel calibration choice flip the verdict? | All 8 routes pass with the Boeing calibration, none with gross weight | PASS-WITH-NOTES | `controls()` rerun; all README numbers recomputed from roots.csv and anchors.csv: match | Cubic passes by as little as 18 kg; anchor_ref shows Boeing 8/8 → 0/8 when the above-table legs are capped |
| fuelend | Does forcing routes through the light raise fuel needed? | 34 pairs need 345–783 kg more; −3% clears all | PASS-WITH-NOTES | check.py passes; tables and stress counts recomputed: match | end.py needs absent siblings; light constraint confounded with 21:30 vs 21:00 turn time (said in the body, not the title) |
| fuelwidth | Does fuel to the start of descent vary along the line? | NE end needs 217–313 kg less than SW, in every model and weather field | PASS-WITH-NOTES | verify.py passes; table recomputed from fueltest.csv: exact | budget.py needs absent siblings; how km signs map to SW/NE cannot be verified here |
| hotwater | Does a warm-up oscillator model change accepted descents and contacts? | 262 new states, 399 contacts all within 1.87 km of the 105 earlier ones; L/R turn moves endpoint 142–164 km | PASS-WITH-NOTES | Every part of test.py not needing ../powerwater rerun: identical to results.txt; flight.csv pass counts checked | Headline 1.87 km (and the "39 replaced") need absent ../powerwater and ../warmref |

## FATAL items

**None.** No study has numbers that fail to reproduce, and no text contradicts its outputs. Every script that ran regenerated byte-identical outputs or logs. Every number I recomputed from shipped CSVs matched the text to the stated rounding, except one nit (fastcheck 6.71 vs 6.70 km).

These are not fatal, but each limits what a reader can verify independently:

1. **Not reproducible from this directory.** Eleven studies depend on sibling folders that were not staged: allchannels, displaced, flowcurve, frontier, fuelanchor, fuelend, fuelwidth, hotwater, edgepair, edgeconnect and closed_clock. In these, the generating computation could not be rerun; only the summaries could be checked against the shipped outputs. For frontier, nothing at all could be executed.
2. **Headline rests on unstaged data.**
   - edgeconnect: the joint-mask and full-extent claims depend on `depth.npz` and `global5.npz`, which were dropped by the staging size limit.
   - hotwater: the "within 1.87 km" headline depends on `../powerwater/mapped.csv`.
   - closed_clock: the acoustic arrival times depend on the TEOS-10 package `gsw`.

   These headlines match the shipped result files but could not be re-derived here.
3. **Fragile across studies.** fuelanchor's "all eight pass" under the Boeing calibration is overturned in anchor_ref, which was fully rerun: if the two above-table FL300 legs are capped at 500 kt, 8/8 becomes 0/8. fuelanchor's README notes the extrapolation but not this consequence.

## Detailed notes

### allchannels: PASS-WITH-NOTES
- **Can't rerun.** common.py imports `../earlierarc`, `../locationwidth` and reads `../longwidth`, `../twocalls`, `../uniformfit`, all absent. replay.sh also compiles `../locationwidth/walk.cpp`.
- **Rerun.** SHA256SUMS OK; check.py passes. I extracted `bounds()` and `controls()` and reran them: "4096 verified".
- **Recomputed from common.csv:**
  - Fits passing at −2 Hz: 19 (bend_speed), 43 (timings), 0 (joint), so 8 of 51 timing-only fits fail.
  - All 51 timing fits pass at −1.5 Hz.
  - Common intervals: −1.627..−1.149, −1.914..−1.335, −1.250..−1.174.
  - Last column: 29 / 51 / 46.
  - Joint and timings intervals are disjoint, so "no common intersection" holds.
  - Removing the final bursts changes no limit (low = no_final_low for all 153).
- **Caveats:**
  - The mapping of labels to fits (bend_speed = "Least squares", timings = "Smallest worst timing miss") is plausible but defined in absent code.
  - The last column is the timing-pass count. Timing is independent of a frequency shift, so this is not a separate joint test.
  - "Upper limit came from the late phone call": `ub = 1` is the upper voice extreme taken from `twocalls/intervals.csv` (absent). Which call it is cannot be confirmed.
  - At −1.5 Hz only 34 of 51 joint fits pass; the headline is correctly restricted to the timing-only fits.

### anchor_ref: PASS
- Standard library only; reads only `inputs/`. Reran audit.py (0.3 s): tests.csv byte-identical, SHA256SUMS all OK.
- **Checked against tests.csv and inputs:**
  - All 16 table multipliers and their pass counts.
  - 53 min: legs 3 and 4 are 0.54 h + 0.34 h = 52.8 min.
  - FL300 table maximum is 500 kt.
  - Supported-leg cubic margin: 0.961437954 − 0.961435046 = 2.9e-6.
  - Excess fractions 97.46% and 90.09%; −0.5 kt → 4; Mach → 6 (cubic only, smooth stays 8); +0.24 kg keeps 8; +50 kg → 4/6.
  - 43,627.49 kg, 172.51 kg and 119.4 kg.
  - 59.4 lb and 95.9 lb (2 × 29.707 and 2 × 47.973); 10 lb still fails; 50 kg fuel field fails; elapsed clock keeps 8.
  - Recovery of the published early multipliers to 1.2e-8; gross multipliers within 5.9e-7.
- **Reader caveats:**
  - Downstream thresholds (roots.csv) are frozen upstream outputs, not recomputed.
  - The original cubic case passes all thresholds by only ~0.0005 in rate.
  - The wording is appropriately hedged.

### arcshape: PASS-WITH-NOTES
- **Full replay.sh sequence rerun** in the copy, each step under 10 s: controls.json, tests.csv, opt.json, fine.json and replay.csv all byte-identical. comparison.py passes 9 + 8 rows; corrections.py prints −1.2594 / 0.0231.
- **Checked:**
  - 3×3 table against reference.csv.
  - 5.68 s late / 505 m (tests.csv row 12 s, 70–170: 506.675 s, 504.9 m).
  - 1.995 g / 329 KCAS, with interpolated exceedances of 1.5e-5 g and 8e-5 kt.
  - 0.91 m/s = 448 m / 492.97 s.
  - All crossings within 0.0019 s of 501 s.
  - Controls: 3,072/3,072 injected, 0 random, 2 shuffled. Ramp: 4,096 checks, 1.47e-11, 3 shuffled matches.
- **Caveats:**
  - The 448 m minimum is the 10 s recovery, which PLAN.md labels a stress test; at the planned 12 s recovery the best is 451 m.
  - The terminal angle sits on its 0.05° bound. In the 12-knot fits the last two knots both do, and the bank hold is at 0 s for 10 and 12 s recovery. The optimiser is therefore bound-limited, and a larger control family does better (README cites 241 m in `../arc_referee`, absent).
  - 524.331 s appears here only as a test_flight.py constant.

### audit2: PASS-WITH-NOTES
- audit.py reads `../dynamics/{parameters.json,witness.csv}` and `../forks/endpoints.csv`, which are present. Rerun (1.2 s): replay.txt and replay.csv byte-identical.
- **Checked against replay.txt and replay.csv:**
  - 123.835 km.
  - ±1 s: 1.894 / 1.896 km, +1.539° / −1.536°, 0.032 s.
  - 80 adjacent integer pairs: 1.793–1.981 km, median 1.892 km.
  - Headings 196.5° / 319.8°.
  - 305.05 KCAS, M 0.760, lift 0.246–1.406 g, accelerations 0.744 g down / 0.402 g up, lift rate 0.69/s, heading rate 1.63°/s.
  - Drag work 106.71–106.72 kJ/kg; 253 kt at sea level.
  - 6,808–6,813 m at 00:21:06; satellite elevation 38.81–38.87°; 17.83 NM.
  - Maximum discrepancy against the original endpoints ≈1 cm.
- **Not rerun:** drift.py needs `../drift/deliver/observations.tar.xz`. drift.txt does match the text (161,057 / 381; 74 d 6 h; 74; 583.44 / 584.57 km; 522.25 / 495.75 / 470.25 d).
- **Caveats:**
  - "Independent" means independent code with the same frozen parameters, so it checks numerics, not physics (the REPORT says so).
  - The ±1 s inside/outside margins (147 / 330 m) come from ../forks/mask.csv and are below the precision of the outlines.

### clocklink: PASS-WITH-NOTES
- Self-contained. Reran run.py (2 s): cases.csv byte-identical. report + validate + boundary + doppler output equals results.txt exactly. SHA OK.
- **Checked:**
  - The table is the increment-0, 5 NM rows (B 32/0/0; D 48/24/13; V 32/32/16; proxy 16/0/0).
  - 144 = sum of turn-limited 10 NM rows over 4 models × 3 increments; all ≤2 widths, none ≤1.
  - 71 level examples; 18:27 residuals −29.0 to −9.9 Hz; 0 within 7 Hz.
  - B needs 49.648 NM against a 47.875 NM budget.
  - The unshifted 49.09 NM is not printed by any script; my own WGS84 geodesic from proxy to target gives 49.093.
  - B at 290.50° / 40 kt: 4.13 NM, 0.56°/s, 1.56 widths.
  - Independent integration: 6.1 mm / 2e-5 μs (README rounds to 0.007 m / 0.00003 μs).
- **Caveats:**
  - The headline "permits a link" means position plus ≤2 early-timing widths; no case meets 1 width.
  - Every level D example misses the 18:27 frequencies by 10–29 Hz.
  - The 73 climbing cases have no Doppler check.
  - The Boeing counterexample comes from a post hoc finer sweep with a 40 kt increment.
  - `.scratch/test/` is a stale duplicate (no cases.csv) and should be ignored.

### closed_clock: PASS-WITH-NOTES
- **Not rerun:** evaluate.py needs `gsw` (listed in requirements.txt, absent from the venv, not installed because that would need the network). The acoustic travel times were therefore not recomputed.
- **Rerun with an import-only gsw stub:**
  - preflight.py: gates.txt identical (4,096 recovered; 2 of 4,096 permutations; all 1-s impostors pass).
  - confirm.py: all assertions pass. It prints every table range:
    - 501 s: 96/120 variants, −0.99..−0.54 s, 7,807–8,033 m.
    - 504.37 s: 36/120, +2.43..+2.89 s, 7,459–7,669 m.
    - Later group: 0/80, 82.19–83.30 s, 0.35–293 m.
    - Air/ground gap ≤4.1e-5 s; bearing offset 0.36–0.37°.
- I independently recomputed range, bearing and fixed-1485 for all 16 rows from check.csv: max difference 5e-7.
- **Caveats:**
  - The 501 s schedule was chosen from the sound, so "predict within one second" is consistency, not prediction (the README says so).
  - The "six flights" are 3 control modes × R1 / R2-transfer, not independent.
  - R2 transfers cross sea level 0.29–0.36 s early.
  - check.csv is frozen from `../weather_control` (absent).

### displaced: PASS-WITH-NOTES
- move.py needs `../lightwind` and `../weather` (absent). SHA OK. I recomputed summarize.py's logic from displaced.csv (2,049 rows; r = 10.06–49.95 km).
- **Matches:**
  - 290 / 256 / 263 / 304 within 58 μs; joint 126 at both resolutions; 0 within 29 μs in all four.
  - 33 / 29 (fine) and 34 / 30 (coarse).
  - Maximum resolution change 0.042 μs.
  - Best 47.72 μs at 10.53 km, azimuth 32.25°, against 52.00 μs at the centre; Doppler +0.08 Hz.
  - No control beats the centre on all three measures.
- **Caveats:** the centre row cannot be checked against lightwind/wind.csv here. The crossing was chosen to favour the centre (disclosed).

### dynamics: PASS-WITH-NOTES
- **Fully self-contained and fully reproduced.** solve, verify, stress, steep, earlier and holdout (each under 8 s) give byte-identical witness, path_A, sensitivity, negative, earlier, holdout, verification.txt and parameters.json. The regenerated path_B/C/SE/W.csv match the SHA256 that _STAGING.txt records for the excluded originals.
- **Checked:**
  - Five-site table: holds, headings, 44.52 / 44.65 / 43.77 / 42.24 / 48.48 NM, 524.3–525.9 s.
  - Terminal timing and frequency table (18,034.9 / 251.86; 18,382.1 / 179.67; 18,388.3 / −4.24).
  - 16,020 ft/min; 0.246–1.406 g; 305 KCAS.
  - Negative control z = −13.2; speed flag at 25.7–25.8 s.
  - Earlier-track table (313 / 439, 39.8 / 60.9, 36.1 / 50.2 μs; 479.38 kt at 180.33°; trend fits all at 485 kt); relocation controls 32.2–47.9 μs and 3.3–5.0 Hz.
  - C6 call +3.10 / +3.10 / +3.17 / +4.80 / +4.06 Hz, controls +0.87..+5.51, 222.36 Hz.
  - Sensitivity table (280 / 352 / 334 / 341 / 316 / 336 / 321 KCAS; 376 s); ATSB slope misses by 10.4 Hz; east and south winds fail 00:11.
  - Replay 0.14 m / 0.16 J/kg.
- **Caveats:**
  - Each start is back-solved from its destination with z targeted to 0, so the terminal timing match is by construction. Descent rates come from the frequencies, so that agreement is partly by construction too (the REPORT says so).
  - The "Yes" is an existence result in a prescribed-control point-mass model that reaches all five sites alike, so it has no locating power.
  - The earlier-track worst miss of 61 μs is ≈2.1× the 29 μs scale.

### early_replay: PASS-WITH-NOTES
- Self-contained. SHA OK. Reran geometry, early, straight, external, verify and the optional fit.py (all under 3 s): 12 CSVs byte-identical; verify prints PASS. extract_log.py (needs ../log.pdf and PyMuPDF) was not run.
- **Checked:**
  - 49.09 NM in 354 s gives 499.25 kt.
  - Two-turn path: 63.37 s turns, 319.96° middle course, 0.83°/s.
  - Height table: 25.64 NM; 4.78 / 4.96 / 5.23 widths; 1.01 / 1.19 / 1.47 widths.
  - Climb: 7.2 m, 1.18 widths.
  - Residual column t0–t7 exact.
  - Grid: 281 × 56 = 15,736; 3,610 within 2 widths; 299 within 2 NM (312.5–317.0°, 480–520 kt); no case meets distance and 1 width at any height.
  - Shifts 10.89 / 20.20 / 25.67 / 15.97 NM; 6-knot fits 0.76 / 0.74.
  - Frequency residuals −19 / −18 / −15 Hz; CAPTION vector −9 / −8 / −5 Hz, 7.91 NM, 1.63°/s, 1.95 widths.
  - Stress: 1.39, 1.29 and 1.70 widths.
  - T offsets: median 5,000 μs, range 4,931–5,031, 18:28 value 4,950.
- **Caveats:**
  - The CAPTION endpoint and velocity are imposed, so arrival is by construction.
  - 1.01 widths is just over the planned 1-width screen; the text correctly says "within 1.01".
  - The two-turn path misses the 18:27 frequencies by 15–19 Hz. Attributing that to a log-on transient is untested.

### edgeconnect: PASS-WITH-NOTES
- **Can't run:** depth.npz and global5.npz were not staged (SHA256SUMS fails for exactly those two), so replay.sh cannot run. Rebuild scripts need `../../records` and similar.
- **Rerun:**
  - `check.inject()`: 4,096 rings pass.
  - `check.run('back')` on back.npz: identical to the backscatter block of result.txt. Distance range 2,395.8–3,055.4 m; nearest WGS84 centres 2.40–3.06 km; one component holding all 12, exits N/E/W at 0, 250, 500 and 1,000 m dilation; 2,233 / 2,150 / 0.
  - walk.csv: 1,850 distinct cells, 1,849 unit 4-neighbour moves, from (1325, 4549) to column 0 (west edge), as in proof.txt.
- **Not checkable:** the depth, centre and any-overlap blocks (1.06–2.32 km; N/E exits; 1,712 of 4,096 sampled cells with 0 enclosed), and the full-extent flood fill (proof.txt). The README numbers do match the shipped result.txt and proof.txt (245,994 + 5,109,366 = 5,355,360 cells).
- **Caveats:** opening.png is referenced in the README but not staged. The walk cannot be checked against the mask.

### edgepair: PASS-WITH-NOTES
- **Can't run:** depth.npz not staged. jobs.py needs `../warmturn` and `../hotwater`; test.py needs depth.npz and `../warmturn/mapped.csv`.
- **Rerun:** the backscatter part of test.py on back.npz. The `back` and `back1km` flags match cells.csv for all 324 rows.
- **Recomputed from cells.csv,** identical to result.txt:
  - 90 s: 84 / 10 / 0 / 28 / 16. 100 s: 75 / 3 / 0 / 26 / 13.
  - All-empty holds 93–98 s for both states.
  - Pair separations 294.803 / 304.955 m; 1-s moves 1,498.6–1,543.3 m.
- **Caveats:**
  - Depth flags and the four anchor assertions cannot be reproduced.
  - The pairs are one template under two speed models, not independent leads.
  - The 93–98 s window was searched on a 1-s grid for only two chosen states.

### fastcheck: PASS-WITH-NOTES
- Reads `../dynamics` and `../frontier/paths.csv` (present) and `../timing` (absent).
- **Rerun with an import-only `timing` stub:** modified, bounds, examples, controls, sensitivity, validate and scan all ran (each under 6 s). Bounds, earlier, examples, grid, modified, path_A, relocated and sensitivity are byte-identical. The regenerated path_B matches the staged hash. Stdout is identical to verification.txt from "Running modified.py" onward. signals.py (conditional.csv) needs `timing.Case`/`pair` and was not rerun.
- **Checked:**
  - Southwest example: 6 Hz twice, 18,397 μs; repaired signals give 251.1 Hz and z −1.010 / 3.1°/s.
  - 9.61 km of height left; 549 KCAS at contact; 52.4° bank at 1.64 g; 407 KCAS for the 5 km start.
  - Energy bound: x ≤ 4.4163, D/W ≤ 0.1964, 302.87 m/s, 5.234 km and 1.470 km, 184 s and 162 s.
  - Low-approach example table and controls: 36.17 / 30.26 s; 165.74 / 167.06° → 280.13 / 267.73°; 1,517 m; 16,326 ft/min; 3.464°; 326.83 KCAS; 4.71°/s, 2.66°/s; 0.173–1.816 g.
  - Pullout sensitivity: 94.9 s / 774 m and 81.3 s / 780 m / 330.7 KCAS.
  - Heading sweep: z −2.31 / −2.13; C −1.80, W −2.97, SE +5.76.
  - Earlier fit: 48.8 / 47.6 and 74.5 / 72.7 μs; trend 41.8 / 41.1 μs. C6 call +4.48 / +4.40 Hz, controls 1.71–6.26 Hz.
- **Nit:** bounds.csv gives a maximum second-burst height from rest of 6,702.6 m, so the threshold is 6.70 km, not "6.71 km". The statement is still true, just slightly weaker than it could be.
- **Caveats:**
  - The energy bound holds only for the chosen clean polar and the screens (the REPORT says so).
  - The low-approach examples are heavily tuned (headings, holds and glide fitted to targets) and target z = −1, not 0.

### flowcurve: PASS-WITH-NOTES
- compare.py needs `../pressurefuel` (runpf.py, cost.csv) and `../pressureheight/results.csv`. Only `controls()` was rerun (passes). SHA OK.
- **Recomputed:**
  - Mean / max absolute flow error: 1.88 / 3.05, 1.03 / 1.58, 1.17 / 2.11, 1.55 / 2.37 %.
  - Deficits 1,896–2,745, 1,472–2,154, 1,440–2,087 and 987–1,585 kg.
  - Cubic: all 16 rows short at 0.97, all positive at 0.94.
  - Linear overestimates on all 5 held-out rows; smooth underestimates on both FL400 rows.
- **Caveats:**
  - "Eight routes" is 8 cases × 2 turn variants (16 rows).
  - "Wins" is based on 5 held-out points.
  - The 6% stress is post hoc (disclosed).
  - Agreement with pressurefuel/cost.csv is asserted in code but cannot be checked here.

### forks: PASS-WITH-NOTES
- fork.py rerun (4.9 s, using ../dynamics): endpoints.csv and branches.csv byte-identical; stdout = fork.log. classify.py needs `../joint`, so mask.csv was not regenerated. branches.png is not staged.
- **Table checked against endpoints.csv and mask.csv:** −5: 9.50 km in/in; −1: 1.90 km in/out (+0.147 km); 0: out/out; +1: 1.89 km in/out (+0.330 km); +5: 9.44 km out/in. 123.835 km; the 80 s case is 32.854 NM from the arc.
- **Caveats:** Inside/Outside margins of 0.15–1 km are smaller than the uncertainty of digitised public outlines, so they are not coverage facts. The fitted example was built to hit A (disclosed).

### frontier: PASS-WITH-NOTES
- **Nothing runnable:** earliest.py imports `../joint` (masks, gaps, timing) and shapely.
- **Recomputed from CSVs:**
  - Straight table: 520 / 512 kt at 0 km²; −1σ 370 / 362 kt, 14.03 km²; +1σ 670 / 662 kt; 5 km 431 / 424 kt, 12.53 km².
  - 3.48 s slack; nominal = strict; projection error ≤1.52 m.
  - Turn test: 16.81 km needed, 15.32 km available → 1.49 / 1.14 km shortfalls, or 0.87 / 0.52 km with zero minimum speed. At 4°/s with a 200 kt floor the shortfall is −0.37 km (passes); with a 473 kt floor it is still +0.27 km.
  - Refinement shifts ≤5.2 m.
  - Counterexamples: 28.91 / 22.57 s turns, 43.6 / 39.0 m ellipsoid miss, 21,056 ft/min.
- **Caveats:**
  - Mask labels ("reference" = strict, "without rectangle" = edge) are defined in absent code.
  - The 225° counterexamples are 2-D only. fastcheck's energy bound says a 10 km second-burst height needs ≥184 s, so they are not flyable under that model. The REPORT does say aerodynamics are unchecked.

### fuelanchor: PASS-WITH-NOTES
- calibrate.py imports `../flowcurve/compare.py`, which needs `../pressurefuel` (absent). `controls()` rerun: passes. SHA OK.
- **Recomputed from roots.csv and anchors.csv:**
  - Linked roots 0.9445–0.9577 (cubic) and 0.9565–0.9686 (smooth); Boeing multipliers 0.9442 / 0.9531; gross-weight multipliers 1.0082 / 1.0520.
  - Boeing margins 18–656 / 163–733 kg; 70 kg leaves 4 cubic passes; 150 kg keeps 8 smooth passes.
  - Linked gross-weight deficits 2,467–3,156 / 3,959–4,589 kg; fuel-field calibration passes 0.
- **Caveats:**
  - Cubic "all eight" margins go down to 18 kg.
  - anchor_ref, fully rerun here, shows the Boeing-calibrated 8/8 becomes 0/8 when the 502 / 510 kt legs are held at the 500 kt edge. That should sit next to the headline.

### fuelend: PASS-WITH-NOTES
- end.py and stress.py need `../routeweather`, `../longwidth` and `../lightbend` (absent; `../fuelwidth` is present). SHA OK; check.py passes (paired 645.5–782.8 and 345.2–543.4 kg; step ≤0.049 kg; ground-hold ≤0.585 kg).
- **Recomputed:**
  - Margins: prior −267..+114 / −292..−21; light −1,047..−534 / −835..−368 kg.
  - 7.71–8.47 min outside the table; climb ≈70 kg; joins ≤4.4 mm.
  - Light-family stress: −1% 0/0, −2% 14/27, −3% 34/34.
- **Caveats:**
  - The title attributes the extra fuel to "forcing the route through the light". The pairs also differ in turn time (21:30 vs 21:00), which the body discloses, so the effect is not isolated.
  - The stress test is post hoc.

### fuelwidth: PASS-WITH-NOTES
- budget.py needs `../fuelrange`, `../routeweather`, `../earlierarc`, `../uniformfit` (absent). SHA OK; verify.py passes (each of 4 series strictly decreasing over 16 steps).
- **Table exact from fueltest.csv:** differences 313 / 307 / 218 / 217 kg (0.7–1.0% of cruise fuel); Mach ≤0.8370; KCAS ≤298.35; step change ≤0.031 kg; no time outside the table.
- **Caveats:** the km sign → SW/NE mapping is defined in absent code. Minimum fuel to a partial-path cutoff with zero reserve (disclosed).

### hotwater: PASS-WITH-NOTES
- process.py and water.py need `../poweredjoin`, `../terminalfootprint` and `../finalheight`; test.py needs `../powerwater/mapped.csv`. All absent. SHA OK.
- **Rerun:** every part of test.py that doesn't need powerwater, identical to results.txt:
  - 262 / 399 / 1,310 rows; energy residual max 0.0218 m; all 136/136 imagery samples.
  - Times 487–564 s; paired L/R 141.7–164.0 km.
  - Offset counts 17: 58/45 … 50: 27/2, 60: 12/0, 80: 0.
  - Percentiles of sink, height and acknowledgement offsets.
- From flight.csv: 133 states pass left/right/recover; 129 pass none; steep and shallow pass 0. Refinement delta max 0.0116 Hz. "17 to 130 Hz" is the allowed search bound in process.py; realised offsets were 17.0–73.8 Hz.
- **Not checkable:** the headline "within 1.87 km of the 105 earlier contacts", the 3.18 km reverse distance, the per-mode nearest distances, and "replaces all 39". The figures do match results.txt.
