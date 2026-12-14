# Referee record: markleverage

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Which disputed 2018 records could flip the north-minus-south ranking?
- Headline: Review the disputed part of a 22 NM square at 34.26257°S, 93.98211°E. It is the smallest moving square that favours north in all five designs, even with unfavourable remaining signs.
- Numbers rerun / recomputed: Not rerunnable (`../../markgrid`, flaphold env, logs absent). Recomputed from CSVs: decomposition sums to +14.286 pp; strip −1.610 and outline +12.676; minimum.csv (2695/45/3 units etc.); windows.csv (878 and 1593 km²); bootstrap [−0.140, 0.539] and [0.801, 1.442]; chart_bounds (south at 3 px for tol 20/40/60; fails at 4 px for 40/60).
- Referee notes: The 22 NM window comes from a post-hoc "exploratory common window" (code comment: the frozen single-scenario witness "proved fragile"). The "smallest" search is only over square side at the 25%/25% mix, on the model's own grid. The result assumes the outline-only area would really have added the modelled 2018 detection. The bootstrap covers Monte Carlo noise only. No records were obtained. Says "records-review area", not a location.

## Referee FATAL-list items and release flags

- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: decomposition.csv contributions +14.535 −0.005 −0.061 +0.012 −0.200 +0.005 = +14.286 pp (README +14.286). Strip −1.610, outline +12.676 (bootstrap.csv). minimum.csv: 2695 samples / 370 km², 45 cells, 3 blocks; uniform tie 13.878%.
- Ledger rigor notes: Freeze f2c5efd before leverage calc. Window chosen on a 2 NM grid by search, so it is selected by construction. Bootstrap for the 16 NM flip [−0.140,+0.539] straddles zero, which the README states. Chart pixel check: 0/546 green.
- Location relevance (ledger): WIDENS. Shows the regional ranking depends on whether one ~1,600 km² strip near 34.26S 93.98E was really re-surveyed in 2018.
- Dropped threads: Site 1 AUV dive nav, sonar on/off and accepted swaths for 2018 were "not requested or obtained". Still not done (marklineobs, markmaptruth, markoperator found no records; no contact made).


## Excluded from this staged copy

- Directories: `.chart/`, `.git/`, `tmp/`, `.replay/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: .log (3), .npy (2), (noext) (1) (raw or cached data, images, PDFs, logs, raw web responses).
- Notable excluded data files (SHA256, size in bytes):
  - `tmp_norm.npy` 4b89ab79ba369ca304d96cd293af54f085569d02f11a2d250fc3785f524d1b0f (160)
  - `tmp_targets.npy` 53fbf51e5320e36f70304270faabb7a26b846a35570989fc4439f542e4700422 (2,036,800)
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
