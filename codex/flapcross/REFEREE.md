# Referee record: flapcross

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Can a ship-motion (ADCP-type) correction K, fitted on ship turns/stops in the FNCM Nov 2014 voyage, reduce the eastward discrepancy of measured currents vs BRAN west of Réunion?
- **Headline:** K = 1.01529+0.02769i (gain 1.01567, 1.562° cw) from 55 transitions/20 days; halves mean eastward discrepancy vs BRAN; improves 13/13 opposite-pass pairs; not for surface debris
- **Numbers rerun:** **Reran in stdlib** (complex zero-intercept regression on events.csv, width 7/gap 3/52–532 m, 55 events, 20 days): K = 1.0152907+0.0276877i, |K| = 1.015668, angle 1.5621° — exact match with README and sensitivity.csv. Also matched: day-bootstrap CIs (sensitivity.csv 0.01329–0.01729, 0.02477–0.03027 → 1.0133–1.0173, 0.0248–0.0303 ✓), null_ge = 0, day-withheld 0.187→0.064 & 48/55 (scores.csv), late 35/41, model_calibration 0.149, cross 13/13 0.334→0.081 (cross_withheld_2000 0.0813), 8/8 within 250 m 0.338→0.084, transfer.csv near-east −0.117→−0.031, error vs BRAN −0.154→−0.068 (56% reduction). OUTPUTS.sha256: all present files OK; INPUTS.sha256 raw files/ship.npz absent so inputs not re-verified. collect/fit scripts not rerun (netCDF raw absent).
- **Notes:** "Halves" is supported (−0.154 → −0.068 m/s, 56%), but only on 154 near-field samples from one passage. Caveats: (1) title "ship motion explains" is causal; README itself says navigation/processing/hydrodynamics/ocean variability are confounded — the fit shows only a linear ΔU_meas vs ΔU_ship relation. (2) Crossing pairs sit at the same turns/stops (e.g. 4 Nov 21:48–22:16, same as a calibration event) and have large

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** Recomputed K from events.csv (w=7, g=3, 52–532 m, 55 transitions, 20 days): 1.015291+0.027688i, abs 1.01567, 1.562°, exactly as claimed. scores.csv cross_withheld_2000: 13 pairs, 0.3337 → 0.0813 m/s, 13/13 improved.
- **Ledger rigor notes:** The README admits the 52 m comparison was seen before this test and that thresholds were exploratory. Pairs are clustered on one cruise. Does not overclaim ("do not apply to debris").
- **Location relevance:** NONE
- **Dropped threads:** None.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 1 x .npz, 98 extension-less raw/cached data chunks.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
