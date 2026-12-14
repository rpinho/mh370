# Referee record: markwindref

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: How much does the latitude estimate from a debris-drift fusion depend on windage class choices, time rules and noise?
- Headline: Mean latitude ranges 26–35°S depending on settings (original forward B 32.41°S, pooled 34.66°S). The result should not select a narrow search zone.
- Numbers rerun or recomputed: RECOMPUTED from `nodes.csv` and `sensitivity.csv`: the 9-row table (mean, SD, highest node, 35–40°S weight) matches. Seed highest nodes 40/33/28/38/36/32 and 13.9–82.4% match. Floor sensitivity 29.66→34.64 (single) and 34.51→34.83 (pooled) match. Time weights 29.2–39.7% match. `controls.json` (MAE 2.635 vs 5.237, r = 0.830, 46.3% within 2°) matches. **Not rerun**: `raw/` (fields, `original_command.txt`) is absent, so `simulate.py` cannot run.
- Referee notes: The numbers are consistent with the stored profiles. The input fields were not provided, so the "recompute from raw" claims are unverified. The README repeatedly says the one-degree scores are not a location. That is the right reading. The headline is a sensitivity statement, not a localisation.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: Recomputed from nodes.csv: B 32.41/4.65/33.0% on 35–40°S. No-flaperon 33.24/4.82/41.4%. No-C1 33.36/4.97/42.5%. sensitivity.csv seed modes 40/33/28/38/36/32. Matches.
- Rigor: No PLAN (3 commits in 2 min). It is an audit, not a prediction. Controls: 4,096 synthetic catalogs, MAE 2.6°.
- Location relevance: WIDENS: the drift evidence does not pin latitude within ~±5°, and the peak node is seed noise.
- Dropped threads: Recovery/selection (effort) model is unresolved, and the README says so. markdriftmix/markdriftscale followed up.
- Added note: Ledger: no PLAN (3 commits in 2 min); it is an audit, not a prediction.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.
raw/, cache/ and cache1000/ (NetCDF/NPZ fields, over 100 MB) not staged.

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
