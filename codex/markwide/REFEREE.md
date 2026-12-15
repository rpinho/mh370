# Referee record: markwide

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: How many enclosed blank areas of at least 120 m clearance exist beyond the Phase-1 rectangle, under two conventions for zero?
- Headline: 19 enclosed blanks (primary), 17 with DHJ zero treated as present, 16 survive both. Four are new additions (1119, 1120, 1136, 1302).
- Numbers rerun or recomputed: RECOMPUTED from `*_enclosed_refined.csv` and `dhj0valid_enclosed.csv`: 19 and 17 disk-bearing components, all with lower bound ≥120 m. 16 match by location, 4 outside the GP rectangle with coordinates and radius brackets exactly as in the table. 1005 has 1,220,191 candidate cells and `upper_m` empty, as stated. **Not rerun**: `RESULTS.sha256` and `SHA256SUMS` list `.npz` and `.tif` files that are absent, so none of `scan.py`/`census.py`/`refine.py`/`verify.py` can run.
- Referee notes: The count of 19 is conditional on the 120 m and conservative-bracket conventions. The raster-to-component step is unverifiable here. The README's "clean clone reproduced all 19 output hashes" cannot be confirmed from the package. The README correctly says 1005's 1.2 M cells are an artefact superset, not an area. The cross-check against the "outer" study is in another folder and was not checked.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: primary_enclosed_refined.csv has_disk = yes: 19, of which inside_gp 15. dhj0valid: 17 (15 inside_gp). summary.json shows 0 unresolved components. Matches.
- Rigor: Plan 8d409fa first. The first labeling run crashed. The replacement was cross-checked on 4,096 masks, and the independent grid (markouterref) agrees.
- Location relevance: NONE by itself: display gaps are not unsearched seabed.
- Dropped threads: Alternate-only 1,220,191-cell enclosure (1005) was left untested because it is too big for one rectangle. Not done since.
- Added note: Ledger dropped thread: the alternate-only 1,220,191-cell enclosure (1005) was never screened.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.
.npz/.tif raster inputs and tmp/ scratch not staged.
Scrub: a local interpreter path in replay.sh was replaced with `<local>/...`.

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
