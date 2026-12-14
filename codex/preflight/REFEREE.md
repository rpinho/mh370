# Referee record: preflight

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: What do the two last predeparture readings on channel 36ED establish about the 88 Hz calibration?
- Headline: The last two readings (87 and 89 Hz) average 88 Hz, which reproduces the published calibration. They cannot decide whether a later shift occurred.
- Numbers rerun or recomputed: **RERUN** `ground.py` (about 1 s): output identical to `results.txt`. This covers 4096 Doppler controls, predicted biases 149.69/149.69/149.74 Hz, and the offset table (0 Hz → ±1, RMS 1.00; −1.5 → RMS 1.80; −2 → RMS 2.24).
- Referee notes: The README says the three predictions are "88.26–88.32 Hz"; the output gives 88.2629–88.3147, so the upper end is 88.31. The argument is partly circular: the README admits the readings supplied the calibration. "Nominal fits best" is a 2-point result, and with integer rounding it is almost forced. The channel/unit selection (36ED, unit 4) was verified against `r.csv` by the script's assertions.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: r.csv rows 16:29:49.907 87 Hz and 16:29:52.406 89 Hz, mean 88. results.txt predicted 88.310/88.315/88.263, rms 1.00/1.80/2.24 for 0/−1.5/−2 Hz. Matches.
- Rigor: Freeze d47b147 first. A table-number correction to the plan is disclosed.
- Location relevance: NONE.
- Dropped threads: None.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
