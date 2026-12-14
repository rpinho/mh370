# Referee report: markspecific15

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: If the startup frequency allowance is relaxed (≤10 Hz first-only), does the radio fit single out a location (centers 75, 671, 1357)?
- Headline: No useful preference: on the same-timing contour 4,096/4,096 comparison points fit for all six paths at 10 Hz (centers 75, 671); 0 pass at 6 Hz; 1357 contour 0
- Numbers rerun or recomputed: scripts not rerunnable (boeing path data, ../../env absent). Recounted from stress.csv/centers.csv: table (4096/4096/1632/2106; 3565/4096/1682/2125; 1970/0/–/–) ✓; 0/9/13 of 15 centers pass the .25° grid at 6/10/12 Hz ✓; 6 of 30 center rows (431, 723, 931, 1357, 1606, 1670) with no 10 Hz fit at 0.25° (the 6 Hz cell is 0 everywhere)
- Referee notes: "At 12 Hz all shifts around the first two centers pass" is true only in the "any path" sense (stress.csv `any`=4096); requiring every path (`all`) gives 3,861 (75, random) and 4,062 (671, random). The 10 Hz cap is a stress choice not supported by restart evidence (README says so). Fits are witnesses, misses are not exclusions; the abandoned diagnostic (7,960/7,955 vs >8,100) is disclosed. Case 4 only, one chart time.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: stress.csv 671 arc cap 10: all = 4096. random any = 3565, fixed10 1682/2125 ✓. 1357 random 1970, arc 0 ✓. At 6 Hz every row is 0 ✓.
- Rigor: Plan first (2ba83b2). One planned heuristic failed (7,960 < 8,100) and is reported, not hidden.
- Location relevance: NONE (shows non-specificity)
- Dropped threads: None.

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.zip` ×1, `dir:.git` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
