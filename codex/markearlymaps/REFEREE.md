# Referee report: markearlymaps

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** Do the 5 grid blocks (39,8; 43,8; 45,9; 44,9; 46,9) lie on pale-green coverage shading in Malaysia's early weekly search-report maps (weeks 2, 5, 7, 8; Feb-Mar 2018)?

**Headline.** 0/25 cell centres of each block are on shaded cells in all four maps; nearest shading in report 8 is 21/21/37/39/37 km. Cartographic symbol only; no inference about swaths or unsearched seabed.

**Numbers rerun or checked.** Not rerunnable: all 5 SHA256SUMS inputs (page JPEGs, master grid, env) absent; results.csv/fit.txt are not hashed. Checked results.csv: all 20 map x block rows have center_hit=0, hits25=0; week-8 nearest distances (px x km/px) = 21.4/20.7/36.7/39.3/36.8 km; closest sampled cell 13.45 px; fit.txt LOO RMS 0.39-0.89 px, max 1.727 px. All match README.

**Referee notes.** Result is a raster-colour classification of a cumulative map, with 0.4-0.9 px registration error and ~0.9 km/px. README explicitly limits it. The week-2 and 5 maps show shading 70-130 km away, so the "0 hits" in early maps is trivial there; the informative maps are 7 and 8. Rerun from images needed for full confidence.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: results.csv report 8: centre_near_px 21.93 x 0.976 km/px = 21.4 km for (39,8), 20.7 km for (43,8), 36.7 km for (45,9). This matches the 21/21/37 km table. hits25 = 0 in all 20 rows.
- Ledger rigor notes: FREEZE 593201e came 2 min before results. Registration LOO RMS 0.39-0.89 px. Robust to colour thresholds and ±6 px shifts. The charts are about 0.9 km/px cumulative cartoons, which it admits.
- Location relevance: NONE. Absence of shading on a coarse map does not mean unsearched.
- Dropped threads: Mission records for the blocks. markoperator and markbacktest touched this, but no authenticated AUV logs exist.
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.

## What was staged and excluded

Staged from the study's `src/` folder: 7 files, 12,168 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `__pycache__/`: excluded dir (vcs/cache/replay clone)
- `.git/`: excluded dir (vcs/cache/replay clone)
- `7-33.jpeg`: type not published (.jpeg), 46,426 bytes
- `8-36.jpeg`: type not published (.jpeg), 38,449 bytes
- `5-33.jpeg`: type not published (.jpeg), 38,322 bytes
- `master_grid_2x2nm.npz`: type not published (.npz), 846,495 bytes
- `.gitignore`: type not published (no ext), 13 bytes
- `2-5.jpeg`: type not published (.jpeg), 34,015 bytes

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
