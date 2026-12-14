# Referee record: flapref

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** Do day-30 synthetic drift endpoints identify A vs SE (and 6 sites) when the training model differs from the test model, and how precise must position be?
- **Headline:** A forced-choice classifier scores 98.4% (coarse→daily) yet the correct disk passes a calibrated acceptance test only 3.3% of time (96.7% reject both); six-way accuracy collapses; overlap of A/12062 disks caps accuracy at 60.14%
- **Numbers rerun or rechecked:** No script rerun (solve/classify/bounds/repeat/mixture need ../trials.npz, ../../flapnative inputs, pyproj – absent). Recomputed from CSVs: 4-fold means of scores.csv, acceptance.csv, full.csv, noise.csv reproduce every table cell (e.g. 98.4/96.7/100, 3.3/96.7, 53.2, 69.6, 67.0~67.1, 79.3, 61.3, others avg 41.9, noise table 99.0/99.2 … 52.1/54.9); fold-4 2048 template 70.3%; seed repeat 68.1/85.2; mixture bounds from grid.txt 99.56–99.90 … 55.05–55.41. Overlap formula recomputed: 79.715% (d=3.20 km, r=10 km), Bayes cap 60.14% ✓.
- **Notes:** Simulation-only study, numbers are statements about the authors' own model-to-model transfer, not about MH370; README says so. Raw regeneration impossible here (solver outputs trusted from csv). Native→coarse forced accuracy is 67.0% from the CSV mean vs 67.1% in README (rounding of fold means; trivial). The "excellent classifier … 3.3%" framing is a rhetorical contrast between two different tests (nearest-class vs 95%-conformal distance gate calibrated on coarse data, which by construction rejects a systematic ~9 km shift); it is accurately worded but should not be read as a failure rate of any real method.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** Recomputed from acceptance.csv (4 folds): coarse→daily truth 0.033 / neither 0.967. coarse→native 0.052/0.877. native→native 0.957/0.038. scores.csv forced accuracy coarse→daily 98.4, coarse→native 69.7 (README 69.6).
- **Rigor notes:** Plan frozen before scoring. Synthetic only, and the README says these are not MH370 probabilities. Minor: scores.csv has 5 folds per pair while README says four disjoint repetitions. Fold 4 shifts the average by ≤0.1 pt.
- **Location relevance:** NONE. It shows drift classification cannot separate A from SE (~120 km) at realistic error.
- **Open threads:** The proposed next step was independent contemporaneous drifter tracks with known release and day-30 endpoints in this region. That needs new data and no sibling did it.

## What was excluded and why

- Codex source: `work/flapref/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
