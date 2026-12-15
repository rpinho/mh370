# Referee record: markpassref

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Do the Armada surface tracks enter three grid blocks?
- Headline: (39,8): six fixes, 27.68 NM of interpolated track inside, four visits; (43,8) and (45,9): zero, nearest edges 2.36 and 1.67 NM.
- Numbers rerun / recomputed: Not rerunnable (`input/` KML and master grid absent, so the `cmp audit.txt reproduced.txt` check cannot run). Recomputed from `audit.txt`: 6 fixes, 27.6781 NM, 5.1119 h, 0.85 / 0 NM; 8.96 / 2.36; 8.26 / 1.67; 10.81 NM; 2.81 vs 8.40 NM with start labels; excursion speeds 8.00 / 11.19 / 10.52 / 24.72 kt; 5000-trial controls.
- Referee notes: The "nearest ≤5 kt interval to edge" values (0 / 16.20 / 10.81) are not all visible in `audit.txt` (10.81 is, 16.20 was not located). Third-party hourly KML. Gaps leave room for unseen excursions (stated). No sonar inference.

## Referee FATAL-list items and release flags

- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: audit.txt: nm 27.6781 (quadrature 27.659), shortest excursion via edge 8.0036 / 18.2878 / 24.7233 kt (README 8.00/18.29/24.72). OI2526 mean 0.425421 with 18 nonzero cells at (39,8), 0 at the others.
- Ledger rigor notes: Single commit, no plan, but descriptive. Arrive/depart label check is good (end labels within 0.10 kt).
- Location relevance (ledger): NONE (surface tracks don't measure sonar).
- Dropped threads: None.


Ledger points added where the blind referee did not flag them:

- Ledger: no plan or freeze; a descriptive audit, not preregistered.

## Excluded from this staged copy

- Directories: `.ruff_cache/`, `__pycache__/`, `.git/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: (noext) (1), .kml (6), .npz (1) (raw or cached data, images, PDFs, logs, raw web responses).
- Notable excluded data files (SHA256, size in bytes):
  - `input/ARMADA 78 06 - MH370-CAPTION.net.kml` 52f733ade07c90553136a63ac47ce330c3ee8b3a0da8081fa61137ff5da4c8f6 (139,935)
  - `input/ARMADA 86 05 - Phase 3 - MH370-CAPTION.net.kml` c4d37a71cd2486cded31b141c681430cc4780324041baf4d3d67e72be16e095a (198,306)
  - `input/tracking_MH370-CAPTION.net.kml` 8687b57a611553783a5272f38febbc08c71165ce6c13953df1a1c820b5c66e3e (242,936)
  - `input/master_grid_2x2nm.npz` a853e0485bfe7bedbe59a33f8e162a49e663ca1d487d5123ce19ea178bc6a7d5 (846,495)
  - `input/ARMADA 78 06 - Phase 1 - MH370-CAPTION.net.kml` 7a66966c07d74fb612bc20bb074082f053adece828c404da57a36c58292c6217 (101,149)
  - `input/ARMADA 78 06 - Phase 2 - MH370-CAPTION.net.kml` 79c1d89869a6988e8bf8165a0433d4642e53909a17d071b616d8da608c1d53d0 (139,936)
  - `input/doc.kml` dafa767f03419ccf482c2d338702c9f8c9e05ac0e950fdb53f416fe0c39018ab (71,064)
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
