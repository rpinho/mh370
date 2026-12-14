# Referee report: markrepeat

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: How much could assumptions about a repeat 2018/2025 survey pass change the south-vs-north regional comparison, and are two 22 NM-square blanks (C5/C6) imagery gaps?
- Headline: Ranking depends on whether repeat detection is independent or nested (22 NM: +1.105 independent vs −1.611/−2.261 nested, pp, positive favours north); reversal needs 60.45% of the independent effect (91.18% for the 16 NM square); two interior blanks (0.430, 0.398 km²) coincide with earlier C6/C5
- Numbers rerun or recomputed: rasters/shapely stack absent so native.py/union.py/two.py not rerun. Recomputed from regions.csv/threshold.csv (native22 layer): independent −1.644/+0.162/+1.105/+12.666; nested_pair −1.880/−1.702/−1.611/−0.546; nested_all −2.526/−2.351/−2.261/−1.278 all match README table; switch_to_tie 0.6045 (22), 0.9117 (16) ✓; thresholds in threshold.csv 0.4000/0.4397 vs README 40.01/43.98 (last-digit rounding difference only)
- Referee notes: Model-conditional mass differences from illustrative 25% weights; "positive favours north" sign convention is easy to misread. The 22 NM square was chosen post hoc across five flight variants (selection effect admitted). Raster counts (35.3 M / 66.6 M pixels, blanks) and blind-chart counts (102 blue/19 ambiguous) not reproducible here (inputs absent; panels.csv/disputed.csv not cross-checked in detail). Blank-gap interpretation (dropout vs shared blind spot) is explicitly undetermined.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: regions.csv native22/both/all: independent strip −1.644, 16 +0.162, 22 +1.105, outline +12.666. nested_all strip −2.526 ✓. threshold.csv 22: all_to_nested 0.4001, added_to_nested 0.4398 ✓.
- Rigor: Plan/freeze commits before results (877b585 → 134e935). The 22 NM window is an exploratory enlargement (admitted).
- Location relevance: NONE. C5/C6 (≈0.4 km² enclosed blanks, 4.8–5.5 km outside the 2018 shading) are flagged for imagery inspection only.
- Dropped threads: 2018 accepted swaths, imaging times, navigation and infill logs are needed to separate prior from extra coverage. Not public, so blocked rather than dropped.

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.log` ×4, `.npy` ×2, `dir:.git` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
