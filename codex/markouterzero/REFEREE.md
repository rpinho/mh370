# Referee record: markouterzero

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Are DHJ display zeros outside GO Phoenix real acquisition or fill?
- Headline: Do not count every unmasked zero as acquired sonar. Site A resembles fill; site B is ambiguous.
- Numbers rerun / recomputed: Not rerunnable (13.3 Gpx raster absent). Recomputed from `hist.csv`, `groups.csv`, `controls.csv`, `sites.csv`: pixel codes sum to 13,321,102,845; zero is 93.25% of the unmasked grid; 148,015 enclosed components (148,019 − 4) holding 728,558 px; 310,440 zero–256 and 1,630,062 zero–positive pairs; 4,068 / 4,096 constant patches; 3,605 / 4,096 in mixed tiles; nearest positive 141.20 and 138.09 m.
- Referee notes: Interpretive on A ("favors a display gap") and B ("ambiguous"), both hedged. The edge-tone bins (1–5, 1–14, ≥250) are exploratory and count pixels multiple times. About one image. No raw ping mask, so cause is undetermined, as the README says.

## Referee FATAL-list items and release flags

- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: hist.csv: 0 = 1,805,566,021 px. Zero share of unmasked = 0.93248 (README 93.25%). Total 13,321,102,845 (match). 0→positive pairs 1,630,062 (match).
- Ledger rigor notes: Freeze fadcb2d. REVIEW.md marked exploratory. Synthetic ambiguity models given as examples, not a fit.
- Location relevance (ledger): NONE (removes evidence that B was searched or unsearched). Sites A and B are markouterref witnesses 350 and 355.
- Dropped threads: A raw ping-validity / mosaic-support mask for DHJ is needed. markdhjnav looked and found none. Still open.


## Excluded from this staged copy

- Directories: `__pycache__/`, `.git/`, `raw/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: .npy (1), (noext) (2) (raw or cached data, images, PDFs, logs, raw web responses).
- Notable excluded data files (SHA256, size in bytes):
  - `tiles.csv` 8d408d9eb4b771e67e23ec3831410ba00b635d6c7ab2386d34eb2943930a1e8d (863,298)
  - `components.npy` 781bb61815932e3d7da28cd553665a5f81375a9319c1b639e36022e104683353 (14,209,952)
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
