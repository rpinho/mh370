# Referee record: markmapblind

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: How many grid centres show shading in the six Malaysian 2018 operational maps?
- Headline: 4,755 of 47,300 centres strongly shaded on at least one May map; 4,299 if all four variants agree; blue gives no assurance of non-search.
- Numbers rerun / recomputed: Not rerunnable (PDFs and grid npz absent). Recomputed from `results.json` and `checks.json`: all table rows (main, wide, hue, affine), 47,300 total (20,673 + 4,358 + 17,514 + 4,755), overlap 761, April-to-May 1,522 carried over, area sums 76,071 km².
- Referee notes: "4,299 all four agree" appears in no shipped output. `coverage.npz` is absent and `run.py` does not compute it. Registration rests on hand-picked graticule points; some rows were inferred (Site 3 latitudes). The area check is ~14% below the reported total (README: unresolved). Descriptive counts only, and it says so.

## Referee FATAL-list items and release flags

- Claim(s) with no supporting output file in this folder, read as unverified: "4,299 if all four variants agree".
- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: results.json counts by day [20673, 4358, 17514, 4755] for 2018-05-27. by_panel u18 s1–s4 shaded 1711/936/2108/0 (README matches). Affine 4745, overlap 760 vs README 761 (the README uses the primary overlap).
- Ledger rigor notes: Freeze 065df28 and fada01f before grid evaluation. Held-out graticule RMS 0.37–1.37 px. Site 3 latitude rows inferred from continuity.
- Location relevance (ledger): NONE directly. Note: Site 4 (~18,000 km² shaded) has almost no overlap with the 47,300-cell master grid, and Sites 1–3 green area is ~14% below the reported 88,200 km².
- Dropped threads: The reason for the 14% area shortfall is unresolved. Using all embedded maps (updates 1, 3, 11–17 are missing from the archive) was not attempted.


## Excluded from this staged copy

- Directories: `__pycache__/`, `.git/`, `tmp/`, `raw/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: (noext) (1), .npz (1) (raw or cached data, images, PDFs, logs, raw web responses).
- Notable excluded data files (SHA256, size in bytes):
  - `coverage.npz` 8ae7b0ba87c56dfa7a870904b37ae46c02f67df25a0214be5813e7acd19e8904 (1,484,987)
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
