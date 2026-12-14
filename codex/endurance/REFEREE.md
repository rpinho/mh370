# Referee report: endurance

## Referee verdict: PASS-WITH-NOTES

**Question (referee's reading):** Does a true airspeed of 510 kt require descending from FL350 to FL300 once actual temperature is used?

**Headline:** At FL350 the local reanalyses give Mach 0.865–0.867 (not 0.885), below the 0.87 limit. Holding ground speed fixed, 15 of 48 FL350 cases exceed Mach 0.87 and 0 at FL300. Warmer air leaves 308–314 kg (cubic) or 751–764 kg (smooth) more fuel at the first arc. Nothing here establishes altitude.

**Numbers rerun or recomputed:** Rerun in a scratch copy under Python 3.14 (`run.py`, about 0.1 s): stdout is identical to `result.txt` and the regenerated `output.csv` matches. Python 3.9 fails on `zip(strict=)`. Recomputed: 15 of 48 over Mach 0.87 (2+1+1+2+3+2+2+2) and 0 at FL300. Mach 0.86467–0.86663 (R1) and 0.86517–0.86639 (R2). Equivalent knots 494.82–495.84 and 486.95–487.85, all 168 box times below 500 kt. Fuel 308.1–313.9 kg (cubic) and 750.9–763.6 kg (smooth). The refit stock gives 0 of 8 passes vs 8 of 8 at standard day.

**Referee notes:** Needs Python ≥3.10 and runs `run.py` in place, so run it in a copy. The README's "standard Boeing calibration still extrapolates" caveat matters: `output.csv` fuel differences are model-vs-model, and the README warns the refit mixes assumptions. "Central" fuel cases use illustrative grid picks at 18 UTC. The segment-4 clock check (498.48 kt vs 516/510 kt) is a diagnostic of inconsistent inputs, not evidence about the true speed. It relies on `../anchor_ref` (absent), but the frozen inputs are in `inputs/`.

## Ledger notes (independent re-review, read after the blind verdict)

Ledger verdict: HOLDS. Location relevance: NONE.

The wind and clock tests were added after the FL350 Mach result and are labelled post hoc (WIND.md, CLOCK.md). Dropped threads: the README's own recommended joint fit of radar track, wind, pressure altitude and fuel was never run, and the segment-4 speed inconsistency (498.48 vs 510.29 vs 516 kt) is unreconciled.

## What was excluded and why

Staged from the study's `src` folder. Only write-ups, code and small result files (<500 KB) were copied.

### Not staged

Nothing.

### Scrubbed

Absolute local paths were replaced with relative paths or `<local>` in: none. SHA256SUMS lines for these files will not match the staged copies.

## Credit

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
