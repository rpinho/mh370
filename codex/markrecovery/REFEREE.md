# Referee report: markrecovery

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Which glide-endpoint map cells survive the final two BFO packets (182, −2 Hz) and a 45 s handover?
- Headline: Literal immediate transition to the first glide layer is rejected (steady change <0.08 Hz, switch ≤49.8 Hz vs ≥132 Hz needed); recovery-model screens reshuffle the map (old leader rank 1→365 for immediate-only; 279/53/293/784 at 0.4 drag/weight across four new runs)
- Numbers rerun or recomputed: audit.py not rerunnable (../../markgrid npz, raw packets absent). Recomputed from counts.csv/scores.csv/stats.csv: table rows (5,729/38; 2,822/19→rank 365/186 km; 2,907/19→rank 1; joint 0.3 17/1→814/510 km; 0.4 537/6→304/114 km; 0.5 2,142/13→6; relaxed 0.3 1,485/7→409), four-run ranks 279/53/293/784, steady max 0.071 Hz, switch max ≤49.8 Hz — all match
- Referee notes: README links records.csv, which is not in the folder (row diagnostics unverifiable). Only the *immediate* transition is rejected; README states a later glide is not excluded. Rows are correlated draws (19–38 source draws; joint 0.3 rests on 1 draw), and every subset keeps the pre-search weight by design, so the rank changes are a stress-test magnification, not a posterior. The 270 m/s and drag/weight ceilings are hypothetical. Across the 4 seeds the leader's rank varies by >700, i.e. the map is unstable.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: counts.csv seed 0: base 5,729 rows / 38 roots, full 2,822, recovery 2,907, joint0.2 = 0, joint0.3 = 17/1, joint0.4 = 537/6, joint0.5 = 2,142/13 ✓. stats.csv seed 0 switch_Hz max 48.50 (≤49.79 across seeds) and d_over_w median 0.4445 ✓.
- Rigor: Plan first (88ca7ec), written after reading other workers' summaries (disclosed). Drag ceilings are hypothetical. Fixed 25% glide weight is a stress choice.
- Location relevance: WIDENS. The leading markgrid square is not robust, and the study says not to promote any replacement.
- Dropped threads: Its own "next" step was not done: fit a continuous trajectory with wind/drag/speed/turn constraints, then regenerate glide endpoints from those handovers with explicit weights. No sibling found (studies.md has nothing after the 01:44 entry).
- **Raised in the ledger, not by the referee:** Ledger: the drag ceilings are hypothetical and the fixed 25% glide weight is a stress choice. The study's own next step (a constrained continuous trajectory, then regenerated glide endpoints) was never done.

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.log` ×1, `dir:.git` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Result file over 500 KB, left out: `records.csv` (1,040,658 bytes), SHA256 `5c61bebce7ab198e84fd702a1de8cdccda0adf75aeef8aec91a59cc6b1292a1a`.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
