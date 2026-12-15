# Referee record: markouterprior

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Which prior records, depictions or model outputs already cover the blanks outside the GP rectangle?
- Headline: Index of prior references (e.g. one blank has 12 references; 2022 report symbols all fall in GP). Nothing implies coverage quality.
- Numbers rerun / recomputed: Rerun: `checks.py` (0.8 s), byte-identical to `checks.txt`. Recomputed from `maps.txt` and `index.txt`: AGY 570.1013 vs 570.1 km², 523 components, 94.273 km²; ATSBmap 819.357 / 398.765 km², 24 representatives, 11 conservative; deep tow 41 / 10 / 4; 492 of 523 positive; overlap 50.726 km².
- Referee notes: `outer.geojsonl` and `polygons.csv` are absent. The "12 references" count was not recomputed. Descriptive, with third-party reconstructions that share upstream data (stated). The point-in-polygon tests classify the representative point only, which the README notes.

## Referee FATAL-list items and release flags

- Claim(s) with no supporting output file in this folder, read as unverified: the "12 references" count.
- The study text contains a restriction, "Internal local use only", that conflicts with publication. Owner decision needed before release.
- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: verify.txt "outer1 conservative common blank cells 34228". image_refs.csv C13 nearest positive 160.35 m (README 160.35).
- Ledger rigor notes: Freeze a4d459f before comparison. 4,096-control topology checks.
- Location relevance (ledger): POINTS-TO the same recurring enclosed blank near 37.94S 87.83E (see markouterref 373). It is an imagery gap only.
- Dropped threads: Global enclosure of the C12/C13 corridor is "unresolved" (clipped connection). Not followed up.


## Excluded from this staged copy

- Directories: `__pycache__/`, `.git/`, `tmp/`, `.replay/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: .geojsonl (2), (noext) (1) (raw or cached data, images, PDFs, logs, raw web responses).
- Notable excluded data files (SHA256, size in bytes):
  - `polygons.csv` 8bae0a1b7a9f781145b3a4419ad279c8fed8d3077967f87464c05c095325ff36 (3,054,994)
  - `repair_large.geojsonl` 5c1f468bd3ecb849798db03592d4e43f46db9152edaef7b06f22fb7daef2d89b (81,467)
  - `outer.geojsonl` 983d6d12359b99448d37625efad36fbfed28a9ac6ea72f37c8d0e7ae0363f936 (9,506,750)
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
