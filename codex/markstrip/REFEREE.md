# Referee report: markstrip

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Could one hypothetical vehicle (3 kn, 65 h life, Jan 20–23 window) cover strips over all ten mapped equipment gaps with the time left after a 129.6 NM transit and 3 h overhead?
- Headline: Yes in a one-view strip model: 15.12 h of work leaves +11.52 h (center returns, 5 min/line); 100 m turn radius with 5 min/line still leaves 10.39 h; the two-view cases are mostly negative
- Numbers rerun or recomputed: strips.py/arcs.py/referee.py not rerunnable (gp.blocks absent; referee.py fails at gp.blocks). Recomputed from results.csv/budgets.csv (576 rows): 26.642 h available (65 − 129.5856/3.665 − 3) minus 15.12 = 11.52 ✓; 1 view r=100 m linked 5 min margin 10.39 ✓; table rows (95 lines 109.57 km +3.75; 138.47 km +1.72 / −1.45; 186.81 km −6.98; 175.32 km −12.83) ✓; arithmetic 109.57 km/5.556 km·h⁻¹ + 95×2 min = 22.89 h → +3.75 ✓. referee.txt (240 groups, 1,574/1,574 deleted lines detected, 4,096 controls) read only
- Referee notes: Headline "no exceptional detour needed" holds only for the single-look model; requiring two orthogonal looks (95 lines) is infeasible at 5 min/line even with 25 m turns (−1.00 h) and at 50 m turns with ≥2 min/line (−1.45 h), as the README table shows. Strip width (40–160 m), 3 kn, 250 m run-in, no credit for transit between marks are assumptions; January pair/order was chosen earlier for good timing (selection). A time-budget demonstration, not evidence a survey occurred.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: budgets.csv 160 / 50 / 1 view / 5 min: work 15.124 h, margin 11.518 ✓. 2 views −12.830 ✓. results.csv linked r100 5 min 10.392 ✓. r25 2 min +3.755, r50 0 min +1.720, r100 0 min −6.981 ✓. 65 − 3 − 129.5856/3.665 = 26.642 h ✓.
- Rigor: Plan first (ae0b0e6). The connected-turn extension was added after the results (admitted). Strip width and speed are assumptions.
- Location relevance: NONE
- Dropped threads: Shows that markreach/markref's "exclusion" depends on the 3 h/site workload. Accepted sensor footprints are still needed.

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.blocks` ×1, `.js` ×1, `dir:.git` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
