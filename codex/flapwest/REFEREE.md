# Referee record: flapwest

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** What is the geometry of a "near Western Australian shoreline" criterion (CSIRO 110–124E, 36–18S box): shoreline length and water area within 10/50/100 km of mainland/islands, with a tested distance/land-mask library
- **Headline:** Mainland 7,472 km + islands 2,934 km (1,254 rings); water within 10/50/100 km of mainland 46,804/195,790/373,987 km², either-shore 74,440/250,363/444,475 km²; library validated to ≤11.9 m
- **Numbers rerun or rechecked:** From area.csv (192 samples/deg), length.csv, checks.txt: all table entries match (46,804; 74,440; 27,635(≈27,636); 195,790; 250,363; 54,573; 373,987; 444,475; 70,488); 7,471.7 + 2,934.3 km, 1,254 rings ✓; 96 vs 192 either-shore totals differ ≤0.14% (0.133% at 10 km) ✓; smaller box ✓; checks.txt controls (100,000 land tests, 900,000 threshold decisions, 157,238 segments, max dense residual 11.87 m, dual projection residual 0.0000) consistent with the "≤11.88 m" claim. SHA256SUMS: 17 present OK, 8 absent (raw GSHHG, PDFs, lengths.npy, pts.npy). Not rerun: needs GSHHG raw + C++ build + pyshp/shapely.
- **Notes:** Raw coastline absent so the area/length numbers are only audited for internal consistency and convergence. Strictly a geometry tool: the README is careful that proximity is not a debris probability and that CSIRO's exact reduction/aggregation is unresolved; reading of the CSIRO figure's box (110–200E) is from the PDF (not checked here). Level-1 GSHHG includes small islands/estuaries; 'island extension' depends on that choice.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** area.csv at 192 cells/deg: mainland/either/islands at 10 km 46,804/74,440/27,635, 50 km 195,790/250,363/54,573, 100 km 373,987/444,475/70,488. 20–35S either-10 km 65,719 of 846,741. All match. checks.txt dense residual max 11.87 m.
- **Rigor notes:** Frozen plan first. Tool plus literature reading, carefully scoped.
- **Location relevance:** NONE (tool). Used by flaparrival.
- **Open threads:** None.

## What was excluded and why

- Codex source: `work/flapwest/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- excluded type (.npy): 2
- excluded type (.so): 1
- excluded type (noext): 1
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
