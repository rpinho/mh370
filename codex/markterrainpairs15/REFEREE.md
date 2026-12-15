# Referee record: markterrainpairs15

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: Can coarse terrain explain joint shadows of the 18 GP4 pairs?
- Headline: Only a few pairs are jointly hidden at 20 m (2 both, 5 one). None at 60 m. Little support for a general explanation.
- Numbers rerun or recomputed: RECOMPUTED from `sites.csv` thresholds: the 6-height table (both/one/neither, "some observer", "all 3 stations") matches for every row (e.g. 20 m: 2/5/11/6/0). The case-pair thresholds (56.89 / 105.15 m; 26.54 / 23.76 m) match `sites.csv` `h1`/`h2`. **Not rerun**: `data/grid01..18.npy` are absent. `replay.sh` also hard-codes a private interpreter path.
- Referee notes: README says "All inputs needed for replay are embedded". That is false here: only `data/pairs.csv` is present, and `INPUTS`/`ARCHIVES` point to files outside the batch. `altitudes.csv` `reg_any` (7,6,3,1,1,1) differs from the README column "Both at some tested observer" (6,6,2,1,1,0). The README column is the optimised-observer count (`best`), not the terrain-variant count. That is correct but easy to misread. Control-tail percentages (13.3%, 13.7%, 2.69%) were not recomputed.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: sites.csv recompute: both hidden at 10/20/40/60/80/120 m = 3/2/1/0/0/0. Exactly one = 8/5/2/1/1/0. Best observer = 6/6/2/1/1/0. All match the table. summary.csv relief_both tail = 0.225 (README says 22.5%).
- Rigor: Frozen plan 8ecdae5 precedes extraction and results. Two seeds. Says plainly "no claim of significance".
- Location relevance: NONE.
- Dropped threads: None stated beyond real sensor poses, which are unavailable.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.
18 terrain grids data/grid*.npy not staged (raw data).
Scrub: a local interpreter path in replay.sh was replaced with `<local>/...`.

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
