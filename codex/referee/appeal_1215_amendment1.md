# Blind referee batch: MH370 studies dnbside, markepochtrade, flapcolor

Refereed 2026-12-15. All reruns were done in `_scratch_r2/work` (a `cp -R` copy of `work/`) with `<local>` first on PATH (NumPy 2.5.5, SciPy 1.18.1, pyproj 3.8.0, python-flint 0.9.0). No network was used and `work/` was not modified. Rerun logs are in `_scratch_r2/rerun_*.log`.

| Study | Question | Headline | Verdict | Numbers rerun | Notes |
|---|---|---|---|---|---|
| dnbside | Can a known surface light (gas flare or beacon) produce the dark-sided March 7 2014 VIIRS DNB spot: a bright neighbour plus flanks below background? | "Yes in a brightness-rescaling experiment, but with limited support from the observed controls." One persistent offshore light (s_4548), scaled down onto a measured background, reproduces both features. Nonoverlapping backgrounds give none. | **PASS-WITH-NOTES** | Full `replay.sh` with the EOG CSV argument: `catalog.py`, `test.py`, `degrade.py`, `report.py`, `bias.py`. All 16 tracked outputs are byte-identical (SHA256SUMS OK before and after). Every README number I checked matches (about 40 values). | The template never makes the flank deficit. Every template has positive flanks (minimum +1.48%), and the deficit comes entirely from the background chip. The 6 joint hits come from only 4 background patches, and one patch gives 3 of them. The rate is 6 in 211,566 and 0 in 24,210 nonoverlapping. The raw DNB granules are not present, so `sites.npz` is checked only against the author's hash. |
| markepochtrade | With the burst time free over t = 301.5–305.5 s, how much extra first-burst frequency correction δ is needed (jerk ≤ 3.155 m/s³, \|a\| ≤ 6 m/s²)? | "At most 6 Hz cannot fit either height convention." The certified minimum is δ ≥ 6.801326 Hz, a shortfall of 0.801 Hz. The table gives brackets for 3 velocity conventions × 2 height conventions. | **PASS** | Full `replay.sh` (phase scan, curve build, certificate rebuild, verification, controls). All 10 outputs in OUTPUTS are byte-identical, all 22 INPUTS hashes match, and the git tree stays clean. Lower bounds 8.479733 / 8.479807 / 8.475927 and 6.805129 / 6.8052 / 6.801326. Upper values 8.4825 / 8.4846 / 8.4808 and 6.8101 / 6.8122 / 6.8084. | The claim holds only within its stated model (inherited geometry, 112 Hz bias, [−28, 18] Hz errors, J used as a comparison scale), and the README says so. Lower-bound rigour also rests on pinned helper code in marktimesweep and markkinbound, which I spot-checked but did not fully audit. The default interpreter `../../env/bin/python` does not exist in this tree. |
| flapcolor | Do March 8–14 2014 daily ocean-colour images (Aqua MODIS, VIIRS) pick between the HYCOM and BRAN surface currents for the hypothetical FD0078 release? | Neither product selects a model. Only March 11–12 passes for both. On the same 55 paired locations, Aqua favours HYCOM and VIIRS favours BRAN ("opposite currents"). | **FAIL** (cannot be checked from what is here) | `compare.py`, `referee.py`, `controls.py` from the existing trajectory caches: all 8 outputs are byte-identical. I regenerated the HYCOM half of the caches independently: 108 backward tracks with a maximum difference of 0.0°, and all 36 destination index sets identical. I could not run `paths.py` or `cross.py`. | 4 of the 9 pinned inputs are missing: `flapnative/src/uwnd.txt`, `vwnd.txt`, `flapnative/validated/u201403`, `v201403`. These are the BRAN velocities and NCEP winds. `replay.sh` therefore stops at its first `shasum -c`, and `../env` is a broken symlink. Every BRAN score, the moving-centre rows and `swap.csv` come from unhashed, untracked caches that cannot be regenerated. The "opposite currents" headline depends on the BRAN half. |

## FATAL items

1. **flapcolor: the headline's BRAN half cannot be checked.** `SHA256SUMS` pins `../../flapnative/src/uwnd.txt`, `../../flapnative/src/vwnd.txt`, `../../flapnative/validated/u201403` and `../../flapnative/validated/v201403`. None of these is in the tree; `work/flapnative` holds only `src/velocity.npz`.
   - Without them, `fields.model('B')` and `fields.winds()` cannot run, so neither `paths.py` (which builds the trajectory caches) nor `cross.py` (which builds `swap.csv`, the README table's last two rows and the 05/09 UTC and sensor-swap sentences) can be rerun.
   - The BRAN backward positions used by every "B" score are read from `../aqua.npz` and `../viirs.npz`. Those files are untracked and appear in no checksum list, and the README itself calls them caches that replay rewrites.
   - The scoring code is correct and reproduces from those caches, and the HYCOM half of the caches matches an independent regeneration exactly. But "VIIRS favours BRAN" on the 55 paired locations, which is half of the "opposite currents" headline, rests on data whose provenance cannot be checked here.
   - This is a provenance failure. I found no sign that the numbers are wrong.

There are no fatal items for dnbside or markepochtrade.

---

## dnbside: detailed notes

**Question.** The March 7 2014 (day 66) VIIRS DNB candidate at 5.3686°N 94.1292°E has a 12.559-scale central excess. Its strongest neighbour is +4.894 scales and the mean of its left and right flanks is −1.612 scales. Can a real compact surface light produce that shape?

**Reproduction.**
- `sh replay.sh ../annual_flare_site_records.csv` ran in about 10 s. The EOG CSV matches the published hash in `EOG.sha256`, and `catalog.py` regenerates `anchors.csv` byte for byte.
- `test.py`, `degrade.py`, `report.py` and `bias.py` regenerate `radius.csv`, `shifts.csv`, `fixed.csv`, `degraded.csv`, `injections.csv`, `sets.csv`, `unique.csv`, `variants.csv` and `cases.csv` byte for byte, and every built-in assertion and regression passes.
- `grab.py` (DNB granules → `sites.npz`) could not run because the 36 NASA granules listed in `RAW` are not in the tree. The README marks this step as optional for offline replay.

**Numbers checked against the CSVs (all match).**
- 11 flare sites plus 4 beacons. s_4548 is 412.85 km from the candidate and is the local maximum on 9/9 passes at 82.87–1159.17 scales, at most 297.7 m from the centroid. The day-66 excess is 48.15 vs 0.724 (≈67×).
- s_4548 passes the peak screen 8/9 times and the interior screen 6/9. Day 59 has a 117-pixel patch. Shifted controls pass 0 of 3,961.
- 71/96 site passes vs 2,537/48,090 shifted centres. 56 fully-in-scan associations collapse to 50 distinct templates, with a minimum flank fraction of +1.48% against the candidate's −12.84%. 17 templates have a dark background, and 5 of those have a neighbour ratio in 0.2–0.6 (candidate 0.390).
- Beacons give 1/36. The Perak day-65 hit is 0.729 at 520 m, +9.05 / +7.98 scales, and lies across a scan edge.
- The injection table matches.
- Overlap counts match: 5,788 patches, 4,415 distinct, 505 disjoint.
- The single fixed-light witness uses the day-61 template on the day-61 background at (585, 1217), and that patch appears in both the Benggala and Rondo extracts.

**Caveats a reader needs.**
1. **The light does not produce the deficit; the background does.** Every one of the 50 templates, including all s_4548 templates, has *positive* flanks. In every joint hit, the low flank comes from the background chip's own flank texture: −1.98 to −3.10 scales before adding the template. About 2.2% of the 5,788 backgrounds have flanks ≤ −1.612 on their own. "One persistent offshore light … reproduces both the bright neighbouring row and the unusually low mean of the two flanking pixels" is true of the composite, not of the light. A more accurate summary: a bright neighbouring pixel from the light, combined with a rare low-flank noise patch, can match the candidate's two thresholds.
2. **Very few independent hits.** The 6 distinct-centre hits come from 5 templates on only 4 background patches. Three of the six use one patch: day 66, row 729, column 1422. The rate is 6 in 211,566 (≈0.003%), and 0 in 24,210 when backgrounds do not overlap. For s_4548 the count is 1 hit, and 0 with nonoverlapping backgrounds. The README says the six hits are not independent; a reader should also know they come down to about 4 background chips.
3. The joint thresholds come from this same candidate, the selection rules were tuned after an earlier exploratory result, and the background pool comes from beacon and candidate neighbourhoods. All of this is disclosed.
4. The DNB cutouts (`sites.npz`) cannot be traced back to the NASA granules from what is here. They are pinned only by the author's own hash.
5. The README says "solar-night", but the code applies no solar-zenith cut. The granules (18:30–19:42 UTC, ≈01–02 local) are night-time by construction, so this has no practical effect.

Verdict **PASS-WITH-NOTES**. The hedged headline ("limited support", "neither source identity nor a rate") is mostly appropriate, but caveats 1 and 2 should accompany any citation of it.

---

## markepochtrade: detailed notes

**Question.** In the shared two-ephemeris broad model with Case 04 chart heights (exact, or each within ±0.5 ft), jerk ≤ 3.155 m/s³ and \|a\| ≤ 6 m/s², what is the smallest extra first-burst correction δ when the burst epoch t is free in [301.5, 305.5] s?

**Reproduction.**
- With `PY=<venv python> sh replay.sh` (the default `../../env/bin/python` is absent), the whole pipeline ran in about 11 s: LP phase scan, exact-rational curve construction, Arb verification of the upper witnesses, certificate rebuild and verification, and controls.
- All 22 INPUTS hashes match. All 10 OUTPUTS are byte-identical (`scan.csv`, `exact.csv`, `rounded.csv`, `epochs.json`, `fits.json`, `cert.json` and the four logs), and `git status` stays clean.

**Logic checked.**
- Combining the two observation windows gives F₁ − F₂ + δ ≥ 184 − 46 = 138 Hz. This is a valid relaxation, because dropping constraints can only lower the bound.
- The interpolation penalty J d² Σ\|C\|/8 is the standard bound for linear interpolation of a function whose second derivative (here the jerk) is bounded by J.
- The cell height enclosure ±0.9024 m = 0.1524 + 6/8 is correct.
- The transverse factor [1 − κL²/6, 1] matches the stated Jacobi argument.
- The certificate weights are exact rationals with moment cancellation asserted, and the kernel area is computed exactly.
- `verify()` asserts gapless coverage of 301.5–305.5 (48 and 50 cells) and floors the bounds to 1e-6.
- The upper witnesses are checked in exact or 140-bit arithmetic for: all 20 knot heights, \|a\| ≤ 6, peak jerk ≤ 3.155, Hermite integrals, timing gates and both ephemerides with a common shift in [17, 130].
- As an independent numeric check, `controls.py` draws 6,272 random admissible cubic pairs under all three velocity mappings, and every one sits inside the lower envelope (minimum slack 0.00145 Hz).

**Headline vs numbers.**
- The smallest lower bound is 6.801326 > 6, so the 0.801 Hz shortfall is correct.
- Fixed t = 303.5 gives 9.30 and 7.15, so the stated savings of 0.82 and 0.34 Hz are correct.
- The brackets are ≤ 0.007 Hz wide.

**Minor notes (no effect on verdict).**
- The result is conditional on the inherited model and inputs and on J = 3.155 as an arbitrary scale. The README states both prominently.
- The rigour of the lower bound also depends on pinned helper code (`certify.bound` and `find`, `kernel.kernel`, `envelope.drate`, `radio.radio`, `satellite`). I spot-checked it but did not audit it line by line.
- The upper witnesses have only ≈0.00025 Hz of residual margin. This is disclosed.
- Of 4,096 shuffled radio pairs, 2,540 pass the gate, so the gate has poor specificity. This is disclosed.
- "Both time windows have the same brackets" is unclear wording. It presumably means [303, 304] and [301.5, 305.5].
- The replay's default interpreter path does not resolve in this tree.

Verdict **PASS**.

---

## flapcolor: detailed notes

**Question.** Can daily Aqua MODIS and VIIRS chlorophyll imagery for March 8–14 2014 tell HYCOM from BRAN surface currents (or from no motion) by advecting colour features backward near the FD0078 site?

**Reproduction.**
- `replay.sh` fails immediately. Its first step, `shasum -c SHA256SUMS`, reports 4 missing files (the BRAN u and v fields and the NCEP u and v winds), and the default interpreter `../env` links to a nonexistent `../flapleeway/env`.
- I ran `compare.py`, `referee.py` and `controls.py` one after another against the existing caches `../aqua.npz` and `../viirs.npz`. `pairs.csv`, `summary.csv`, `baseline.txt`, `jackknife.csv`, `colocated.csv`, `sameday.csv`, `available.csv` and `controls.csv` all came out byte-identical. The raw images `aqua.nc` and `viirs.nc`, HYCOM `velocity.npz`, and `hy2` and `bran` (the sea-level fields) match their hashes.
- I independently regenerated every HYCOM backward track in the caches (54 per sensor, at 05, 07 and 09 UTC) and every destination index set from the hashed inputs, using `paths.back` and `fields.model('H')`. The maximum difference is exactly 0.
- The BRAN tracks, the wind-driven moving centres (`p*` keys) and `cross.py`/`swap.csv` cannot be regenerated.

**Numbers vs write-up (all match the files present).**
- Own-set scores: Aqua 68 pixels (.0690 / .0496 / .0622 → HYCOM), VIIRS 284 pixels (.0662 / .0722 / .0735 → static).
- Paired 55 pixels: Aqua → HYCOM (.0471), VIIRS → BRAN (.0310).
- Midpoints (from `swap.csv`, not rerun): 50 pixels, Aqua → HYCOM, VIIRS → BRAN.
- Correlation winners agree in every row. At 05 UTC there are 49 points with the same ordering.
- Aqua-early/VIIRS-late favours BRAN; the reverse splits RMS (HYCOM) and correlation (BRAN).
- Availability: 1 Aqua test and 4 VIIRS tests. With the strict mask, one VIIRS test passes and favours static. The six-day test fails. At 200 km, static has the lowest mean error for both sensors. There are zero finite pixels within 50 km on March 13–14.
- Same-day spread is .0545 / .0567 against Aqua's .0570.
- Controls: 77.8–100% without growth, 37.8–80.1% with growth, and 46.6–61.5% null joint wins.

**Wording.** The negative headline ("fail to select a current model", "no location or debris origin follows") is appropriately hedged. Two caveats remain:
- (a) The "opposite currents" result is a single date pair with 55 spatially correlated pixels in 8 tiles. The tile jackknife was run only on the own-set rows, not on the paired rows that carry the headline.
- (b) The study's own null control lets an unrelated later image yield a joint HYCOM or BRAN win 47–62% of the time. The opposite ranking is therefore consistent with chance, which the README acknowledges.

**Reason for FAIL.** The study's distinctive claim, that on the same 55 locations VIIRS favours BRAN, depends on BRAN trajectories that cannot be regenerated from the inputs in the tree. Those trajectories sit only in unhashed caches, and the replay script cannot run. Restoring the four pinned files under `flapnative/` and the interpreter link should make the replay possible; then `paths.py` and `cross.py` must reproduce `aqua.npz`, `viirs.npz` and `swap.csv`.
