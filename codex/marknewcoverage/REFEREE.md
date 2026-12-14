# Referee record: marknewcoverage

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Do points A and B lie outside the mapped Phase 2 and 2018 coverage?
- Headline: A and B are outside all three tested Phase 2 layers (zero overlap of the 10 NM disk); B clips the 2018 map edge; no vessel fixes in either disk.
- Numbers rerun / recomputed: Rerun: `audit.py` (3 s). Phase 1 includes A (39.53%) and not B; DHJ and GoPhoenix overlap 0; trace Site 2 edge 58.88 km (A) and 12.44 km, 7.50% (B); ±3 km stress 0.994–16.785%; synthetic area error 2.5e-7. All match the README.
- Referee notes: Only two of the three Phase 2 layers are present: the deep-tow `phase2_sss` GeoJSON and the `.js` vessel series are absent. "Outside all three" and the 3,182 / 2,211 / 1,055 no-fix counts cannot be checked. `chart.py` needs `u18.pdf` (absent), so the 62.6 / 15.0 km and 4.9% figures are not reproduced. Wording overreach: "residual 0.15 km excludes cartographic error" (a fit residual on 8 marks cannot exclude map error, and the README itself says all estimates share one map).

## Referee FATAL-list items and release flags

- Claim(s) with no supporting output file in this folder, read as unverified: "outside all three Phase 2 layers" (two layers present), 62.6/15.0 km outline distances, 4.9% overlap, vessel-fix counts.
- Wording the referee judged stronger than the numbers: "0.15 km residual excludes cartographic error".
- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS (wording nit)
- Ledger check: record.log: Site 2 chart edge 62.6 km (A) and 14.96 km (B), disk 4.92%. Trace 12.44 km, 7.50%, stress 0.994–16.785%. Ship fixes 390+921+951+920 = 3,182 and 561+795+855 = 2,211 (match).
- Ledger rigor notes: Freeze b9079dc. Overclaim: "affine residual 0.15 km, which excludes cartographic error". A fit residual cannot exclude a map-maker's error.
- Location relevance (ledger): POINTS-TO A 32.64S 97.35E as having no public sonar coverage on record (it is the "north" disk in markleverage/markoverlap). This is not evidence the aircraft is there.
- Dropped threads: Separate AUV coverage layer "remains unresolved". No later study found an AUV polygon.


## Excluded from this staged copy

- Directories: `.git/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: .js (8), .pdf (2) (raw or cached data, images, PDFs, logs, raw web responses).
- Notable excluded data files (SHA256, size in bytes):
  - `sc2.js` a292b95a9aa9cb7c6dbb94c4f1987ccc05eba228a9215ebed24de4bbfb15b1c9 (52,331)
  - `phase2_sss_deeptow.geojson` 4ca5a992291f82ff7a7acca34f55ffe4e86c068e0066f4f1fc29440f67134aa6 (6,600,246)
  - `sc3.js` 9f953f670222b5bca755f5fc2a6c6a9d1d9c5e0c762145d4e9c7b64a93ccec04 (55,878)
  - `phase1.js` 54efcdc5e6196da3f618d0dc9ac1cef87d7347241d618d9da2f3d8751918d40a (32,928)
  - `tracking.js` 70bd89e87a122e8f2430e3537830b4a243be7e198116feaaeac63937df82d4a3 (62,528)
  - `phase2.js` e2dc0a50476bb3a7fcb68132ec3152c4e09a2801ee2cd0dba65a6629200430a5 (46,550)
  - `u18.pdf` 48421a60fad43a7bb5d5bc7cc3d3d03c454af9d151de7fcb69f013011b5f99ac (868,371)
  - `phase3.js` 474a90f05801bc7d06c54168ede7bb2eb1817915daa37e9b384e4fa1910fd4a9 (49,852)
  - `sc4.js` e3611f100979cd094095e75c9a519a101abefe61314c8e3221a5608e2eb4e233 (52,649)
  - `motMarch.pdf` 52074c356856fc14e72fff7a8d4856c2e458129fb56e33cf90a44f7adea8ef5a (282,576)
  - `sc1.js` 9f31099ff4aa7a3f24b0f856f0cd7caf12098b15803161db592a8e668625fde4 (22,400)
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
