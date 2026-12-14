# Referee report: markstarttrade

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: How large must the first-burst startup correction be to keep case-4 vertical jerk below a given cap?
- Headline: At 3.155 m/s³ (reference spline peak) the extra first correction must be ≥~9.30 Hz (exact heights) or ~7.15 Hz (±0.5 ft); 2→9.63/7.70, 6→8.56/6.43, 24→5.99/3.56
- Numbers rerun or recomputed: trade.py/tight.py not rerunnable (boeing path data, markkinbound certificates, ../../env absent). Compared README table to refined.csv (16 rows, lower/upper brackets): 3.155 → 9.3016–9.3037 and 7.153–7.155; 2 → 9.627–9.629 / 7.699–7.702; 6 → 8.563–8.566 / 6.434–6.436; 8 → 8.146–8.149 / 5.969–5.971; 24 → 5.986–5.991 / 3.562–3.577 — all within README outward-rounded intervals; results.csv sample fits (shared ≈69.5 Hz, errors −28.0/+18.0 at the allowed edges) consistent
- Referee notes: Brackets are a certificate lower bound vs a numerical feasible example, not statistical uncertainty. Bounds hold only for the frozen case 4, 145° placement, unreflected horizontal path, two chart times and a 6 m/s² local acceleration cap; 3.155 is a fitted-spline scale, not an aircraft limit; no matched calibration chooses between the two columns. README discloses no specificity (1,999 of 4,096 shuffled pairs survive). Upper examples are floating-point witnesses; lower bound certificate not rechecked here. Optima sit at the assumed residual edges (≈0.001 Hz), so the numbers move with the error-box choice.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: refined.csv width 0, J 3.155: 9.30158–9.30372 ✓. Width 0.5: 7.15266–7.15502 ✓. J 24: 5.98567–5.99106 ✓.
- Rigor: Plan first (6004862) and extension (4e1f395) before the certificates. Shuffle control weak (1,999/4,096 survived, disclosed).
- Location relevance: NONE (the README says so)
- Dropped threads: None beyond the calibration gap shared with markstartup15.

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.log` ×1, `dir:.git` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
