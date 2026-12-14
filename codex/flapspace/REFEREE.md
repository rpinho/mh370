# Referee record: flapspace

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** Is the March-2014 POC rise in the Tetrick box (89–94E, 37–39S) a region-wide pattern vs neighbouring boxes and other years?
- **Headline:** 2014 mean 90.83 mg/m³ is 48.70% above median of 20 other years; largest increase among 26 eligible boxes; increase extends over neighbours (median 30.13% vs 1.63% farther); contiguous boxes/years not independent
- **Numbers rerun or rechecked:** Recomputed from summary.csv, boxes.csv, scan5.csv, scan1.csv, matched.csv, controls.txt: the whole README table (45/37/26/12 boxes; 44.55/48.70/48.70; ranks 1; neighbour medians 26.02/26.02/30.13; far 1.39/0.82/1.63; excess 14.71/18.00/n.a.) ✓; 7 neighbours/18 far ✓; 5 series highs ✓; compact rank 4 of 21 and 19 of 462 ✓; exact-R2022.0 first of 18 ✓; matched 48.90% first of 20 ✓; scan5 original box rank 7 of 214, best 87–92E +55.94% ✓; scan1 256 tiles, best 93–94E/35–36S +93.51%, all ten tiles of reference have series rank 1 ✓; controls 4096 each passed; shuffle: 247 of 4096 top by change, 0 neighbourhood ≥5 firsts ✓. Scripts not rerun (SHA256SUMS: all 66 raw records absent).
- **Notes:** Raw NASA data absent; only derived CSVs audited (mean 90.832 here = equal-pixel mean; flapprior's 90.835 is latitude-weighted, consistent). The "increase extends across a region" headline is worded more firmly than the post-hoc scans support: the original box is only 7 of 214 sliding windows and the strongest 1°×1° tile is outside it – README discloses this but the lead sentence should carry "descriptive, post-hoc box and date selection". The 50%-screen contrast with 8 neighbours is unavailable; nothing is inferential.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** Recomputed from boxes.csv (id 22, ≥50% coverage): 20 reference years, 2014 = 90.832, +48.70%. Only 2020 fails coverage (1,318 px). Runner-up 2022 = 76.31.
- **Rigor notes:** Plan frozen first, but 2013/2014 values were known. The prespecified 8-neighbour contrast has no primary estimate (SW neighbour failed coverage), and the README says so. Window scans are post hoc and labelled so.
- **Location relevance:** NONE. It argues against a point source: the anomaly is regional, and its maximum lies outside the box (93–94E 35–36S tile +93.5%).
- **Open threads:** None beyond the shared optical thread (cause of the regional anomaly is unexplained).

## What was excluded and why

- Codex source: `work/flapspace/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
