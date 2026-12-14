# Referee record: marklineobs

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Is there an authenticated M167 navigation, swath or QA acceptance record for the 2018 AUV work?
- Headline: None recovered. Cannot establish presence or absence of a search anywhere.
- Numbers rerun / recomputed: Recomputed from `result.txt`: 3295 and 62 register rows, 3 and 6 matching, 5 MH370 layers, AUV zip 714,618,713 B, 3000 / 12000 label tests. Replay needs `gp.zip` (absent).
- Referee notes: A null status claim, worded cautiously. The 100 URL/status receipts, the archive.org fetches and the live-catalog states are not in the folder, so those web claims are time-bound and unverifiable here. The inner AUV file is named "2015-2017" yet is treated as the Phase 2 2018 product; the README does not explain this. The raster payload was not CRC-verified (the README says so).

## Referee FATAL-list items and release flags

- The study text contains a restriction, "No publication", that conflicts with publication. Owner decision needed before release.
- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS (negative archival)
- Ledger check: Freeze e5647b9. README counts 3,295 + 62 = 3,357 register records (commit message says 3357). AUV nested ZIP member is 714,618,713 bytes inflated and holds one BigTIFF + a 46-byte pointer to GA 120969.
- Ledger rigor notes: Scope frozen first. Clear that access failures prove nothing.
- Location relevance (ledger): NONE.
- Dropped threads: (1) NCI File_Links.txt manifest (432 MB listing) returned 429 and was never retried. (2) NCI says the decommissioned Phase 2 raw collection is "available on request", but no request was made. Both need Ricardo's decision (contact rule).


## Excluded from this staged copy

- Directories: `.git/`, `raw/`, `.replay/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: (noext) (1) (raw or cached data, images, PDFs, logs, raw web responses).
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
