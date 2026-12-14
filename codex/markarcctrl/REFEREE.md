# Referee record: markarcctrl

## Blind referee verdict: PASS-WITH-NOTES (re-refereed after restage under Amendment 1)

- Question: If the first predicted delay is held fixed, how much of the fitted arc still passes the timing and frequency gates? How far does that passing set move when the shared frequency correction changes by 0.1 or 1 Hz?
- Headline: At the original correction, 42 of 4,097 samples pass, spanning 13.24 km. A ±0.1 Hz change excludes the original example. A ±1 Hz change moves every passing sample 125 km or more away.
- Numbers rerun or recomputed: `verify.py` is the only script that runs from the files present. I ran a copy with the unused numpy import removed, because numpy isn't installed here. It reproduced `validate.log` exactly: distance ranges 0–6.77, 7.11–20.07, 6.77–20.92, 136.87–144.26 and 125.11–143.81 km. My own pass over `scan.csv` gave the same results. Pass counts were 42, 41, 45, 23 and 61, and each passing set was one contiguous run. The grid-offset runs match `run.log`. Timing alone passes 4,097 of 4,097 samples. The "tight ±13 Hz" count is 0 everywhere, and the "chart" path has 0 passes. The hashes of `run.log`, `validate.log` and `scan.csv` match `OUTPUTS`.
- Notes for study markarcctrl:
  1. `check.py`, which produced `scan.csv`, `run.log` and the controls, was not rerun. It needs `../../markradio15`, `markaltjoint`, `markaltcontinue` and `../../env`, none of which are in the staging copy. I checked `INPUTS` and the controls only against the logs. So I could not verify the root solving, the direct ECEF cross-check, the control results (4,096 recoveries; 4,054 of 4,096 swapped-time rejects, which is 99%) or the "clean replay" claim. I only confirmed that `scan.csv` is internally consistent and that the README tables match it.
  2. The frequency window is narrow around the anchor. The example's errors are −27.95 to +17.95 Hz against gates of −28 and +18, so it passes with about 0.05 Hz margin on each side. The window is 46 Hz wide and the example nearly fills it. Because of that, the sensitivity to 0.1 Hz and 1 Hz is largely built in: the hard thresholds are what select the 42 samples. The 13.24 km span reflects where the gates cut, not a measured precision. The README says these are conditional fits, but it does not point out how tight the margin is.
  3. The span is a geodesic between the first and last passing grid points. The grid step is 1/512° of latitude, about 0.22 km. The span is the span of passing samples only, and it is not cross-arc width or location uncertainty. The README already says this.
  4. The README's "Neither family passes the tighter ±13 Hz criterion" is true (0 passes), but that follows from the anchor's own ±18 to ±28 Hz errors. It is not a separate finding.
  5. Links to `../../markaltjoint/src/README.md` and the commit hash 70154ba point outside the folder and can't be followed.
- Referee FATAL items: - None for the numbers in the README tables. They follow from `scan.csv`. - Not independently verifiable here: the regeneration of `scan.csv` and `run.log` from raw inputs (item 1). If the standard is that every number must rerun from the files present, this study would be a FAIL on that basis.

## Restage history (Amendment 1)

The first blind run (2026-12-14) gave FAIL: the README results table had no backing file, because `scan.csv` (2,534,626 B, over the 500 KB limit) and the two logs (`run.log` 1,848 B, `validate.log` 126 B) had been excluded by the staging rules. Under Amendment 1 (logs under 100 KB, one result file up to 5 MB) the study was restaged with those three files. Their SHA256 match the study's OUTPUTS file (scan.csv 4701c715..., run.log ef0fda4c..., validate.log 2cec311e...), and none contains local paths or personal data. A second blind clean-room referee, run once on this study alone without this file or any ledger, gave PASS-WITH-NOTES. The 2.5 MB staged size is under the 10 MB cap.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: scan.csv fit passes: delta 0: 42 (0-6.77 km). -0.1: 41 (7.11-20.07). +0.1: 45 (6.77-20.92). -1: 23 (136.87-144.26). +1: 61 (125.11-143.81). The table matches exactly. Unmodified chart interpolation passes 0 in every row (run.log).
- Rigor notes: Plan (70154ba), written after seeing the failed shuffle, as declared. Correctly says the apparent precision would mislead site selection.
- Location relevance: NONE. It kills a 1005 location inference.
- Open or dropped threads: "No estimate of specificity on a matched arc" (README and scorecard). No later study does this.
- Ledger and second blind referee agree on the table (42/41/45/23/61 passes; distance ranges match). The ledger's caveat from markaltjoint applies: the broad -28/+18 Hz gate accepts 66% of shuffled pairs.

## What was staged and what was excluded

Staged from the study's `src/` folder: 10 files, about 2.5 MB (7 files at first staging, plus scan.csv, run.log and validate.log restaged under Amendment 1). Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `dir ./.git`: hidden/replay clone, VCS, env or vendored

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
