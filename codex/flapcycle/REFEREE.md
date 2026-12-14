# Referee record: flapcycle

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Do BRAN2023 / HYCOM currents predict the displacement of one Argo float (1901793) during five short GPS surface intervals south of Réunion (Jun–Jul 2015)?
- **Headline:** Models do slightly worse than leaving the float in place (0.231/0.225 vs 0.212 m/s); each model did better at true times than at all ten ±1–5 day shifts; timing result weakens under date exchange; no beach/MH370 inference
- **Numbers rerun:** Stdlib recompute from detail.csv/shift.csv/shuffle.csv: mean vector error BRAN 0.231, HYCOM0/2/4 0.2247/0.2328/0.2360, stationary 0.2119 ✓; distance errors 172.4/170.0/175.2/177.4 vs 160.1 m ✓; better-than-stationary 2/5, 3/5, 3/5, 3/5 ✓; date-exchange ranks 57/120, 30/120, 40/120, 45/120 ✓. OUTPUTS.sha256 all OK; INPUTS.sha256 data/* absent. Scripts (compare/stress/control) not rerun (need numpy + netCDF).
- **Notes:** **Headline overstates the shift result**: true-time error beats all ten shifts only for BRAN (0.2310 vs best-shift 0.2367) and HYCOM 0 m (0.2247 vs 0.2251, a 0.0004 m/s margin). For HYCOM 2 m and 4 m (0.2328/0.2360) a shifted date does better (best shift 0.2241/0.2239), so "each" model does not hold for all HYCOM depths. Even where true, margins are 0.4–2.5% of the error and the mean over exchanged dates (BRAN 0.203) is lower than at true dates — i.e. no demonstrated timing skill. n=5 intervals from one float with ~60 m–scale GPS/endpoint uncertainty; HYCOM "higher-frequency" label is the author's. Conclusions are correctly hedged elsewhere.

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** From detail.csv: BRAN per-cycle errors average 0.2310 m/s, stationary mean of observed speeds is 0.2119, and BRAN beats stationary on cycles 26 and 27 only (2/5), all as in the README. summary.csv shifts_as_good is 0 for BRAN and HYCOM0 (1 for HYCOM2, which the headline does not cite).
- **Ledger rigor notes:** PLAN 84610aa was frozen after seeing positions but before the model. One float, 5 events, about 60 min of surface time in total. The README notes the reversed-phase tide control scores best (0.210), which is honest.
- **Location relevance:** NONE
- **Dropped threads:** None.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 8 extension-less raw/cached data chunks.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
