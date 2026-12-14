# Referee report: markheading15

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** If the unknown glide heading is free, can any tested site (671, 674, 1357) fit the frequency (Doppler) difference in one simulation?

**Headline.** Direction alone cannot rescue any of three sites (all 30 site x prescription x differentiation-method combinations fail a necessary 132 Hz condition: upper bound 131.94 Hz); raising the first-only cap from 6 to 10 Hz lets all six motion examples fit 671 and 674 (not 1357).

**Numbers rerun or checked.** Not rerunnable (../../env python, markcone15/markradio15 inputs absent; study/controls/injection logs not shipped). INPUTS 12/13 files present and hash OK; sectors.csv and sensitivity.csv hash OK. From sectors.csv last refinement level per combination: 30/30 have cumulative max <= 131.9398 Hz and left=0 (README 131.94). sensitivity.csv: passes6=0 in all 18 rows, passes10>0 for 671/674 in all 6 motion examples, 1357 never fits; minimum offsets 9.32/9.30 Hz (30 s turn) match; 1 s derivative: 0 fits at 10 Hz, fits at 12.

**Referee notes.** Margin is 0.06 Hz, which the README rightly says is too small to infer impossibility; the bound includes discarded cells and depends on the 132 Hz cutoff. README quotes 9.49/9.43 Hz for the non-turning 16 s case but sensitivity.csv shows 9.4813/9.4247 (rounded up in the text, at most 0.01 Hz off). Rescue at 10 Hz is a sampled-grid existence result, which the README says cannot establish a physical rescue; 10 Hz itself is unjustified. 1357 failing is consistent across all tests.

**Referee FATAL-list mentions (none falsify the claim):**

7. **markheight15 / markheading15**: witnesses sit 0.001-0.06 Hz from tolerance edges; outcomes can flip with trivially different inputs, as each README says.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: WEAKER
- Ledger check: sectors.csv level-3 cumulative maxima are 131.9398/131.9397/131.9394/131.9391/131.9362, all < 132. sensitivity.csv shows 6 Hz passes 0 and 12 Hz passes about 150-159. The bound is real but the margin is only 0.06 Hz.
- Ledger rigor notes: PLAN 1b12f98, then EXTENSION, then results. A startup-cap bug was found and fixed with a regression test. **Cross-study problem:** markephem shows the ordered frequency contrast of the same final burst pair shifts by +0.079 Hz (fixed final velocity extrapolation) and up to 0.32 Hz under printed-ephemeris rounding. That exceeds the 0.06 Hz margin. The weaker claim: "no rescue under nominal printed ephemeris and these interpolants; not robust to ephemeris precision".
- Location relevance: NONE (it would WIDEN the 671/674 possibility if the margin fails).
- Dropped threads: Re-run the 131.94 Hz enclosure with markephem's linked ephemeris perturbations. Not done. markorbitcheck is unfinished.
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.
- Ledger flags a problem the blind referee did not: the 131.94 Hz bound clears 132 Hz by only 0.06 Hz, while sibling study markephem shows the same final burst-pair contrast moves 0.02-0.08 Hz between plausible satellite interpolations and up to 0.32 Hz under printed-ephemeris (Table 4) rounding. Read the claim as: no rescue under nominal printed ephemeris and these interpolants; not robust to ephemeris precision. Ledger verdict WEAKER.

## What was staged and excluded

Staged from the study's `src/` folder: 23 files, 149,255 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `.git/`: excluded dir (vcs/cache/replay clone)
- `controls.log`: type not published (.log), 259 bytes
- `injection.log`: type not published (.log), 64 bytes
- `study.log`: type not published (.log), 1,251 bytes
- `boeing.zip`: type not published (.zip), 281,237 bytes

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
