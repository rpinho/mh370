# Referee record: markbarrier15

## Blind referee verdict: PASS-WITH-NOTES (derived-only)

- Question: Do the GP phase strips (fitted line / halfway) constrain gaps (all-zero footprint) in the sampled neighbourhoods of 18 frames?
- Headline: Only the midlines strongly constrain a wide all-zero footprint (zero cells: line 4.19%, halfway 0.096%, quarter 1.81%, remainder 1.62%). A connected gap can still cross one: a verified thin crossing at 94.2095°E 34.2750°S. Enclosed zero-disk radius ≤42 m inside the 50 m strips. The fitted lines permit much larger gaps (617.75 m at 95.1966°E 33.1780°S).
- Numbers rerun or recomputed: `run.sh` cannot run: the GP raster, `marklines15`, `markfullscan` inputs and a C++ build are unstaged. Recount from the CSVs matches the README. `rates.csv` (denominator 32): eligible 755,920/792,195/1,562,414/9,354,557, enclosed zeros 31,681/763/28,326/151,269, rates 4.191/0.096/1.813/1.617%, ≥100 m 12,677/98/18,862/81,594, ≥200 m 6,480/56/16,139/68,778. Exterior-counted rates 8.465%/0.849%, 8-connected 4.151%. `crossing.csv` 379/0/699/632, and 256/35,093 with exterior. `bounds.csv` max radius 36/42/61 m. `line_points.csv` id 9: 621.755 − 4 = 617.755 m. `fine.csv` frame 16, component 653150 at along 3731–3733. `checks.txt` 4,096 controls.
- Notes: All the README's table values reproduce from the staged outputs. The raster itself and the labelling cannot be rechecked. "Zero" is an operational definition of missing. The result is a statement about a raster mask, not a physical footprint (stated). The 42 m bound is for 50 m half-width strips only (36 m at 25 m, 61 m at 100 m). Frame choice is a convenience sample. The depletion rank 1/8193 is under a conditional rotation null and the README states that it is not a p-value on the survey. The "all-18 depletion" figure and the exact ranks (0.103, 0.213, 0.170) were not independently recomputed.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: rates.csv id 0, four-connected, denominator 32: line 31,681/755,920 = 4.191%, mid 763/792,195 = 0.0963%, quarter 1.813%, other 1.617%, matching. bounds.csv max mid radius 36/42/61 m for denominators 64/32/16, matching. crossing.csv mid full crossings 0, matching.
- Rigor notes: Plan first (fc6c701). DENSE.md is labelled as motivated by the transect results. 18 frames form a convenience sample, which the README acknowledges.
- Location relevance: NONE (raster mask property). The frame 9 opening (95.197E 33.178S) was later explained by alternate imagery in markframe9.
- Open or dropped threads: None. Frame 9 was followed up in markframe9.

## What was staged and what was excluded

Staged from the study's `src/` folder: 37 files, 621 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `dir ./.git`: hidden/replay clone, VCS, env or vendored
- `dir ./.replay`: hidden/replay clone, VCS, env or vendored
- `dir ./__pycache__`: hidden/replay clone, VCS, env or vendored
- `tmp/edge.so`: excluded type .so (35240 B)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
