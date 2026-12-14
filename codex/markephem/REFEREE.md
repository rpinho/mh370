# Referee report: markephem

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** Do the rounded public satellite position/velocity columns (Ashton et al. Table 4) fix the last two Doppler frequency predictions to 0.05 Hz?

**Headline.** No: independent rounding moves a Hermite frequency up to ~1.24-1.36 Hz; with position linked to integrated velocity the effect shrinks, but two strictly interior input sets admit disjoint common corrections. No aircraft location.

**Numbers rerun or checked.** Not rerunnable (INPUTS 6/6 absent, incl. the PDF and the operator environment; run.log not shipped). Read extremes.csv, linked.csv, withhold.csv (hash OK vs OUTPUTS): max abs df1 1.35743, df2 1.04751, dcontrast 0.32275 Hz; withheld-velocity medians 0.0203/0.6612/0.3696/0.0232 m/s; linked.csv boundary offset ranges include [-0.0238,+0.1773] and [-0.2676,-0.0796] Hz, which are disjoint.

**Referee notes.** (1) The two *interior* examples that carry the bold headline (ranges [-0.01487,+0.17276] and [-0.25092,-0.07137] Hz) are printed only in run.log, which is not here, so the exact figures are unverified; the shipped linked.csv boundary cases are consistent with the claim. (2) README's 1.3575 Hz appears to be 1.357429 rounded up (should read 1.3574); the "1.24 Hz at the fixed 1005 example" is not in a shipped file. (3) extremes.csv holds only 7 rows, not the 4,096 corners, so the 777/5,386 pass counts cannot be reproduced. (4) Rounding is treated as uniform worst-case, "no distribution"; this is a feasibility/sensitivity result about the print precision, not about ephemeris accuracy.

**Referee FATAL-list mentions (none falsify the claim):**

2. **markephem**: the bold headline (two strictly interior input sets with disjoint common corrections) is given only in `run.log`, which is not shipped; `linked.csv` boundary cases are consistent but are not the same examples. `extremes.csv` holds 7 rows, not the 4,096 corners behind the 777 / 5,386 counts. README's 1.3575 Hz is 1.357429 in the file (should read 1.3574).

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: run.log: all corners df1 max 1.3574, dcontrast max 0.3228, same-offset pass 777. Sampled 5386/16384. Strict examples give [-0.01487, +0.17276] and [-0.25092, -0.07137] Hz, which really are disjoint. All match the README.
- Ledger rigor notes: PLAN 2fb12eb came 6 min before the checks. It is careful that rounding is hypothetical and not a measured error. The linked-velocity model margin of 0.0041 Hz is below its own 0.005 threshold, which it admits.
- Location relevance: WIDENS. Any radio-derived pass/fail with sub-0.3 Hz margin is not robust to ephemeris precision.
- Dropped threads: Unrounded operator ephemeris (needs outreach). The independent follow-up markorbitcheck (PLAN cee442f, 01:25) has outputs but **no README**, so it is unfinished.
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.
- Ledger: the bold interior examples ([-0.01487, +0.17276] and [-0.25092, -0.07137] Hz), the 777 same-offset passes and 1.3574 Hz corner maximum were checked against run.log in the source folder and match; run.log is a log and was not staged, so the published copy cannot show them. The independent follow-up markorbitcheck has outputs but no README (unfinished).

## What was staged and excluded

Staged from the study's `src/` folder: 9 files, 26,612 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `.git/`: excluded dir (vcs/cache/replay clone)
- `run.log`: type not published (.log), 4,348 bytes

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
