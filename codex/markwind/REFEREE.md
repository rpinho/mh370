# Referee record: markwind

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: Does using lower-level (1000–400 hPa) weather change the first-ranked grid cell of an upstream glide-search map?
- Headline: The original first square moves to 22nd. The new leader is 186.36 km from the old one, while individual endpoints move a median of about 5–6 km.
- Numbers rerun or recomputed: RECOMPUTED from `map.csv` and `diff.csv`: rank 22 and 186.36 km for seed 0 (wind, glide, R2 and R1 at 8 and 32 layers). Medians 5.41/6.57 km and p95 13.45/11.19 km, wind-only 5.15/6.35, temperature-only 0.53/0.59, step 0.07 all match. Overlap of 4 of 10 squares matches. **Not rerun**: `INPUTS.sha256` points at `../../markgrid`, `../../markrecovery` and others, absent.
- Referee notes: **Caveat for seeds 1–4.** In `map.csv` the baseline replay (`*_source8`) already puts the "original leader" at ranks 17, 36, 5 and 34, not 1, and the leader is already 38–227 km away. Only seed 0 reproduces the original leader at rank 1. So the quoted ranks "27, 65, 2 and 12" for the other seeds mix pipeline differences with weather effects, and the README does not say so. The sentence "Three of the four other seeds keep their own leaders at 32 layers" contradicts `map.csv` if read literally (none keep rank 1). It seems to mean the new leader is stable across layer and product changes. The headline is true for seed 0 only.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: map.csv seed 0: wind8/R28/R232/R132 delta_km 186.36, original_rank 22, overlap 4. Seeds 1–3 at R232 ranks 27/65/2. diff.csv source replay median shift 0.0003 km (sanity). Matches. Also: temperature-only already moves the leader 186 km (rank 2), which shows how fragile it is.
- Rigor: Plan 403f702 is 3 min before. Clean replay.
- Location relevance: WIDENS: the earlier grid "best square" is not robust to the weather input. It should not be used as a point estimate.
- Dropped threads: Plan's "propagate continuous terminal alternatives separately" was only partly done (markflowpath).
- Added note: Ledger: temperature-only already moves the leader 186 km (rank 2), which shows how fragile the leading square is. The referee's seed 1–4 baseline caveat is not in the ledger; both stand.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.
.npz weather inputs and replay.log not staged.
Scrub: a local file link in README.md was replaced with `<local>/...`.

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
