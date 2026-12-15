# Referee batch: MH370 studies (mh370_w3b)

Referee date: 2026-12-15. Every folder in this directory was refereed blind; there are 19 studies. All reruns were done one at a time, serialized through a lock, in copies of the whole tree under `../mh370_w3b_refwork/` and with `venv312/bin/python`. No network was used and no study folder was modified.

**Read this first.** Most studies join outputs from sibling folders (`earlierarc`, `pressureearly`, `terminalfootprint`, `lightjoin`, `displaced`, `navigation`, etc.) that were not staged here. For those studies the **generating scripts could not be rerun**. Their verdicts rest on (a) the staged result files matching their SHA256SUMS, (b) every headline and table number recomputing exactly from those result files, and (c) a code read. That shows the README is *consistent with* the shipped results. It does not show the results *reproduce from raw inputs*. Only `referee13102`, `test_audit`, `timing` (except its area overlay), `longwidth` (summary), `singleradio` (compare), `windclock` (gates/shift), `locationwidth` (chart) and parts of `polar_se` could actually be regenerated, and all of those came out byte-identical.

## Summary table

| Study | Question | Headline | Verdict | Numbers rerun | Notes |
|---|---|---|---|---|---|
| joinnoise | Why do the five-parameter fits that drop 19:41 predict it so poorly? | All 51 fits that omit 19:41 put the turn at its earliest bound (−1784 s); linear amplification ≈7×; linear shortcut misses by >120 μs | PASS-WITH-NOTES | `validate.py` rerun OK (15/216.38, 2/27.65, 0/0.597, 1/1.517 match `cross.csv`); 51/51 at bound recomputed from `longwidth/hold.csv`; 7.05–7.10×, n0 0.141–0.142, min miss 124.53 μs | `noise.py` needs unstaged `earlierarc` so no CSV regenerated; README:13 garbled; noise models are thought experiments (disclosed) |
| jointflight | Do any joined radio + fuel + water-contact routes survive? | None of 313 primary / 36 selected passes the baseline fuel test; 146/286 and 9/27 at 94% flow and 29.01 μs | PASS-WITH-NOTES | `join.py` stress test reproduces 2048 accepted / 6144 rejected, then stops on missing `pressureearly`; every README count matches `counts.csv`; baseline "none" confirmed independently from `pressurefuel/cost.csv` (all margins negative) | Denominators, 16/11 imagery counts and radio pass sets come from unstaged siblings; "no model survives 88.557 s" rests on a hard-coded 0 (`join.py:55`) plus an assert on unstaged data, so uncheckable; result is knife-edge at 29 vs 29.01 μs (disclosed) |
| lightbend | How does the worst timing miss change as the later turn moves 20:15→21:45? | 21:00→21:30 cuts the worst miss from 48–60 μs to 31–33 μs | PASS-WITH-NOTES | Full 7-row table recomputed from `epochs.csv` (357 rows); all ranges and ≤58 counts match; closure ≤0.041 m; 0 trials meet 29 μs | `run.py`/`check.py`/`figure.py` need unstaged `lightjoin`/`sumatra`, so "21:00 reproduces earlier fits" is uncheckable; PLAN says 48–61 (data: 48.35–60.30); 21:30 is best of 7 epochs tried; PNG not staged |
| lightcall | Do the early records and 18:39 call discriminate the light origin from 126 displaced alternatives? | Six alternatives 10.2–13.8 km away fit all 51 call readings under both profiles and all four models | PASS-WITH-NOTES | From `early.csv`: 15/28/14 common, 6 all-call (ids 85, 320, 401, 429, 642, 1545), origin passes 8/8, pass flags 0 mismatches, k=2 overlap 24/22 | 10.2–13.8 km (needs `displaced.csv`), "51 readings" and injection tests are uncheckable; "24 and 22, respectively" is ambiguous; max closure 0.972 m vs 1 m limit |
| locationwidth | How wide is the band of endpoints passing the screen around a fixed model? | Centre score 0.541; all 81 along-arc points pass; across-arc fails beyond ~±2–3 km; 15/17 samples pass | PASS-WITH-NOTES | `check.py` OK; `chart.py` reproduces `width.png` byte-identical (hash matches `_STAGING.txt`); all numbers match `spokes.csv`/`fixed.csv` | `width.py` needs unstaged `fastcheck`/`reach25`/`flight13102`, so the 138° bearing and "byte for byte" are uncheckable; the "precision" in the opening sentence holds only within one fixed model |
| longwidth | Do the five-parameter fits survive leaving out one timing epoch? | 0, 0 and 29 of 51 pass held-out; misses 54–135 μs | PASS-WITH-NOTES | `inspect_tracks.py` reruns and reproduces `summary.txt` byte-identical, asserts pass; endpoint closure ≤0.0099 m; one check at 0.135 m | Fits need unstaged `earlierarc`; the omitted epoch is always the worst residual |
| nearpoint | Does the radial screen near the point separate passing and failing tracks? | Radial-bin table: 2048 tested, 1014 later, 1013 full | PASS-WITH-NOTES | `screen.csv` table reproduced exactly; `early.csv` 8120 rows, 0 mismatches, max gap 0.025 m | `late.csv` excluded from staging (>500 KB, so the SHA check reports it missing); 82.67/82.61 μs counterfactuals and the 120-vs-480-step agreement (README:15,17) are uncheckable |
| polar_se | Can the fitted performance polar reproduce the SE trajectory in R1/R2 weather? | R1 fits miss SE by 0.35–0.41 m; R2 replay misses by ≈222 m (dt −0.26/−0.27 s); 20/20 ocean variants match | PASS-WITH-NOTES | `regress.py`, `tests.py`, `controls.py` pass; all README figures match the result CSV/JSON files; `result.csv` agrees with `times.csv` | fit/extend/sweep need excluded `steeptime2.npz`; `evaluate.py` needs `gsw` (not installed); no SHA256SUMS; "0.37–0.41 m" is the air-integrator range only; fits sit at the 330 kt and 2 g limits (disclosed) |
| poweredjoin | Which powered-descent cases survive the joined fuel/timing screens? | Counts in the table; 39 primary tight matches; 73/73 adaptive checks pass | PASS-WITH-NOTES | All counts recomputed from `stats.csv`/`cases.csv`/`verified.csv`; max energy error 0.0072 m; altitude ranges; `loss.csv` state 11,445 m at 10.30 m/s | Needs unstaged `fuelanchor`/`terminalpressure`/`singlefuel`/`finalheight`; README:5 claims (six cases reduce to two states, 150 kg limit) uncheckable |
| powerwater | Where do the surviving powered routes reach water, and is it inside mapped coverage? | 35/39 starts pass; 105 water contacts at 477–576 s; all inside coverage | PASS-WITH-NOTES | All counts recomputed; SHA OK; `verified.csv` identical to `poweredjoin`'s copy; coverage flags all 1 | `ocean.py`/`verify.py` import unstaged `terminalfootprint`; the simulation, coverage masks, 4,096-case tests, 0.022 m check and "117–184 km" are uncheckable (staged pairs span 137.99–167.93 km) |
| pressurefuel | Do smooth vs local fuel-flow models agree on FL380 tracks? | The models disagree by 901–1,170 kg on the same track | PASS-WITH-NOTES | Deficit table, 3%/6% admissions, step sensitivity 0.165 kg and speed error 0.0017 m/s recomputed from `cost.csv`; I independently confirmed 901.06–1170.05 kg at 00:17:29 | **The 901–1,170 kg range holds only at 00:17:29, which the headline sentence omits; across all four cutoffs it is 876–1,184 kg.** `runpf.py` needs unstaged siblings; R2 rejection "by <0.005 μs" is uncheckable; SHA covers `cost.csv` only |
| radioweight | How does reweighting the radio channels change the cost ranking? | Ratios ≈1.1965/1.2006/1.2006; the ±40 ends are always the extremes | PASS-WITH-NOTES | All 36 ratios recomputed from `cost.csv` reproduce `summary.csv`; `validate.py` passes | `score.py` needs unstaged `twocalls`/`earlierarc`/`allchannels`, so the costs themselves are unverified; "independent reconstruction within 1e-6" needs unstaged `../cbias` |
| referee13102 | Does sample 13102's terminal descent survive dynamic shear and force checks? | Shifts and crossing times in the table; CL ≤1.089, load ≤1.905 g | PASS-WITH-NOTES | **Fully self-contained**: `test.py` + `integrate.py` regenerate `budget.csv` and `dynamic.csv` byte-identical | CL max is 1.08818, so "at most 1.089" is a valid bound; the README cites only the ERA5 peak imbalance (31.95 kN) while R1/R2 reach 39.81/42.46 kN; results depend on the 13102 boundary condition (disclosed) |
| singleradio | Can a single radio solution satisfy both final bursts and fuel? | Example −28.87 vs +3.19 Hz, both within 58 μs; 150/250 kg fuel results | PASS-WITH-NOTES | `compare.py` regenerates byte-identical; example, count table and minimum deductions 222.4/203.1 kg reproduce from CSVs | Radio scripts need unstaged `joint_ref`/`singlefuel`; the 250 kg allowance was chosen after seeing the results (README admits this) |
| sky370 | Is the satellite clear of the horizon at the final events? | Elevation 38.72–38.85° at 00:21:06; clearance ≥33.70°; ≥12.98° under a 100 km satellite shift | PASS-WITH-NOTES | `clearance.csv` reproduces the stated values; an independent spherical calculation gives ≈38–39° | `sky.py` needs unstaged `terminalfootprint`/`earlierarc`; the README truncates rather than rounds (33.7052→33.70, 12.988→12.98), which is conservative; margins are tens of degrees |
| test_audit | Do the frozen radar/turn fits survive an audit replay? | RMS 27.19/212.83/231.65 μs; −2.57 NM slack; "impossible turn" needs ≥1,007 kt | PASS-WITH-NOTES | `audit.py`, `projection.py`, `smooth.py`, `verify.py` regenerate all 13 CSVs byte-identical; SHA OK | Replays frozen fits from unstaged `weatherflight`/`dynamics` and does not refit; "at least 1,007 kt" rounds up 1006.58 (should be "about 1,007" or "≥1,006"); "impossible" depends on the 550 kt / 3°/s caps and fixed altitude; radar-only A is inconclusive (+0.93 NM) |
| timing | How much do timing probes shrink the feasible area? | Area 260/69 → 93/90 km²; turn ≥106° | PASS-WITH-NOTES | `timing.py` + `envelope.py` regenerate cases/probes/motion/envelope CSVs and log byte-identical; `run.txt` matches except area lines | The headline areas come from `overlay.py` (needs unstaged `../navigation` + shapely), so they match the stored `overlay.csv`/log only; "at least 106°" rounds up 105.86° |
| uniformfit | Does one uniform fit pass in all modes? | 36 and 46 pass; 29 in held-out; 0 strict | PASS-WITH-NOTES | `check.py` passes; SHA OK; 36/46 from `results.csv`, 29 from `longwidth/fit.csv` | `solve.py` needs unstaged `earlierarc`; "0.001 Hz" agreement exists only as an assert; counts sit on the cut-offs (15 failures miss 7 Hz by 0.03–0.25 Hz; 5 miss 29 μs by 0.01–0.38 μs) |
| windclock | Does a wind-corrected clock make the early cases consistent with both checks? | None of 16 cases passes both checks; early cases 4.0–9.6 s early; matches 71→109 with 0 overlap | PASS-WITH-NOTES | `preflight.py` + `verify.py` regenerate `gates.txt`/`shift.csv` byte-identical (with an import-only `gsw` stub, never called); `summary.csv` recomputed from `combined.csv`; SHA OK | `combine.py`/`clock.py` need `gsw` and were not rerun; `weather.csv` is frozen from unstaged `arc_weather`; "exceeds 2 g" is marginal (2.024–2.030 g) |

Verdict counts: PASS 0, PASS-WITH-NOTES 19, FAIL 0.

## FATAL items

None. No headline number failed to reproduce from the result files present, and no rerun produced a mismatch. The issues below are the most serious non-fatal ones. A reader should not quote these numbers without their qualifier:

1. **pressurefuel**: the headline "901–1,170 kg" is conditional on the 00:17:29 cutoff, which the sentence omits (all cutoffs: 876–1,184 kg).
2. **jointflight**: "No model here survives … 88.557 s" cannot be checked here (`hard_deadline` is hard-coded to 0 at `join.py:55`).
3. **lightcall**: the "10.2 to 13.8 km" in the headline cannot be checked here (`displaced.csv` is not staged).
4. **test_audit** / **timing**: bounds stated as "at least 1,007 kt" / "at least 106°" round *up* the computed 1006.58 kt / 105.86°.
5. Across the batch, most studies' generating code depends on unstaged siblings. Their results are verified for internal consistency, not reproduced.

## Per-study notes

### joinnoise


#### Question
Why does dropping the 19:41 timing from the five-parameter bend_speed ground fits (51 longwidth states) give such poor predictions? The study uses a local linear null-contrast analysis and synthetic noise sensitivity checks.

#### Headline
"All 51 fits that omitted 19:41 put the turn at its earliest allowed time." The linear approximation amplifies a miss about 7x (weight n0 about 0.14). The linear shortcut misses the real held residual by >120 μs at every site/weather pairing.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- Copy: mh370_w3b_refwork/groupA/mh370_w3b/joinnoise. `shasum -a 256 -c SHA256SUMS`: linear.csv, cross.csv and noise.csv all OK.
- `noise.py` NOT rerun: it imports `../earlierarc/earlier.py` (noise.py:5-6), and earlierarc is not staged. Only longwidth is present.
- Ran `runlocked.py <copy>/joinnoise 120 -- venv312/bin/python -B validate.py`, rc=0. All asserts pass. Output: omit0 bounds 15, max dev 216.38; omit1 2, 27.65; omit2 0, 0.597; omit3 1, 1.517. These match cross.csv.
- Recomputed from CSVs with pandas:
  - longwidth/hold.csv (staged, SHA OK), omit=0: turn in [-1784.0, -1783.99998] for 51/51, i.e. at the lower bound (-1784 per noise.py:59). Headline verified. |held| ranges from 110.19 to 130.86 μs.
  - linear.csv: maximum_multiple 7.047–7.098 ("sevenfold" OK). n0 0.1409–0.1419 ("near 0.14" OK). max_projection_error min 124.53 (>120 OK).
  - noise.csv over 51 rows:
    - small_any 0.500–0.503 ("about half" OK); small_all = 0.
    - bounded_all 0.2534–0.2539 ("about a quarter" OK).
    - common_all = 0 ("never" OK). This is also a mathematical consequence: |sum n|/n_i is too small for a ±29 shift to exceed 29 on n2.
  - cross.csv: 132 rows (4 zero + 4x32). Zero-noise max |nonlinear| 1.9e-6 (<0.0001 OK). Omit-0 rows at bound (turn_margin<1e-4): 15/33 OK. Max difference 216.38 OK.

#### Checks done
SHA256 check, validate.py rerun, recomputation of every README number from the CSVs plus the staged longwidth/hold.csv, and a code read of noise.py's contrast, noise and cross sections.

#### Notes/caveats
- The linear/noise/cross CSVs cannot be regenerated here because earlierarc is not staged. The numbers are checked for internal consistency only, not reproduced.
- README:13 is garbled: "Each reports the fraction of individual predictions outside tolerance" presumably means the columns ending in `each`.
- The synthetic noise models are thought experiments. The README says so (README:7), so this is not overclaimed.
- Cross-check fits reuse the same constraints and satellite data. The README acknowledges this (README:9).

#### FATAL items
none

### jointflight


#### Question
When the early radio screen, fuel estimates (smooth/local, plus cubic curve/distance at 120 s), and water-contact routes are joined, do any primary terminal routes (313) or selected bank variants (36) remain feasible? How does this change with fuel-flow scaling (100/97/94%) and a radio tolerance of 29 vs 29.01 μs?

#### Headline
"None of the 313 primary routes or 36 deliberately selected turn variants passes the baseline fuel test." Under 6% lower flow and 29.01 μs, 146/286 (120 s) and 9/27 (240 s) pass both original fuel estimates. Nothing satisfies an 88.557 s hard deadline.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- `shasum -a 256 -c SHA256SUMS` in the copy: counts.csv OK.
- Ran `runlocked.py <copy>/jointflight 120 -- venv312/bin/python -B join.py ..`, rc=1. The stress test printed "2048 permuted accepted, 6144 modified rejected", which matches README:9. The run then failed with FileNotFoundError on ../pressureearly/radio.csv. Not staged: pressureearly, flowcurve, terminalfootprint, terminalpressure. Only pressurefuel is present. counts.csv was not regenerated.
- counts.csv checked against every README number:
  - flow=1: all n_sufficient = 0 for primary and selected, both tols, all methods. OK.
  - 0.94/29/both: 0 at 120 and 240. OK.
  - 0.94/29.01/both: 146/286 and 9/27. OK.
  - 0.94/29.01/all at 120: 146. "Same 146" follows because all ⊆ both.
  - 0.94/29 curve and distance: 140. OK.
  - image_blank = 0 for every primary row. OK.
  - selected 0.94/29.01/all: 36, with image_blank 16 and outside_ATSB 11. OK.
  - At 0.97, only smooth is nonzero (146, 9, 36). OK.
- Partial independent check from pressurefuel/cost.csv (staged, SHA OK), step=2, 32 rows:
  - All baseline smooth and local margins are negative (-564 to -2971), so the baseline "none" is confirmed for both original methods.
  - local97 is all negative, consistent with "only smooth at 3%".
  - local94 is positive only for R2 (and R1 at 360 s), so `both` admits only R2. This is consistent with 146 at 29.01, and with smooth/curve alone at 29 admitting 140 "from the other weather field" (R1).

#### Checks done
SHA check, partial rerun (stress test), recount of all README numbers from counts.csv, cross-check of fuel signs against pressurefuel/cost.csv, and a code read of join.py, including the independent relational join and assert logic.

#### Notes/caveats
- Radio-screen inputs (pressureearly), cubic estimates (flowcurve) and route/water-contact data (terminalfootprint, terminalpressure) are not staged. The 313/36/286/27 denominators, the 16/11 imagery/ATSB counts and the radio pass sets cannot be recomputed here. They are taken from counts.csv.
- `hard_deadline` is hard-coded to 0 (join.py:55). It is backed only by `assert min(time)>88.557` (join.py:26) on unstaged data, so "No model here survives ... 88.557 s" cannot be checked here.
- The 29 vs 29.01 μs knife-edge means the R2 first-reading residual is in (29, 29.01]. The README acknowledges this sensitivity ("changes with a few metres of altitude"), but that claim cannot be checked here.

#### FATAL items
none

### lightbend


#### Question
In the light-constrained joint fit of 51 states (17 endpoints x 3 weather fields), how does the worst hourly timing miss change if the assumed later course adjustment is moved from 20:15 to 21:45 UTC in 15-minute steps?

#### Headline
"Moving the assumed course adjustment from 21:00 to 21:30 cut the largest hourly timing miss from 48–60 μs to 31–33 μs." All 17 endpoints in all 3 weather fields fall in that narrow range, so geographic discrimination is weak.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- `shasum -a 256 -c SHA256SUMS`: epochs.csv OK.
- `run.py` NOT rerun: it imports ../lightjoin/both.py and needs earlierarc (via lightjoin), neither of which is staged. `check.py` NOT rerun: it reads ../lightjoin/fits.csv (missing). `figure.py` NOT rerun: it needs ../sumatra/light.csv (missing).
- Recomputed from epochs.csv: 357 rows, unique (site, wind, bend), 7 x 51, 17 sites x {ERA5, R1, R2}.
- tmax equals the recomputed max |t1941..t2241| exactly.

| bend s | UTC | tmax range | ≤58 | README |
|---|---|---|---|---|
| 4500 | 20:15 | 75.99–100.19 | 0 | 76–100, 0 |
| 5400 | 20:30 | 66.72–86.71 | 0 | 67–87, 0 |
| 6300 | 20:45 | 57.52–87.90 | 2 | 58–88, 2 |
| 7200 | 21:00 | 48.35–60.30 | 44 | 48–60, 44 |
| 8100 | 21:15 | 39.16–46.28 | 51 | 39–46, 51 |
| 9000 | 21:30 | 30.82–32.68 | 51 | 31–33, 51 |
| 9900 | 21:45 | 30.82–52.52 | 51 | 31–53, 51 |

All match.

- Other checks:
  - status = 0 for all 357 (no failed solves).
  - joined = 1 and pass_f = 1 for all.
  - pass_t = 0 for all, and no row has all four |t| ≤ 29 ("No trial met the 29 μs screen" OK).
  - check_light max 0.040 m and check_arrival max 0.041 m (<0.1 m OK).

#### Checks done
SHA check, full recount of the table and text claims from epochs.csv, and a code read of run.py, check.py and figure.py.

#### Notes/caveats
- It cannot be checked here that the 21:00 rows reproduce lightjoin/fits.csv exactly (check.py:7), because lightjoin is unstaged. The fitting code (lightjoin/both.py) is also absent, so the fits themselves cannot be audited.
- comparison.png was excluded from staging (_STAGING.txt:6), so the README image link is broken here.
- PLAN.md:3 says the 21:00 model missed by "48–61 μs". The data give 48.35–60.30, which the README correctly rounds to 48–60. The PLAN figure is a minor inconsistency.
- 21:30 is the best of seven tested epochs. This is model-dependence exploration, and the README says the later turn is an assumption.

#### FATAL items
none

### lightcall


#### Question
Requiring a continuous early track (speed and direction continuous, 214 s turn, constant or cubic profile), can the 18:28 records and the 18:39 call distinguish the proposed light position from 126 displaced alternatives that already passed the later timing screen?

#### Headline
"Six alternatives 10.2 to 13.8 km away fit all 51 readings from the call under both turn profiles and all four later flight models." The origin also passes, so the radio records alone cannot discriminate.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- `shasum -a 256 -c SHA256SUMS`: early.csv OK.
- `early.py` and `audit.py` NOT rerun: they need ../lightkin, ../lightwind and ../displaced/displaced.csv, none of which is staged. `figure.py` NOT rerun: it needs displaced.csv.
- Recomputed from early.csv:
  - Rows and keys: 1016 rows = 127 ids x 8 (4 models x 2 profiles), unique keys.
  - Pass flags: pass1 and pass2 recomputed from the speed bounds, |first|,|second| ≤ 29k and |freq1|,|freq2|,|call| ≤ 7k. 0 mismatches.
  - Origin: passes in all 8 runs (worst 0.872).
  - Alternatives passing in all 4 models:
    - k=1, first reading: constant 15, cubic 28, common 14 (README: 15, 28, 14 OK).
    - k=1, all call readings (allcall ≤ 7): common 6 (OK). Ids 85, 320, 401, 429, 642, 1545.
    - k=2: common 24 (first) and 22 (all call). These match README "24 and 22, respectively".
  - gap_m max 0.97245 m (README "0.973 m"; this rounds to 0.972, a trivial difference).
- The figure.py:23 assertion [1922, 112, 8, 6] is consistent with 2048 = 1922 + 126 and 126 = 112 + 14, 14 = 8 + 6.

#### Checks done
SHA check, recount of all pass counts and the overlap from early.csv, recomputation of pass flags, and a code read of early.py, audit.py and figure.py.

#### Notes/caveats
- The distance range 10.2–13.8 km needs displaced.csv (`r` column, audit.py:34), which is unstaged. It is uncheckable here.
- The count "51 readings" in the call is the length of L.fobs in the unstaged lightkin. It is uncheckable here.
- The injected-recovery numbers (0.00087 kt, 0.00047 s), the scrambled-longitude result and the 0.024 m finer-quadrature result are stdout-only and not in any staged file. They are uncheckable here.
- The README's "Doubling ... gives 24 and 22, respectively" is ambiguous. The values are the overlap counts (first reading / all call), not the constant/cubic counts (25 / 33 at k=2).
- Closure max is 0.972 m against a 1 m acceptance threshold, which is close to the limit.
- "Radio records alone cannot tell what produced the observed light" is somewhat broader than what is tested (positional discrimination at ≥10 km, with the inner 10 km excluded by design). It is acceptable as a hedged statement.
- alternatives.png was excluded from staging, so the README image is broken here.

#### FATAL items
none

### locationwidth


#### Question
If the selected 13102 terminal trajectory (275 deg heading, 217 kt, 34 s bank hold, 200 s post-signal) is held fixed in air-relative terms and only the endpoint is translated, how far can it move along/across the local timing arc and still pass the final radio screen (2 conventions x 3 wind fields)?

#### Headline
README.md:3 - every 1 km step over 80 km along the arc (bearings 48/228) passed; across it (138/318) +/-2 km passed (0.852, 0.875) and both +/-3 km failed (1.029, 1.056). Of 17 reference samples 15 pass; 11518, 12062 and comparison A fail (README.md:11).

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- width.py: NOT rerun - imports ../fastcheck (signals, glide, examples.csv, path_*.csv) and ../reach25 (R1/R2 NCEP text) via model.py:3-6,15,37-38; polar.py imports prior (not on path). None of fastcheck/reach25/flight13102 are staged. walk.cpp therefore not compiled.
- check.py: `<local> <local> <local> 120 -- <local> -B check.py` -> rc=0, asserts pass; prints 48 41 0.663578 / 138 3 0.851708 / 228 41 0.564243 / 318 3 0.875076. Matches README.
- chart.py: `<local> <local> <local> 120 -- <local> -B chart.py` -> width.png sha256 674ba275...9873, byte-identical to the hash of the excluded width.png recorded in _STAGING.txt.
- shasum -a 256 -c SHA256SUMS in copy: fixed.csv, spokes.csv, wind.npz, samples.csv all OK.

#### Checks done
Recomputed from spokes.csv (skip=1): centre 0.540797 (README 0.541); az 48 and 228 pass all 41 km each (81/81 points incl. centre), max 0.663578 / 0.564243 (README 0.664); az138 km1..4 = 0.6747, 0.8517, 1.0288, 1.2059; az318 = 0.6940, 0.8751, 1.0561, 1.2371 -> matches 0.852/0.875 and 1.029/1.056. fixed.csv skip=1: 18 targets, failures exactly {11518 1.4606, 12062 1.7364, A 1.6785} -> 15/17 samples pass. skip=8 vs skip=1 classification agrees for every spoke point and every fixed target (README.md:15 claim verified). Other compass spokes: 0/180/270 last pass 3 km, 90 last pass 4 km, 135/315 last pass 2 km, 45/225 pass to 40 km - consistent with README description. Chart annotation "5 of 11 pass" correct.

#### Notes/caveats
- Result CSVs cannot be regenerated here; the trajectory template, bearing (138 deg "rounded", README.md:7), and the "match that test byte for byte" statement (README.md:15) rely on unstaged ../fastcheck, ../reach25, ../flight13102. Numbers in text were verified against the staged CSVs only (SHA256SUMS are author-produced, so they establish integrity, not provenance).
- The 4,096-sample controls in width.py:lab() were not executed.
- "This says how much precision we can extract from one set of radio measurements" (README.md:3) is within a fixed air-relative template; README.md:9,11 do qualify it (small margins, post-selected, no probability). Across-arc pass/fail margins are small (0.85-1.06).
- Along-arc outer limit is unknown beyond 40 km (stated).

#### FATAL items
none

### longwidth


#### Question
For 17 endpoints (5 km apart on locationwidth's 48 deg line) x 3 winds, can an earlier cruise track from the 18:28 state reach the required 00:10:59.928 state and fit the hourly timing/frequency observations, and does the best route model predict a held-out hourly timing?

#### Headline
README.md:3 - 29 of 51 trials pass under course+speed adjustment (0/51 fixed, 0/51 course-only); in leave-one-out, no omitted timing was predicted within 29 us (misses 54-135 us).

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- testtrack.py: NOT rerun - needs ../earlierarc (earlier.py, verify.py; testtrack.py:7-11), not staged (also fastcheck/reach25 via locationwidth/model.py).
- inspect_tracks.py: `<local> <local> <local> 120 -- <local> -B inspect_tracks.py > /tmp/gB_lw_summary.txt`; diff against summary.txt: byte-identical; all asserts passed ("Verified end-to-end").
- shasum -a 256 -c SHA256SUMS: states.csv, fit.csv, hold.csv OK.

#### Checks done
From fit.csv: tmax ranges fixed 202.555-287.349 (0 pass), bend 43.586-75.160 (0), bend_speed 24.541-31.756 (29 pass; 22 exceed 29 us) - matches table README.md:9-11. Passing set = all 17 ERA5 + R1/R2 sites +15..+40 (README.md:13). All 29 passes have max2314 > 7 Hz (min 7.345) -> "requiring every reading removes all 29" holds. hold.csv: |held| by omission 110.19-130.86, 102.67-134.63, 53.54-69.34, 56.60-75.52 (README.md:17 values correct); only check_m >= 0.1 is site -10 ERA5 omit 2 (21:41) at 0.1348 m (matches "0.135 m"). Max check_m over 153 fits = 0.00993 m (<1 cm). states.csv 51 unique, all score < 1.

#### Notes/caveats
- Fits themselves can't be regenerated (earlierarc unstaged); verification is of internal consistency of result files and the README's summary of them.
- "Five route parameters ... three adjustable directions remain" (README.md:19) is a model-structure statement not checkable here.
- In every hold row the held-out residual equals tmax, i.e. the omitted epoch is always the worst; the leave-one-out shows sensitivity, not an independent test (README acknowledges observations were used in development).
- Wording otherwise appropriately hedged ("do not exclude geographic locations").

#### FATAL items
none

### nearpoint


#### Question
Within the inner 10 km disk around the reported light-sighting coordinate (omitted from the earlier lightcall comparison), how many of 2,048 uniform random points pass the same later-timing, early-observation and full first-call radio screens?

#### Headline
README.md:3 - 1,013 of 2,048 alternatives passed the full screen; the model accepts the centre and many other points, so it cannot identify the source.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- inner.py / check.py: NOT rerun - import ../displaced (move.py, displaced.csv) and light.py (inner.py:4-6, split.py:2), not staged; check.py also needs late.csv, which was excluded (>500 KB, _STAGING.txt).
- shasum -a 256 -c SHA256SUMS: early.csv OK, screen.csv OK, late.csv FAILED (missing - excluded from staging).

#### Checks done
From screen.csv (2048 rows, max km 9.998): bins 0-2/2-4/4-6/6-8/8-10 = tested 85/261/395/555/752; later 84/190/262/250/228; early 84/190/262/250/228; full 84/190/262/250/227 - exactly matches README.md:9-13; totals later 1014, full 1013. early.csv: 8120 rows = 1015 ids (1014 later-passers + centre) x 8 (4 models x 2 smooth); set of ids equals screen later=1; per-id all(pass1) and all(pass1 & allcall<=7) reproduce screen early/full with 0 mismatches (only id 1227 drops at full). Max gap_m 0.02503 (< 0.026 claim README.md:17). Centre rows all pass1=1, allcall ~5.1 Hz.

#### Notes/caveats
- The "later timings" column (58 us screen) depends on late.csv, which is not present; it is cross-consistent with early.csv but the delay values themselves cannot be checked.
- Counterfactual-route worst misses 82.67 and 82.61 us (README.md:15), "no later timing decision changed between 120 and 480 steps" and "every early decision agreed, including the previous outer experiment" (README.md:17) come from late.csv / ../displaced and are uncheckable here.
- Centre advantage acknowledged; wording ("cannot identify the source") does not overclaim.

#### FATAL items
none (headline and table verified from present files; secondary statements in README.md:15,17 uncheckable)

### polar_se


#### Question
Can a clean-drag polar interpolated between two published B772 curves (OpenAP/Sun et al. 0.034+0.051 CL^2 and 0.024+0.047 CL^2; fraction 0 to 1), plus smooth control adjustments, make the previously modeled post-power-loss descent hit the preselected "SE" point at 501 s while passing speed, load, CL and BTO/BFO screens? And does the fit survive a second reanalysis (R2) with the controls frozen?

#### Headline
README.md:3: "Three tuned examples reach the same preselected SE point within half a metre at 501 seconds and pass the model screens. Replaying them with a second wind reconstruction moves the endpoints 221–223 metres from SE." Framed as counterexamples (tuned to a target that was known in advance), not as evidence for the location.

#### Verdict
PASS-WITH-NOTES. Every number in the README matches the result files present (polar.csv, extended.csv, sweep.csv, fits.json, extended.json, result.csv, times.csv). result.csv is consistent with times.csv, and regress.py passes on a rerun. But none of the trajectory results could be regenerated here. fit.py, extend.py and sweep.py load the excluded steeptime2.npz (family.py:16-17). evaluate.py needs `gsw`, which is not installed in venv312 (and there is no network). So the claims are checked for internal consistency only, not reproduced.

#### Numbers rerun
Workdir: mh370_w3b_refwork/groupC/mh370_w3b/polar_se (a full-tree copy). All runs went through runlocked.py with 120 s.
- `regress.py` (`.../venv312/bin/python tools/runlocked.py <wd> 120 -- .../venv312/bin/python -B regress.py`): rc=0, printed "All event and sensitivity regressions passed". It reads the existing CSVs and does not regenerate them.
- `controls.py` (duct ray-speed gates): rc=0. Worst speed error was 6.8e-13 to 9.1e-13. Recovered 1024/1024 for each of the three seeds. Scrambled matches were 9, 4 and 3, all within the ≤20 assertion.
- `tests.py` (dynamics gates plus 4,096 synthetic weather evaluations): rc=0. Printed "gates 4096 1.58e-09 1.1e-13 1 0" and "weather gates 4096 1.1e-13 1.3e-15 0".
- Drag-inversion gate from fit.checks(), run as a standalone snippet of the same code with seed 415: max error 2.0e-15 and 1 scrambled match. This matches README:18 "one scrambled match".
- `fit.py`, and `fit.checks()` via import (rapid.cpp compiled with clang++ -O2 into a separate lib dir): FAILED with FileNotFoundError 'steeptime2.npz'. extend.py and sweep.py import the same chain, so they were not rerun (blocked by the excluded input).
- `evaluate.py`: FAILED with ModuleNotFoundError: gsw (clock.py:1). Not rerun.
- fetch.py was not run (it uses the network).
- After all runs, `diff -rq` between the original and the copy showed no differences, because the runs that ran wrote no outputs.
- SHA256SUMS: none is shipped for polar_se, so file integrity cannot be checked. _STAGING.txt lists hashes only for the two excluded npz files.

#### Checks done (recomputed from result files)
- Headline, R1 free cases (extended.csv): miss 0.408 / 0.372 / 0.386 m with the air integrator and 0.362 / 0.353 / 0.372 m with the ground integrator. All are under 0.5 m. passes=True, burst=pass and flight_pass=1, and fit_both=1 for exactly these three rows (result.csv).
- R2 replay: miss 222.78 / 221.16 / 223.21 m, which matches "221–223 m". dt is −0.259 / −0.273 / −0.273 s, which matches "0.26–0.27 s" at README:11. R2 rows still have passes=True and burst=pass, which matches "still passes the signal and mechanical checks".
- Fractions in extended.json: 0.63811, 0.65086 and 0.66141, which matches "0.6381–0.6614". Clock |dt| is at most 0.00063 s, so "under 0.001 s" holds.
- Peak CAS is 329.500 kt against the 330 cut, and maxload is 1.985–1.998 against the 2.0 cut. Both are disclosed (README:10).
- Initial 'solve' fit (fits.json mix 0.65288, polar.csv): miss 0.42 m (air) / 0.38 m (ground), CAS 348.743 kt, maxload 2.0191, bfo8 −30.126 Hz. All match README:9.
- 0.0fixed: miss 7755 m with along_m −7755, i.e. short. This matches "fell short by 7.76 km". 1.0fixed: status "Iteration limit reached" and CAS 331.5 > 330. Matches.
- sweep.csv: mix+0.01 (0.6481) gives miss 48.18 m and passes=False (CAS 330.20). mix−0.01 gives miss 48.09 m and passes=True, but dt=+0.99 s. Fixed curves give dt +61.5 s (frac 0) and −63.1 s (frac 1), so "over a minute" holds.
- Ocean timing: matches=20 for all six free-mode rows. Primary residual is +0.672 s (R1) and +0.286 to +0.294 s (R2), matching README:12. For all 22 rows, min/max/matches/ocean/max_difference in result.csv agree with times.csv (880 rows) to within 1e-5.
- Code: the drag interpolation in rapid.cpp:38 and verify.py:131 matches the stated coefficients. Mass 174369 and S=427.8 are in dynam.py:12-13. The screens are casmax<330, mach<.85, load<2, CL<1.2, minload>.1 and |BTO|<63/43, |BFO|<13 (combine.py:16-26).

#### Notes/caveats
1. Not reproducible from this package. The trajectory outputs depend on steeptime2.npz, which was excluded (family.py:17). challenge.py also loops over steep2.npz. The upstream inputs weather_control and closed_clock are siblings that were not staged, and timing.csv/fields.npz are local copies of their outputs. The README:16 statement "repeated all runs in a clean local clone … byte for byte" cannot be verified here.
2. "within half a metre" holds for both integrators. However, README:10 "0.37–0.41 m" is the air-integrator range; the ground integrator gives 0.35–0.37 m.
3. The fits sit on the constraint boundaries (CAS 329.50 against a 330 cut, load up to 1.998 against 2.0), so "pass the screens" is by optimizer construction. This is disclosed.
4. "Subtracting 0.01 yields a similar miss": the miss is similar (48 m), but that case still passes the flight screens. It fails only the 0.01 s timing cut (dt ≈ +1 s). The wording is acceptable but slightly loose.
5. The ocean-timing claim was not independently recomputed because gsw is missing. It is only checked as consistent with times.csv.
6. The wording is otherwise suitably hedged ("counterexamples", "finite search cannot exclude other valid solutions", "no independent empirical support").

#### FATAL items
none (but note that nothing beyond the gate tests could be regenerated: steeptime2.npz is excluded and gsw is unavailable)

### poweredjoin


#### Question
Can a modeled single-engine segment (60 s), followed by 120 s unpowered descent on a prescribed angle grid, connect to both final satellite messages (timing + Doppler) while passing flight screens?

#### Headline
README.md:3 - yes, in this model: 39 trajectories (12 s transition) pass at half the radio tolerances, spanning 9.41-11.15 km at the first message and 9.02-10.77 km 8 s later.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- join.py / adaptive.py (run.sh): NOT rerun - need ../fuelanchor, ../terminalpressure, ../singlefuel, ../finalheight (descent.py:4, join.py:2,5, adaptive.py:6), none staged.
- shasum -a 256 -c SHA256SUMS: stats.csv, loss.csv, cases.csv, verified.csv OK.

#### Checks done
stats.csv summed over the 2 states: tau12 n 7816, all screens 255, tight 39, -10Hz 249, +10Hz 259; tau6 260/33/246/256; tau24 241/49/241/250 - exactly README.md:13-15. cases.csv row counts per tau 255/260/241 and ratio<=0.5 counts 39/33/49 agree. kin == timing in all 6 stats rows -> "both timing conventions accepted every trajectory that passed the flight screens" holds. verified.csv: 73 rows, all passed=1, max err_m 0.00715 (<0.008); primary (tau 12, tight 1) = 39 and the same (id,i) set as cases ratio<=0.5; h0 9412.4-11150.8 m, h1 9016.6-10765.1 m (matches 9.41-11.15 / 9.02-10.77 km). loss.csv: h 11444.56/11444.53 m, up -10.304 m/s (README.md:9 "11,445 m, 10.30 m/s").

#### Notes/caveats
- README.md:5 claims (six singlefuel cases reduce to two states, none passed 150 kg limit, R1 weather, 180 s) rest on ../singlefuel/tests.csv and are uncheckable here; only the two resulting states in loss.csv are visible.
- Sign mapping of the -10/+10 Hz columns depends on terminalpressure screen.scores (unstaged).
- "This demonstrates the limits of using the messages alone to infer altitude" (README.md:3) is fair as a model-conditional existence result on a deliberately chosen descent grid; counts are not probabilities (stated).
- Hermite/Doppler synthetic controls not executed.

#### FATAL items
none

### powerwater


#### Question
Take the 39 "primary tight" states from poweredjoin (one minute on one engine, then two minutes unpowered, R1 weather) at the second final burst. Continue each with five prescribed post-burst control modes. Where do the trajectories reach the water? Do they pass the flight limits and stay airborne past the missed 00:21:06 call? How far apart are the left and right turn variants? Do the water contacts, and the area within 1 km of each, lie on visible Deep Tow / survey display coverage?

#### Headline
README.md:3: "The same last aircraft state allowed modeled water contacts 138–168 km apart, depending on the direction of a later turn. All 105 contacts passing the flight limits fall on visible Deep Tow imagery. All 136 comparison points within or at 1 km of each also have visible imagery." The README also says a visible pixel does not certify inspection.

#### Verdict
PASS-WITH-NOTES. All headline and body counts and ranges recompute exactly from flight.csv, mapped.csv, starts.csv and verified.csv, and SHA256SUMS verifies. The simulation itself, the synthetic-join tests, the coverage masks and the tighter-integrator check cannot be rerun: ocean.py imports `spatial` and `overlay` from ../terminalfootprint, which was not staged. The comparison with terminalfootprint ("117–184 km") is uncheckable.

#### Numbers rerun
- `verify.py` (`runlocked.py <copy>/powerwater 120 -- env MH_ROOT=<copy root> .../venv312/bin/python -B verify.py`): rc=1, ModuleNotFoundError 'spatial' (from terminalfootprint, not staged). ocean.py has the same dependency, so not rerun.
- `shasum -a 256 -c SHA256SUMS` in the copy: all 7 files OK (ocean.py, verify.py, flight.csv, mapped.csv, starts.csv, verified.csv, replay.sh).
- replay.sh step `cmp verified.csv ../poweredjoin/verified.csv`: identical. poweredjoin's own SHA256SUMS also verifies.
- No files changed in the copy (`diff -rq` was empty).

#### Checks done (recomputed with venv312 + pyproj)
- Starts: the verified.csv filter (tau=12, tight=1, passed=1) gives 39 rows (21 tas, 18 mach). starts.csv has 39 rows, and source ids and h1 match row for row.
- flight.csv: 195 rows = 39 × 5 modes. recover, left and right each passed 35 times; steep and shallow passed 0. The pass set is the same 35 states for all three modes. The 4 failing states are i = 18, 19, 20 and 38. This matches README:9.
- Max energy err = 0.01552 m, which matches "0.016 m" (README:15).
- mapped.csv: 105 rows, all passed=1. Time is 477.34–576.47 s, matching "477–576 s". All |height| < 1e-12, i.e. at sea level.
- Left/right pair distances (WGS84 geodesic): 35 pairs, 137.99–167.93 km, matching "138–168 km".
- Coverage flags: display, dt and dt_vector are 1 for all 105 rows, as is atsb. display_1km, dt_vector_1km and atsb_1km are all 136 (= 72 circle + 64 interior), matching "all 136". oi18, oi25, auv, ph and dhj are 0 for all rows.
- Airborne at 00:21:06: the minimum time is 477 s, against the 89 s threshold asserted in verify.py (00:21:06 minus the second burst). The claim holds with a wide margin.
- Tighter integrator: a[::11] over 195 rows gives 18 cases, which matches "18 checked". The 0.022 m figure cannot be recomputed.

#### Notes/caveats
1. The generating simulation (terminalfootprint/spatial.py), the coverage overlay (terminalfootprint/overlay.py and its mask rasters), the 4,096 synthetic-join tests and the tighter-integrator 0.022 m check all depend on an unstaged sibling. The result files are internally consistent, but the physics and mask lookups are unverified here.
2. "The same last aircraft state allowed … 138–168 km apart": this is a per-state left/right separation, and the 138–168 km range spans 35 different states. No single state spans that range. The wording is slightly compressed but not wrong.
3. The "117–184 km" figure for the earlier experiment (README:11) is uncheckable because terminalfootprint/mapped.csv is absent.
4. The "Deep Tow imagery" coverage claim rests on display/dt flags computed by unstaged code. The README itself states that coverage does not equal inspection.
5. The wording is otherwise well hedged ("conditional examples, not a probability map", no claim about control or survey effort).

#### FATAL items
none

### pressurefuel


#### Question
Use the eight pressureheight tracks crossing 37.75°S: R1/R2 weather × tas/mach × two turn shapes, with flight at constant pressure level FL380 (206 hPa). Integrate fuel backward from four assumed ends of powered cruise (00:13:29–00:19:29) with a smooth fuel-flow fit and with a local-interpolation fuel model. How large are the deficits? How much do the two models disagree? What do 3% and 6% fuel-flow reductions admit?

#### Headline
README.md:3: "At FL380, the two fuel models disagree by 901–1,170 kg on the same track." It also gives a deficit table by cutoff (README:5-10) and says the 3%/6% stress results and the early timing screen are knife-edge. It concludes "no basis for identifying an aircraft or excluding a crossing".

#### Verdict
PASS-WITH-NOTES. Every number from cost.csv recomputes exactly: the table, the 901–1,170 kg range, the 3%/6% admissions, the step sensitivity under 0.17 kg and the 0.0017 m/s maximum speed error. verify.py's cost.csv section runs and agrees. However, cost.csv cannot be regenerated: runpf.py imports southfuel, pressureheight and pressureearly, none of which was staged. The early-timing claim (rejection by less than 0.005 μs; 29 → 29.01 μs admits the R2 cases) depends on pressureearly/radio.csv, which is absent, so it is uncheckable.

#### Numbers rerun
- `verify.py` (`runlocked.py <copy>/pressurefuel 120 -- env MH_ROOT=<copy root> .../venv312/bin/python -B verify.py`): the cost.csv part ran and printed dv 6.0e-14, gap 0.0025, verr 0.001693, up 0.0564. Per-cutoff admission counts [94, 97, 100, 103]: 360 smooth [8 4 0 0] / local [8 0 0 0]; 240 smooth [8 4 0 0] / local [4 0 0 0]; 120 smooth [8 4 0 0] / local [4 0 0 0]; 0 smooth [8 0 0 0] / local [4 0 0 0]. Per-case discrepancy at 120 s was 901.06–1170.05 kg. All assertions up to that point passed. The script then stopped with FileNotFoundError ../pressureearly/radio.csv, which was not staged.
- `runpf.py`: not rerun (imports `check`, `local`, `fit` and `run` from unstaged southfuel/pressureheight/pressureearly).
- `shasum -a 256 -c SHA256SUMS`: cost.csv OK. This is the only file covered; code files are not hashed.
- No files changed in the copy.

#### Checks done (recomputed from cost.csv)
- 64 rows = 8 tracks × 2 steps × 4 cutoffs. Margins are negative for deficits.
- Step = 2 s deficit ranges (−margin), smooth / local:
  - before 360 (00:13:29): 564.4–1153.0 / 1447.5–2293.5. Table: 564–1,153 / 1,448–2,293. Matches.
  - before 240 (00:15:29): 776.1–1368.8 / 1671.5–2519.3. Matches.
  - before 120 (00:17:29): 986.6–1584.7 / 1895.8–2745.4. Matches.
  - before 0 (00:19:29): 1195.5–1800.4 / 2119.5–2971.0. Matches.
- smooth − local: 901.1–1170.1 kg at 00:17:29, but 876.3–1142.9, 888.6–1156.4 and 913.4–1183.6 kg at the other cutoffs.
- At 00:17:29: 97% admits the four R2 (smooth) and none under local; 94% admits all eight (smooth) and the four R2 under local. This matches README:12. Nominal is negative for all rows (asserted).
- Step 10 vs 2: max |Δmargin| = 0.165 kg, which matches "< 0.17 kg". verr max = 0.001693 m/s, which matches "0.0017 m/s".

#### Notes/caveats
1. The headline "901–1,170 kg" is the model disagreement at the 00:17:29 cutoff only, which README:3 does not say. Across all four cutoffs the disagreement is 876–1,184 kg. This is a minor precision or wording issue.
2. cost.csv cannot be regenerated here, because the fuel-model code, track inputs and controls live in unstaged siblings (southfuel, pressureheight, pressureearly). The following are all uncheckable from this package: the "4,096 synthetic … cases" controls, the 58 μs timing screen, the "smooth fit underestimates by up to 5.75%" figure (fuelrange), the 33,524 kg start fuel and the comparison with the geometric-height calculation ("concealed how much …").
3. The early-timing claim (README:12: R1 kept, R2 rejected by < 0.005 μs, admitted at 29.01) is asserted in verify.py:26-28. That assertion only checks counts and could not run because radio.csv is missing.
4. The wording is otherwise appropriately hedged (stresses "with no probability attached", "no basis for … excluding a crossing").

#### FATAL items
none

### radioweight


#### Question
Do seven selected BFO (frequency) readings separate the 17 candidate endpoints along an 80 km stretch of the 7th arc (-40..+40 km), under 7 Hz Gaussian errors with one shared bias that is integrated out (N(0, 25 Hz) prior)?

#### Headline
README.md:3: "The largest frequency likelihood was only 1.20 times the smallest across 17 positions in each wind field" (primary family: timing-only worst-error routes). The sensitivity table (README.md:13-18) and the alternative families (README.md:20: least squares 1.203-1.208, joint 1.209-1.248) back this up.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- `score.py` NOT rerun: it imports `../twocalls` (compare.py, calls.csv), `../earlierarc` (earlier.py) and reads `../allchannels/common.csv`. None of these were staged in mh370_w3b. `longwidth/` and `uniformfit/` are present.
- `validate.py` rerun in the copy: `runlocked.py <copy>/radioweight 120 -- venv312/bin/python -B validate.py` gave rc=0. Its asserts pass: 153 rows, worst |err| < 7 (max 5.98), 36 summary rows, timings/seven ratio in (1.196, 1.201). The `../cbias/results.csv` branch could not run because cbias was not staged.
- `shasum -a 256 -c SHA256SUMS`: cost.csv OK, summary.csv OK.
- I recomputed summary.csv from cost.csv. Within each family×weather group, ratio = exp(max cost - min cost). All 36 values reproduce summary.csv. Timings/seven: ERA5 1.1965, R1 1.2006, R2 1.2006. Fixed bias: 1.2295/1.2348/1.2346. Means: 1.2096/1.2137/1.2136. No calls: 1.0953/1.0965/1.0969. bend_speed/seven: 1.2031-1.2078. joint/seven: 1.2095-1.2477. These match README table and text after rounding.
- In all 36 groups the maximum cost (lowest likelihood) is at site -40 and the minimum at +40. So "the ends give the extremes" holds, and plus_vs_minus equals ratio. That ratio is above 1 and favors +40, which matches "ratios above one favor [the positive] end".
- In cost.csv, `seven` and `quad` are identical in every row (max diff 0.0), which is consistent with the 1e-9 agreement claim.

#### Checks done
- I read the code. scalar() is the closed form for marginalizing a shared Gaussian bias (score.py:7-10). matrix() factorizes the 49I+625 covariance. quad integrates over b. controls() runs 4096 planted shared offsets with k=5 and k=7, scrambled permutations and pattern shifts. All of this matches the README description.
- 17 sites × 3 weathers × 3 families = 153 rows, as stated.
- The fixed-bias row uses tau=0, i.e. the bias is fixed at the tarmac-calibration-centered residual offset. That is consistent with the label.

#### Notes/caveats
1. cost.csv cannot be regenerated here. The residuals depend on unstaged twocalls/earlierarc/allchannels: the observed BFO values, the satellite model and the 00:11 terminal check. The headline ratios are verified only as arithmetic on the hash-matched cost.csv.
2. README.md:26: "A separate reconstruction using a different frequency calculation agrees to within 0.000001 in cost" depends on `../cbias/results.csv`, which is not staged. Uncheckable here.
3. The orientation claim ("positive end is northeast") cannot be checked from staged files.
4. Ratios are conditional on post-selected routes that already used the satellite data. The README says this itself (README.md:7, 20-22). The wording "little reason to focus a search on one end" is an interpretation of the ~1.2 likelihood ratio. It is not overclaimed.
5. The README links ../preflight and ../cbias, which are absent from this bundle.

#### FATAL items
none

### referee13102


#### Question
Is the frozen 200-second, 217-kt still-air descent example anchored at sample 13102 (34.950723S 92.406581E) physically self-consistent when replayed through ERA5/R1/R2 wind shear? If airspeed is freed, where does it reach the sea, and does it still pass the radio checks?

#### Headline
README.md:3: "The frozen air trajectory needs extra forces in the reconstructed shear. Releasing the speed constraint leaves nearby sea crossings and passing radio fits, with a large bank-control caveat." The table (README.md:9-14) gives the numbers: between-burst mean imbalance of 24-29 kN in the reanalyses vs 0.0014 kN in still air, sea crossings 49-478 m from 13102, and radio scores 0.58-0.73 (<1 passes).

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
The study is self-contained: replay uses the frozen locked.npz, which is hash-checked.
- `runlocked.py <copy>/referee13102 120 -- venv312/bin/python -B test.py` gave rc=0 in 0.4 s ("4096 planted signed balances, zero controls and wind fixtures passed").
- `runlocked.py <copy>/referee13102 120 -- venv312/bin/python -B integrate.py` gave rc=0 in 3.0 s. Its output: glide injections, midpoint identities and Doppler derivative checks passed.
- After the rerun, `shasum -a 256 -c results.sha256` gave locked.npz, budget.csv and dynamic.csv all OK. `cmp` against the originals: budget.csv and dynamic.csv are BYTE-IDENTICAL.
- README numbers checked against the CSVs:
  - Table, mean abs kN (budget.csv, 0..8.027, stride 1): 0.001427/24.071961/25.887176/28.798224. OK.
  - sea_s (dynamic.csv, start -120, stride 1): 199.99719/200.43488/207.44156/210.00792. OK.
  - sea_m: 0.189/48.69/382.53/477.64. OK.
  - score: 0.58136/0.60546/0.71142/0.73248. OK.
  - sec_rate: 4.692/29.830/4.696/5.176. OK.
  - Peak still 0.016267 and ERA5 31.953107 kN. OK.
  - mean_abs_cd ERA5 0.007375 ("about 0.0074"). OK. Powered segment 193.11 kN. OK.
  - Blur widths 23.28/17.59. OK. Raw rate 53.5 (stride 4) vs 329.6 (stride 1). OK. One-second rate 27.59 vs 29.83. OK. Start at 6.99 s. OK.
  - dv2 -1.25/-2.79/-3.04 kt. OK. dsink2 -70/-155/-170. OK. final_h 1.05/17.56/23.29 m. OK. Horizontal 59/222/334 m. OK.
  - Stride 1 vs stride 4 crossing-distance change: 0.08, 2.75 and 2.75 m (<3 m). OK.
  - max_n 1.90535 ("1.905 g"). OK.

#### Checks done
- Every staged numeric claim in README.md was cross-checked as listed above.
- The radio score uses the same selection data as the original witness. The README discloses this (README.md:16).

#### Notes/caveats
1. Minor numeric mismatch: README.md:22 says "CL reaches at most 1.089". dynamic.csv max_cl has a maximum of 1.08818 (R2, stride 4, -120), and 1.08803 at stride 1. Both round to 1.088. Immaterial.
2. README cites only the ERA5 peak imbalance (31.95 kN). R1 and R2 peaks are larger (39.81 and 42.46 kN, budget.csv rows 0..8.027). This is not misleading, just incomplete.
3. locked.npz is the frozen input. Regenerating it (extract.py) needs the unstaged flight13102 package and reach25 wind files (anchors.txt). The input provenance is therefore hash-referenced but not verifiable here.
4. "passing radio fits" means score < 1 under the reused conventions. The bank-rate statistic depends on the step size (54 to 330 deg/s raw), which the README flags. The crossings are conditional on the 13102 anchor. The README limits its claims appropriately and makes no wreckage inference.

#### FATAL items
none

### singleradio


#### Question
Can a descent caused by an early first-engine failure escape detection in the 00:10:59.928 BFO/BTO? Specifically, if the descent ended before the measurement, how large is the residual frequency signature? Separately, how do coupled single-engine states fare against the radio tolerances and a thrust/fuel check?

#### Headline
README.md:3: "A descent that has already ended can leave very little frequency signature." Illustrative case: a 9,000 ft/300 s descent gives -28.87 Hz if the first failure was 600 s before the last, vs +3.19 Hz if it was 900 s before. Both are within the 58 us timing check. Sensitivity is about 3.51 Hz per m/s of sink. In the mechanical/fuel join, none of 1,920 variants passes with at most 150 kg fuel deduction. At 250 kg, 6 nominal and 18 other-law matches pass, all with a 60 s duration.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- check.py, match.py and braking.py were NOT rerun. They `chdir('../joint_ref')` and import its radio module and residuals.csv, and run.sh also `cmp`s against `../singlefuel/`. Neither folder was staged.
- `runlocked.py <copy>/singleradio 120 -- sh -c "venv312/bin/python -B compare.py > /tmp/groupD_compared.txt"` gave rc=0. Output is BYTE-IDENTICAL to compared.txt.
- `shasum -a 256 -c SHA256SUMS`: all 16 entries OK.
- Recomputed from staged result files:
  - examples.csv R1_tas,300 s,0 kt,linear: lead 600 gives -28.8721 Hz with delay -10.54 us. Lead 900 gives 3.185 Hz with delay -7.06 us. Both are within 58 us. Matches README.md:3.
  - result.txt: R1_tas 3.5053 Hz/(m/s), i.e. "3.51". OK.
  - Table (README.md:9-14) recomputed from joint.csv + states.csv as (n, within 58 us, also 7 Hz, also 14 Hz):
    - 600/orig: 20, 20, 4, 8
    - 600/slow: 20, 20, 4, 8
    - 900/orig: 20, 20, 16, 20
    - 900/slow: 20, 6, 6, 6
    - 60 s and 300 s: all 20/20/20/20 (controls)
    These exactly match the table and matched.txt.
  - Fuel join (tests.csv + joint.csv + braked.csv) gives 12 nominal and 48 other passes, all from braking (B-) states with durations 60 or 300 s. Both durations are less than 389.488 s, so the first failure falls after 00:11. OK.
  - Cap 150: 0. Cap 250: 6 nominal (2 ids: B-R1_mach-60-10-1, B-R1_tas-60-10-1) and 18 other (6 ids), all sec=60. OK.
  - Minimum deductions are 222.42 and 203.08 kg. OK.

#### Checks done
- Code review of check.py. dt = 19049.416 - 18659.928 = 389.488 s, which matches the stated last failure at 00:17:29.416. The descent elapsed time e = max(L - dt, 0) is consistent with the README's "seconds before the last". There is an analytic vs phase-difference agreement assert (<1e-4 Hz) and planted-rate recovery.
- The row counts in the README (160 states, 320 cases, 1,920 variants) are consistent with the files.

#### Notes/caveats
1. The radio residuals (joint.csv, braked.csv, examples.csv, intervals.csv) cannot be regenerated without ../joint_ref, and tests.csv/states.csv cannot be checked against ../singlefuel. The headline values are verified only as internally consistent, hash-matched outputs.
2. 3.185 is shown as "+3.19". Rounding the 4-decimal value, 3.18 is equally defensible. Trivial.
3. The headline example holds the horizontal track fixed and assumes level flight after the descent. The README states this (README.md:3), so it is an illustration, not a general result. The phrase "can leave very little" is appropriately hedged.
4. The 250 kg allowance was chosen after inspecting the results, which the README discloses (README.md:30). All passing fuel cases are 60 s durations from two flight profiles and are repeated scenarios, as the README notes.

#### FATAL items
none

### sky370


#### Question
At the missed connection time (00:21:06 UTC), could Earth curvature or the aircraft's own wing plane have blocked line of sight to the satellite along the 313 modeled controlled post-burst continuations?

#### Headline
README.md:3-5: in all 313 continuations at 00:21:06, satellite elevation was 38.72-38.85°, clearance above the wing plane was at least 33.70°, and the heading-independent bound with a 100 km satellite displacement was at least 12.98°. "Earth curvature does not explain the missed connection in these examples."

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- sky.py NOT rerun. It imports `spatial` from `../terminalfootprint` and reads `../terminalfootprint/starts.csv` and `mapped.csv`; the satellite state comes from earlierarc. None of these were staged, and even controls() cannot run because the import fails at module level.
- `shasum -a 256 -c SHA256SUMS`: clearance.csv OK.
- Recomputed from clearance.csv: 2817 rows = 313 routes × 3 times × 3 pitch offsets. 313 distinct (i, mode) pairs.
  - t = 88.557 s (00:19:37.443 + 88.557 = 00:21:06.000): elevation 38.7194-38.8534 (matches 38.72-38.85). Clearance min 33.7052 (README "33.70"). Worst min 12.9880 (README "12.98").
  - t = 68.557: elevation 38.763-38.847, clearance min 24.99, worst min 13.03.
  - t = 108.557: elevation 38.680-38.875, clearance min 33.89, worst min 23.52.
  - So the bounds stay well above zero at ±20 s, and "same qualitative conclusion" holds.
- Independent rough sanity check (my own spherical calculation): a GEO satellite at 64.5E, 0-1.6N seen from 88.8E, 37.8S at 8.5 km gives an elevation of 37.7-39.3°. The 100 km stress angular radius is about 0.15°. This is consistent with the file.

#### Checks done
- Code review of sky.py. The `worst` bound = elevation - wing-plane tilt (acos n_z) - asin(1e5/rho). That is heading-independent, as claimed. There are asserts that body clearance >= worst bound and that the ellipsoidal and spherical elevations agree to within 0.002 rad. Controls cover 4096 random rotations against SciPy, a mispairing test and a limb-intersection test.

#### Notes/caveats
1. Regeneration is not possible from staged files (terminalfootprint and earlierarc are missing). The conclusion rests on the hash-matched clearance.csv plus the independent rough elevation check.
2. The README truncates rather than rounds: 33.7052 is given as "33.70" (rounds to 33.71) and 12.9880 as "12.98" (rounds to 12.99). This is conservative and immaterial.
3. Results are conditional on the assumed bank and pitch (air-path angle + 0/5/10°) and no sideslip, and the satellite is frozen at its 00:20 state. The README discloses all of these. "Allowing any heading" is accurate, but other attitudes are not covered, and the README says "a different attitude ... remain[s] possible". The negative claim is scoped to "these examples", so it does not overclaim.

#### FATAL items
none

### test_audit


#### Question
Does an independent forward RK4 replay (own weather interpolation, satellite model, BTO/BFO) of the project's frozen backward weather fits reproduce their timing/frequency/reach numbers, and do the fits that pass on later burst timing remain geometrically possible given the 18:22–18:40 radar/early-burst constraints and turn-rate bounds?

#### Headline
REPORT.md:3: "The numerical replay supports the corrected calculations. A timing fit alone still allows an impossible turn." Example: R1 250 hPa fixed track to A fits four bursts at 27.19 μs RMS but needs ≥1,007 kt to reach 18:40 (10 NM margin); constraining raises RMS to 212.83 then 231.65 μs, with −2.57 NM turn slack at 3°/s.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- `shasum -a 256 -c SHA256SUMS` in copy: all 26 entries OK. Excluded file `updated` is not referenced by any script or doc (grep).
- Ran in copy, each via runlocked.py, `venv312/bin/python -B`: `audit.py` (0.8 s), `projection.py`, `smooth.py`, `verify.py` (prints PASS; min excess bound 12.0 / 133.55 / 3.44 / 161.73 m).
- All 13 CSVs byte-identical to originals after rerun (replay.csv, turns.csv, reference.csv, projection.csv, smooth_check.csv, and untouched inputs).
- audit.py stdout: Table 9 differences [0.307, 0.585, 1.326, 0.27, 0.466, 0.359, −0.475] Hz; original max |Δ| 0.000186 μs, 7e-7 Hz, 9e-7 Hz, 38.68 m; constrained 0.000118 μs, 1.2e-6 Hz, 0.0944 m; refined 8.6e-5 μs, 0.0665 m.

#### Checks done
- Timing/reach table (REPORT.md:11-16) vs CSVs (R1, 250 hPa):
  - RMS 27.19/32.00/75.06/72.18 = results.csv timing_rms. OK.
  - Min kt with 10 NM margin 1,007/654/463/454 = replay.csv margin40_kt 1006.58/653.84/463.02/454.33. OK (see rounding note).
  - Radar-enforced RMS (900 s) 212.83/56.11/75.06/72.18 = constrained.csv. OK.
  - +18:28 RMS 231.65/58.30/75.06/72.18 = refined.csv (550 kt, 10 NM). OK.
  - Turn slack −2.57/−3.19/+10.21/+13.99 = projection.csv timing_slack_3_nm. OK.
- Radar-only: A +0.93 (inconclusive), control −2.54 at 3°/s; 1°/s −5.50/−9.55 = projection.csv radar_slack. OK.
- −61.17 μs = max_err2805_us; err28 = −58.00 for both track fits. OK.
- Angles 110.69°/121.42°, caps 564.3/567.2 kt = turns.csv. OK.
- Smooth: residuals −151.73, −112.21, −116.01, −150.59, −139.11 μs ("−152, −112, −116, −151, −139"); offset start −12.07 μs; closure deltas ≤0.00028 m ("within 0.001 m"). 49.09 NM / 354 s = 499.25 kt recomputed with pyproj. OK.
- Transition sensitivity 212.53/212.83/213.89 at 300/900/1800 s = constrained.csv. OK.
- Replay tolerances "0.0002 μs", "0.000002 Hz", "39 m", "0.10 m", "1.33 Hz", "about 2.3 Hz" (up100fpm_Hz 2.28) all match.

#### Notes/caveats
- The audit replays, it does not refit: results/constrained/refined/radar/starts CSVs are frozen snapshots from unstaged ../../weatherflight and ../../dynamics (freeze.py). The audit verifies arithmetic consistency of those fits, not their optimality (METHOD.md says so).
- "at least 1,007 kt" rounds up a lower bound (computed 1006.58 kt); trivial but strictly "at least 1,006.6".
- "impossible turn" is conditional on the 550 kt instantaneous cap, 3°/s Earth-fixed direction-change cap, fixed 11,470 m signal height and ±58 μs rule; the report states these (REPORT.md:20-22) and notes positive slack is inconclusive. Under radar-only (no altitude assumption) A's track is inconclusive (+0.93 NM) at 3°/s, so the headline example relies on the timing/altitude-based bound.
- −61.17 vs ±58 μs is a 3 μs exceedance; correctly labeled a diagnostic.

#### FATAL items
none

### timing


#### Question
How does adding the 00:19:37 R1200 burst (with the N×7,820 μs anomaly correction) to the 00:19:29 R600 burst shift the final timing arc and the signed distances of three candidate probe sites, and how does that change the inward/outward unsurveyed area within 15/25 NM strips; can the sites be reached under descent/turn bounds?

#### Headline
REPORT.md:3: "The second signal removes most of the apparent advantage of the southeastern strip in one reconstruction" — at 25 NM / 2 km margin, outward 260 vs inward 69 km² (R600 alone) becomes 93 outward / 90 inward with both signals. Also (REPORT.md:5): the northern site is closest to the arc (−13.16 NM) but needs a large heading change.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- No SHA256SUMS in this study.
- `runlocked.py ... python -B timing.py` (1.1 s): cases.csv, probes.csv, motion.csv byte-identical; stdout identical to run.txt except the 12 "area" lines, which are only produced when ../navigation/sweep.csv exists (unstaged), so area.csv was not regenerated (stored copy left untouched).
- `runlocked.py ... python -B envelope.py` (4.2 s): stdout identical to envelope.log; envelope.csv byte-identical.
- `overlay.py` NOT rerun: imports `gaps` (footprints, arc line) from unstaged ../navigation; also requires shapely (absent from venv312). overlay.csv/overlay.log judged as stored.

#### Checks done
- Probe table (REPORT.md:11-16) = probes.csv/run.txt: West −22.97 / −20.90 / −24.59..−17.21 / −21.70; SE +23.22 / +25.29 / +21.60..+28.98 / +24.50; North −15.21 / −13.16 / −16.85..−9.47 / −13.93; North2 −14.52 / −12.47 / −16.16..−8.78 / −13.24. All match.
- σ thresholds: SE to 25 NM 0.08σ; North to 15 NM +0.50σ; West to 15 NM −1.60σ. Match.
- Adjustment table (REPORT.md:42-50) = cases.csv: −19.74/35.52, −19.54/35.33, −18.07/25.41, −24.34/42.08, −14.47/44.55, +0.73/35.52, −12.99/35.52. Match. Δ +8.94 μs, z −0.38; motion grid −22.60 to −14.06; reversed −9.59; whole-second effect 0.02 μs (simple8 −19.722). Match.
- Reach: 126.9 s, 17.63 NM, 11,860/10,510/18,470 ft/min (11,859/10,506/18,468), 5 km case all < 14,600 (6,180/4,523/10,263). Match. Direction change 106°/78° (105.86/78.48).
- Envelope: north shortfall 7.36 / 1.84 / −0.00 at 1/2/3°/s; 2°/s failure removed by 225° (−1.52), 11.5 km (−0.31), −1σ (−1.85). Match.
- Overlay (overlay.csv, 25 NM/2 km): first 68.65 in / 260.18 out; pair 89.51 / 92.66; −1σ 96.35/0; +1σ 46.54/260.18; 1 km 252.14/180.92; 3 km 40.89/19.89; 15 NM/2 km pair 0/0. All text values match overlay.csv and overlay.log. area.csv (separate interpolation from navigation/sweep.csv) gives 68.67/260.34 and 89.33/93.89, consistent.
- Gate-check arithmetic (−504,245; 6,336 vs 14,920, off 8,584; direct 14,902, off 18) consistent with asserts in timing.py main().

#### Notes/caveats
- The headline area numbers (260/69 -> 93/90) come from overlay.py, which depends on unstaged ../navigation (footprint coverage polygons, nominal arc) and shapely; they could not be regenerated here. They are verified only as matching the stored overlay.csv/overlay.log and the independent-but-also-unstaged-input approximation in area.csv. Everything else (probe distances, adjustments, reach and envelope) reproduces byte-for-byte.
- "at least 106°" rounds up a minimum of 105.86°.
- Result CSVs/run.txt (19:35) postdate REPORT.md (18:44) and timing.py (18:41); the rerun shows they are consistent with the current code.
- Distances/areas are conditional on a single assumed reference trajectory (due south, 473 kt, 14,400 ft/min) and DST noise scales; the report states this and the ±1σ ranges are not full uncertainty.
- "Whole seconds change the fitted adjustment by about 0.02 μs" refers to the simple8 sensitivity (start 0, dt 8 s). OK.

#### FATAL items
none

### uniformfit


#### Question
Does the choice of fitting objective (least squares on hourly timings vs. minimax of hourly timing errors vs. minimax of joint scaled timing+frequency errors) change how many of the 51 longwidth starting states pass the screening checks?

#### Headline
README.md:3: "The same 51 starting states gave 29, 36 or 46 passing cases depending on which errors we minimized" (least squares / minimax timing / minimax joint), with 0 passing in every case when every late-call reading is required. The difference is explicitly not to be used to select a location.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- `solve.py` NOT rerun: imports `earlier`/`verify` from `../earlierarc`, which is not staged (`ls earlierarc` -> no such directory). Judged from code + results.csv.
- `shasum -a 256 -c SHA256SUMS` (in copy groupE/mh370_w3b/uniformfit): results.csv OK.
- `check.py` run in copy (`venv312/bin/python -B check.py`): all asserts pass; output: timings 36 passed / 0 strict, joint 46 passed / 0 strict, all optimizer statuses (coarse, fine) = (0,0) for 102 fits; check_m max 0.0571 m (timings), 0.0075 m (joint); tmax timings 20.08–26.01 μs.
- Recomputed independently from results.csv: timings passed 36, joint passed 46; strict 0/0. The 29 comes from `prior` column = `longwidth/fit.csv` `bend_speed` `pass` (present in staged sibling): 29/51, row-for-row identical to `prior`; strict (max2314<=7) among those 29 = 0 (min max2314 = 7.34 Hz). All three table rows reproduce.
- Timing-mode failures: all 15 fail only on f2314 > 7 Hz ("late call then eliminated 15" — matches). Joint-mode failures: 5, each failing both tmax > 29 μs (29.01–29.38) and f2314 > 7 (7.003–7.091).

#### Checks done
- "all 51 fit the four delays within 29 μs" (minimax timings): max |t1941..t2241| = 26.01 μs, |t1828| <= 7.96 μs. OK.
- "Every solution passed the second geographic integration within 6 cm": check_m max 0.0571 m. OK.
- "first and second frequency calculations agreed within 0.001 Hz": enforced only by an assert in solve.py (`q['f_delta_hz']<.001`), not stored in results.csv; cannot be re-checked without earlierarc.
- Controls (4,096 synthetic epigraph objectives) exist in code (solve.py `controls()`); not rerunnable here.
- Pass rule in code (solve.py `run`): closure<0.1 m, max(tmax,|t1828|)<=29, max(|f1839|,fmax,|f2314|)<=7; matches PLAN.md.

#### Notes/caveats
- The fits themselves (solve.py) cannot be reproduced here: depends on unstaged `../earlierarc` (model, grids, verifier). Counts are verified only as consistent with the stored results.csv (hash-matched) and longwidth/fit.csv.
- Counts are highly threshold-sensitive: all 15 timing-mode failures miss the 7 Hz late-call limit by only 0.03–0.25 Hz (f2314 7.03–7.25); 32/51 timing-mode fits have f2314 within ±0.25 Hz of the cut. Joint-mode failures exceed 29 μs by 0.01–0.38 μs. The 29/36/46 spread therefore mostly reflects fits sitting on the cut boundaries; README properly disclaims selection use, but a reader should know the margins are this thin.
- The minimax-timing objective directly optimizes the pass criterion and the joint fit consumes the validation frequencies (disclosed in README:7 and PLAN.md), so higher pass counts are expected by construction.
- SLSQP maxiter=30; all statuses report 0 (converged), consistent with README.

#### FATAL items
none

### windclock


#### Question
If the frozen weather-replay flight endpoints (arc_weather) are used instead of the still-air SE endpoint, what is the predicted acoustic arrival at H01W relative to the selected 00:49:58 event, and do any weather cases pass both flight continuity and load checks?

#### Headline
README.md:3: "None of the sixteen weather cases passes both the flight continuity and load checks." The four early-onset cases pass radio timing/frequency screens but exceed 2 g and predict arrival 4.0–9.6 s early; recomputing at the actual endpoints turns 71 two-second matches into 109, none overlapping, all with a ~24 m/s discontinuity.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- `shasum -a 256 -c SHA256SUMS` in copy: all 20 entries OK.
- venv312 lacks `gsw` (required by clock.py, imported transitively by preflight/combine/verify). No network, so not installable. I used a stub `gsw` module (groupE/stubs/gsw.py, raises on any use) only to satisfy the import; preflight.py and verify.py never call gsw.
- `PYTHONPATH=../../stubs runlocked.py ... python -B preflight.py > gates_rerun.txt` -> byte-identical to gates.txt (recovered 4096, max errors 1.19e-8 s / 1.57e-10 deg; permuted 20 2; far 0 0; close 4096 4096; controls table seeds 172/4321/2026 identical).
- `... python -B verify.py` -> all asserts pass; shift.csv byte-identical; printed: integrator disagreement 0.000282 s, gaps 49.05–61.61 km, matches 71 -> 109, changed 180/320, shift range −6.331 to −0.862 s.
- NOT rerun: combine.py (computes combined.csv/summary.csv/agreement.csv via gsw sound speed) and clock.py (timing.csv) — gsw unavailable. Instead I recomputed summary.csv from combined.csv: primary/min/max/matches agree for all 18 scenario rows (0 mismatches).

#### Checks done
- 16 non-calm scenarios (summary.csv): advection/wind/air have jump=1 (speedjump 24.16/24.11 m/s, weather.csv) and screening_load=1; ground/early have jump=0 and screening_load=0. None has jump=0 & load=1. Headline holds.
- Early cases: burst=pass for all 4; maxload 2.024–2.030 g (> 2.0 cut; only maxload fails—cas, mach, cl, minload pass); arrival errors over 20 ocean variants −4.00 to −9.58 s -> "4.0–9.6 s early" OK.
- Table rows (README:9-16) all match summary.csv to 0.01 s (e.g. calm +4.04; advection +0.14/+0.17; wind +3.10/+2.12; air +2.61/+1.62; ground −2.07/−2.39; early −4.02/−4.41; hits 504.37, 509.54/508.76, 509.05/508.25, 499.12/498.83, 497.79/497.54). 501 s schedule: calm +0.61, early −7.44/−7.83 OK.
- agreement.csv: 12 pairs, max 0.000282 s OK.
- shift.csv: 320 rows, 71 SE-path matches, 109 endpoint matches, overlap 0 ("None of the 71 survives" OK); all 109 in jump=1 scenarios with speedjump 24.11–24.16 m/s OK.
- Missing-profile fill 49.05–61.61 km ("49–62 km") OK; bearing offsets of non-calm cases 0.276–0.379° ("0.28–0.38°") OK.
- Gates: "Twenty shuffled pairs matched the clock and two also met 0.25°" = permuted 20 2; "None of the 20-second impostors" = far 0; "Every one-second impostor passed" = close 4096 4096. OK.

#### Notes/caveats
- The core acoustic computation (combine.py, clock.py; WOA-derived sound speed via gsw) was not rerun here due to the missing gsw dependency; numbers are verified as internally consistent (summary vs combined, verify.py asserts tying combined.csv to timing.csv prior SE times and hit/range/required identities) and hash-matched, not regenerated. "A fresh local clone reproduced all tables" (README:31) could not be independently confirmed.
- weather.csv is a frozen input from unstaged ../arc_weather; load/jump/burst flags are taken as given.
- The 2 g failure of the ground/early cases is marginal (2.024–2.030 vs 2.0; calm runs at 1.990), so "Peak exceeds 2 g" is literally true but by ~1–1.5%.
- "Every one-second impostor passed" refers to preflight's geodetic control (4096/4096); the separate controls.py channel test shows 1002–1009/1024 one-second impostors — wording applies only to the former.
- 2 s window and offsets are uncalibrated (disclosed).

#### FATAL items
none

