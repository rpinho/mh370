# Referee record: markterrain

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: What do the 150 m shipborne depth-grid terrain statistics say about 10 mapped gaps and fixed-depth assumptions?
- Headline: The grid is too coarse to settle acoustic shadows. Terrain breaks a fixed-depth assumption on some lines. One ±5 m paired bump at every site can block a ray.
- Numbers rerun or recomputed: RECOMPUTED from `rough.csv` and `individual.csv`: relief, slope and depth table match. From `rays.csv`: 80 m slant failures are 6–18 (view 0, site 9 only) and 5–30 (view 1, sites 1, 2, 9), zero at 20 and 40 m. Matches. **Not rerun**: `SHA256SUMS` lists `ga.blocks` and `gp.blocks`, which are absent, so every script that imports `setupgrid.py` fails.
- Referee notes: Raw elevation blocks are missing, so the terrain-to-ray step cannot be reproduced here. The README claims "offline replay checks every retained block", which is false for this package. Claims rest on stored CSVs. The wording is well hedged ("no reliable shadow frequency follows"). The "max required height" column was not independently derivable.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: rays.csv bi/0/0, view 0, 20 m: worst_best_H = 0.86, 2.82, 2.58, 0.68, 2.33, 1.69, 0.97, 1.32, 1.51, 4.70 (matches table). Max worst_any_H = 8.27. View-0 slant fails at 80 m range 6–18 over 15 variants, site 9 only. View 1 gives 5–30 (sites 1, 2, 9). N = 30,378. All match.
- Rigor: PLAN a61c312 precedes results. Grid-preserving ±5 m bump counterexamples are a good honesty control. Confidence statements are calibrated.
- Location relevance: NONE: it neither clears nor flags the ten gaps.
- Dropped threads: The decisive data (QC'd sonar footprint, AUV nav/depth trace, finer bathymetry) are named but not public. No later study obtained them. Open but blocked.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.
Raw terrain blocks ga.blocks (2.7 MB) and gp.blocks (8.1 MB) not staged (raw data).

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
