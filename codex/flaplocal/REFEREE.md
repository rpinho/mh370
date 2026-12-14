# Referee record: flaplocal

## Blind referee verdict: PASS

- **Question:** Using 9 historical undrogued drifters starting within 50 km of the reference point FD0078 (BRAN2023-era), which ocean model (BRAN2023 vs HYCOM, + 1.2% wind) predicts 15-day displacement better?
- **Headline:** BRAN2023 smaller error on 6/9 buoys, 4/5 years, paired median advantage 44.72 km; excluding two 12-h-HYCOM runs → 3.21 km; no-wind reverses winner; neither model selectable for March 2014
- **Numbers rerun:** Stdlib check of summary.csv/years.csv/shuffle.csv: n=9, HYCOM/BRAN/fixed medians 129.31/82.56/138.04 km, BRAN wins 6, year wins 4/5, paired 44.72 km ✓; gap6 (n=7) 108.79/82.56/166.19, 4 wins, 3.21 km ✓; zero wind: BRAN wins 4/9, 1/5 years, paired −13.45 km ✓; 3%: BRAN wins 7/7, stationary median 98.1 < both models ✓; sign-flip 0.1055 / year-level 0.3125, year median 9.11 km ✓; March single case 391.85/199.57/87.59 ✓; BRAN2020 rows (26: 95.32 vs 100.44, 14 wins, 8/16; 23: 86.57 vs 98.79, 11 wins, 7/15) ✓; shuffle: 8 of 8,192 reach the observed BRAN median ✓. inputs.sha256 (237 cached nc files) absent and run/score/controls scripts not rerun (numpy, rk.so, raw absent).
- **Notes:** Wording is conservative and matches numbers: the "44.72 km advantage" appears in the headline but is immediately qualified (3.21 km after dropping two runs; sign reverses without wind; 6/9 equals the shuffle-null median 6/9). Reader should note n=9 buoys over 5 years (none in 2014; one March case), so nothing about March 2014 follows; 'BRAN beats HYCOM' is partly a time-sampling effect (12-h HYCOM intervals). Spatial/weather clustering and shared assimilation limit exchangeability (stated).

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** Recomputed paired median from predictions.csv: BRAN23 n=9 44.72 km, 6 wins. Gap ≤6 h n=7 3.21 km, 4 wins. BRAN20 all years n=26, 14 wins.
- **Ledger rigor notes:** PLAN 095d29b comes before results. 40402ac and 59ccfd1 were added before scoring. The sign-flip and shuffle checks are described as descriptive, not significance.
- **Location relevance:** NONE
- **Dropped threads:** None.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 1 x .gitignore, 1 x .so.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
