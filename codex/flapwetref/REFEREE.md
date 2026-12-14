# Referee record: flapwetref

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** Independent check of six-hour drifter motion near Réunion when the nearest BRAN cell is dry: is nearest-wet filling informative vs baselines?
- **Headline:** "Matched current dates carry information. Filling a dry node with nearest wet still gives substantial errors"; 108 dry starts/12 IDs: wet 6.35 km vs stationary 7.25 vs persistence 4.98; no robust superiority over simple baselines
- **Numbers rerun or rechecked:** From summary.csv, shifts.csv, drifters.csv, cases.csv (stdlib): every row of the README comparator table reproduces (6.35/7.25/−0.89 [−2.23,+0.24]/6 IDs; 4.98/+1.37 [−0.07,+3.17]/2; 7 d earlier 6.41 vs 7.37 −0.96 [−1.82,−0.07] 8 IDs; 7 d later 6.92 vs 8.15 −1.23 [−2.27,−0.27]; 14 d earlier/later); fix-weighted 4.94/4.87/4.24 ✓; 12 IDs; date rotation mean 7.53 km with fraction_no_worse 0.0004 = 2/5,000 ✓; 133651 wet 15.29 vs zero 17.63 vs prior 5.42 ✓. Consistent with flapwet's independent screen (6.40/7.28/5.04 on the 90 common starts). Scripts not rerun (RAW.SHA/PRODUCTS.SHA and raw inputs not included).
- **Notes:** Inputs absent; extraction (DODS unpacking, GDP) unverifiable here. Wording caveat: "carry information" rests on month-rotation diagnostics that the README itself says are not calibrated p-values, while the headline comparison against stationary has an ID-bootstrap interval spanning zero and persistence beats the nearest-wet fill (only 2 of 12 IDs favour wet). Statement "substantial errors" (~6 km at six hours) is supported. Same 12 drifters/one island, overlapping data with flapwet (not independent evidence).

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** Recomputed from cases.csv (native == dry, ID-weighted): wet 6.35, zero 7.25, prev 4.98, 12 IDs. Exact.
- **Rigor notes:** Preregistered (0170ca5) before opening fields. It agrees with flapwet. Intervals honestly described as conditional on 12 IDs.
- **Location relevance:** NONE.
- **Open threads:** Same as flapwet.

## What was excluded and why

- Codex source: `work/flapwetref/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- excluded type (.das): 4
- excluded type (.gz): 1
- excluded type (.sha): 2
- excluded type (.zip): 1
- excluded type (noext): 32
- `.SHA` checksum lists were added after the first pass (kept).
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
