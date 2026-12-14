# Referee report: markrecoverjerk

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: How large must vertical jerk be for simulated case 4 to arrest descent above a floor?
- Headline: With the final quadratic estimate (zero pre-end jerk) a 1 s delay rules out recovery above 10 m even with instant 2.5 g (min height ≤3.228 m); common-jerk minima 1.885/2.800 (exact heights, 10 m floor, 0/1 s delay)
- Numbers rerun or recomputed: bound.py not rerunnable (boeing.zip absent). Independently re-solved from case-4 end state in sensitivity.csv (H=147.5232 m, v=−59.1312, a=7.9248; g-capped 1.5 g net): common-jerk 1.885/1.441/2.800/2.087 m/s³ match README table; post-jerk-only 4.554 (0 s, floor 10) and 2.803 (floor 0) match; 1 s delay, zero pre-jerk, instant 1.5 g net: min height 3.23 m ✓
- Referee notes: The headline sentence only holds for zero pre-end jerk; the README's own second sentence says evolving curvature changes it (1.885–2.8 m/s³ are modest jerks, so "rules out" is not general). Vertical-only, favourable-to-recovery model; no justified jerk bound exists in the data (observed ≥0.9144 m/s³ lower bound). Applies to one simulated Boeing path, not the aircraft.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: Recomputed from heights 281.6352/210.6168/147.5232 m: v = −59.131 m/s, a = 7.925 m/s² ✓. 1 s coast then 14.71 m/s² gives a minimum height of about 3.24 m, matching the 3.228 in sensitivity.csv. With ±0.5 ft it is 8.488 m.
- Rigor: Plan first (9c3b80d). 4,096 injections, quadrature error ≤0.28 mm. Honest: no justified jerk ceiling exists.
- Location relevance: NONE (the README says so)
- Dropped threads: "Earlier heights may tighten the envelope". The longer-window check exists as sibling markjerk15/markjerkref4, not re-reviewed here.

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.log` ×1, `dir:.git` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
