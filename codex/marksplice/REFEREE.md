# Referee report: marksplice

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Can the broad exact radio-fit vertical curve for case 04 be extended smoothly (C³) through all 454 chart heights with a local 6 m/s² acceleration cap?
- Headline: Yes (jerk peaks 9.75/25.09/12.80 m/s³ in the three windows; 6 m/s² cannot hold over the whole chart); necessary jerk ≥18.8/24.99 (free/fixed accel) at 303.5 s and ≥18.64/24.64 at 311.527 s
- Numbers rerun or recomputed: verify.py not rerunnable (needs boeing.zip and markaltjoint curve; INPUTS references both, absent). Read shipped files: exact.csv has 1,664 rational knots (454 at integer seconds 0–453 plus finer knots in the 288–327 s bridge windows); stats.csv jerk 9.747426/25.086000/12.800811, snap 1,605.5, max repair dh 7.79e-8 m, dj 1.30e-4 m/s³; bounds.csv 18.81926/24.99332 and 18.64137/24.6431 ✓ README
- Referee notes: Existence of a curve is a mathematical continuation of a selected radio fit; it says nothing about flyability, and the README rightly notes the underlying fit failed its specificity control. The jerk bounds hold only for that burst height/velocity, not other radio fits. Exact-arithmetic claims could not be re-verified without the chart ZIP. Peak jerk 25 m/s³ vs reference quintic ~3.2 m/s³ and snap ~1,600 m/s⁴ show the continuation is aggressive.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: stats.csv peak jerk 9.747 / 25.086 / 12.801 m/s³ ✓. bounds.csv 18.81926 / 24.99332 and 18.64137 / 24.6431 ✓. Recomputed the 450 s second difference from the raw CSV: 8.8392 m/s² ✓.
- Rigor: Precommit (a014195) before results. It also inherits markaltjoint's failed specificity control (disclosed).
- Location relevance: NONE
- Dropped threads: "Whether an aircraft could follow it remains unresolved": no study tests jerk of about 25 m/s³ against aircraft or human limits.

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.gitignore` ×1, `.log` ×2, `dir:.git` ×1, `dir:__pycache__` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
