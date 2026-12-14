# Referee record: flapleeway

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** In CSIRO's Feb 2017 field-demonstration film and Fig 2.3.1, is the "20° left" applied to the whole leeway vector or only to the extra 10 cm/s increment?
- **Headline:** "Resolves one ambiguity": in the film only the extra velocity turns 20° left (total turns ~10°); mismatch 0.18 cm/s if only increment turns vs 3.17 if whole vector turns; flaperon actually moved differently from both
- **Numbers rerun:** Read from shipped panels.txt/movie.txt (scripts need numpy + ../lib, not rerun): README RMSE table matches panels.txt row-for-row (buoy 8.92/9.55; add10 4.86/4.91; add20 4.31/4.46; both20 4.98/5.23; turn20 5.33/5.77; proxyAdd10 4.71/5.19; proxyAdd20 4.68/5.26; proxyTurn20 5.58/6.25; replica 3.63/3.82; high-wind replica 7.23 vs add20 3.45) ✓; 20° beats 10° on 12/14 rows ✓; day-mean constants 8.08@25.32°, 9.81@23.72°, 9.93@25.15°, 5.71@27.34° ✓; animation numbers (9.53 cm/s @19.25°, total 9.59°, F−U 11.73 cm/s @18.48°, errors 5.74/5.16/2.20, subwindow angles 34.2°→6.1°, leave-out ranges 24.8–40.3° and −0.7–13.0°) ✓. Source film and PDF not shipped.
- **Notes:** **"Resolves" is stronger than movie.txt supports**: movie.txt reports an adversarial pixel margin of +0.363 cm/s at ±1 px, +0.081 at ±1.5 px and **−0.202 (reverses) at ±2 px**, and "under assumed errors upper extra 1.82 vs lower total 1.34 cm/s" — i.e. the 0.18-vs-3.17 preference can flip within plausible digitisation error. methods.md discloses the overlap and the thin 0.081 cm/s joint margin at ±1.5 px, but the README headline/abstract does not. Other caveats: it's 37.5 min of one deployment; with a modelled-wind baseline 20° beats 10° on only 7/14 rows and flips if the multiplier changes 5.2% or four rows are dropped (README states); coefficients fitted in-sample; model code not available so CSIRO's implementation is not verified (README says so).

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** WEAKER
- **Ledger key check:** movie.txt reproduces 9.53 cm/s at 19.25°, gaps 0.18 vs 3.17 (arrows) and 0.48 vs 3.57 (proxy). But the same file's adversarial margin is +0.36 at ±1 px, +0.08 at ±1.5 px and **−0.20 cm/s at ±2 px**, so the ordering can reverse within the ±2 px digitization uncertainty that flapfilmref adopts as its default. The README does not mention this.
- **Ledger rigor notes:** PLAN 8ce6b0a, MOVIE_PLAN e53a6d9. Panel (Fig 2.3.1) results flip with a 5.22% baseline change or dropping 4 rows, and the README discloses that part honestly.
- **Location relevance:** NONE
- **Dropped threads:** Weaker claim: under nominal digitization the animation's model overlay is consistent with rotating only the increment. It is not robust to ±2 px adversarial error. "Establish whether offshore Stokes estimates can replace measured buoy velocity" is stated as next, and no sibling did it.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`, `__pycache__`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 1 x .gitignore.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
