# Referee report: markdriftmix

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** Does the answer for two 100 km regions (south vs north) depend on whether the 25 % glide share is applied after or before drift weighting?

**Headline.** After-drift fixed 25 %: 24.15 % S vs 20.38 % N; before-drift joint: 14.65 % vs 28.87 %. Pooled-windage-only linear: 5.31 vs 9.28; with 1 deg smoothing 9.15 vs 8.85; 4 of 6 seeds favour north.

**Numbers rerun or checked.** mix.py not rerunnable (needs ../../markstriptest, markalltiles terrain.npy, markwindref, markregionfit; INPUTS 8/8 absent). sensitivity.csv hash matches OUTPUTS.sha256. Checked CSV rows: all/base/fixed/strip 0.2415/0.2038; joint 0.1465/0.2887; B_pool linear 0.0531/0.0928, sigma1 0.0915/0.0885; seed count north-favoured = 4 of 6 (42, 1177, 3219, 37876). All match.

**Referee notes.** The "49.62 % effective glide before survey conditioning" is only printed by mix.py and is not in any shipped file; unverified here. This is a sensitivity analysis of a model convention, not a positional estimate (README says so). Edge-zeroing outside 40-20 S is an artificial choice that the README discloses.

**Referee FATAL-list mentions (none falsify the claim):**

4. **markdriftmix**: "49.62 % effective glide before survey conditioning" is only a printed value in mix.py, not in a shipped file.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: sensitivity.csv rows all/base/fixed/strip = 0.2415/0.2038 and joint/strip = 0.1465/0.2887. replay.log "effective glide before coverage 0.49620" and "scrambled disagreements 4094". All match.
- Ledger rigor notes: The 86-word PLAN 8edae12 came 39 s before the README, so it was effectively unfrozen. The 15 reference pairs were recovered exactly. Seeds and laws overlap, which it admits.
- Location relevance: WIDENS. The ranking between the two candidate 100 km circles depends on an uncalibrated modelling convention.
- Dropped threads: "Obtain independent calibration for each drift factor" and the conditioning of the glide proportion. markglidedef traced the latter (still uncalibrated). Drift-factor calibration was not done.
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.
- Ledger: the 49.62 % 'effective glide before coverage' figure was checked against replay.log in the source folder (0.49620) and matches; that log was not staged. The 86-word PLAN came 39 s before the README, so it was effectively unfrozen.

## What was staged and excluded

Staged from the study's `src/` folder: 7 files, 376,275 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `.git/`: excluded dir (vcs/cache/replay clone)

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
