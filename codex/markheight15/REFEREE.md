# Referee report: markheight15

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** If the chart's whole-foot altitudes could be rounded values, can the 6 Hz first-only screen admit both paired sites (671, 674) with the same stored heights?

**Headline.** Yes, as a counterexample: with +/-0.499 ft alternating edits at chart seconds 302-305 and 310-313, 671 and 674 both fit with first-only 5.99884 and 5.99877 Hz; no recovered path, location preference or feasibility follows.

**Numbers rerun or checked.** Not rerunnable (../../env python, markprecision15/markcone15 inputs absent; 1 input hash unreadable). RESULTS.sha256: height.csv, witness.csv, plain.csv OK. plain.csv: 671 reflected 227.6 deg, startup 71.03446 + 5.99884; 674 228.6 deg, 70.88903 + 5.99877; height.csv 0.49 ft joint minimum 6.0533 (671) / 6.0531 (674) Hz with 0 fits; witness.csv 7 centers; plain.csv 5 centers. All match.

**Referee notes.** The witnesses sit 0.001-0.002 Hz from the 6 Hz and residual bounds, so they are edge-of-tolerance cases that the README itself flags as outcome-reversible by tiny input changes. It rests on an undocumented rounding convention and on stress-selected perturbations (+/-0.5 deg yaw per velocity). plain.csv also lists sites 75, 205, 206 passing at 0.495 ft, which the README does not mention (not wrong, but the 'pair' framing omits it). It is a sensitivity result, so no claim beyond 'cannot be excluded on this ground'.

**Referee FATAL-list mentions (none falsify the claim):**

7. **markheight15 / markheading15**: witnesses sit 0.001-0.06 Hz from tolerance edges; outcomes can flip with trivially different inputs, as each README says.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: README witnesses: first-only 5.99884 and 5.99877 Hz (just under 6), residuals within 0.002 Hz of edges. witness.csv shows 0.49 ft joint witnesses at 7 centres with ±0.5 deg yaw. Consistent.
- Ledger rigor notes: PLAN 4982078 came 2 min before. It is openly a selected adversarial stress test (after marknull15). Grid misses are called inconclusive. No overclaim.
- Location relevance: NONE. It shows an earlier exclusion depends on an undocumented rounding convention.
- Dropped threads: The height-encoding convention of the Boeing case-4 chart is undocumented. Nobody sought it.
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.

## What was staged and excluded

Staged from the study's `src/` folder: 27 files, 233,464 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `.git/`: excluded dir (vcs/cache/replay clone)
- `boeing.zip`: type not published (.zip), 281,237 bytes

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
