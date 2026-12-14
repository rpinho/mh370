# Referee report: flaparcref

## Referee verdict: PASS-WITH-NOTES

**Question (referee's reading):** Independent geometry of the final-logon timing arc (25–40°S, four heights), with sensitivities.

**Headline:** The reconstruction is a timing locus only, not a crash location. At 35°S it is 92.768/92.820/92.898/92.924°E for 0/4/10/12 km. 12 km to sea level moves it 9.68–9.69 km west across the curve, a 63 µs change moves it about 12.1 km, and the exact-pulse assumption implies at least 1276 km/h.

**Numbers rerun or recomputed:** Rerun: `referee.py` (4 s) passes. 744 independent PROJ/Brent/SciPy-spline solutions agree within 4.99×10⁻¹⁰° (limit 5.1×10⁻¹⁰). Recomputed from `arc.csv` and `sensitivity.csv`: all 24 README table values match. Across the grid, 12 km to sea level moves the curve 9.677–9.693 km (cross) and up to 20.03 km (same latitude). 63 µs gives 12.09–12.16 km and 10 µs gives 1.92–1.93 km. The acknowledgement gives 3.65–3.70 km west and the alternate clock 2.08–2.12 km east. Linear interpolation changes the result by at most 10.7 m, the nearest-state choice by at most 746 m and a 0.5 s shift by at most 12.2 m. Minimum speed is 1276.2–1287.7 km/h and the residual is about −19 µs. By hand, the ECEF at the request and the Perth distance reproduce (18178.354272, 38050.848065, 393.043655 and 39196.534113 km).

**Referee notes:** `referee.py` hard-codes the same Table 2/3 inputs as `core.py`, so it checks the numerical solve, not the source numbers. `validate.py`, `generate.py` and `challenge.py` need the source PDFs and `../env`, which are absent. The README's "Hermite ... 14 published distances within 98 m" and the 17-bias mean were not re-verified. The 12 km "sea level" shift is a sensitivity, and the README says no accuracy should be read into the digits. The `-495,679 µs` bias is the rounded mean (published mean −495679.294), a 0.3 µs effect.

## Ledger notes (independent re-review, read after the blind verdict)

Ledger verdict: HOLDS. Location relevance: NONE.

The ledger re-solved the range shell independently: 35°S at 10 km gives 92.898040°E, matching the table exactly. It agrees with flaparcsource's 10 km reconstruction to about 14 m. It does not validate the physical calibration at the final epoch, and says so.

## What was excluded and why

Staged from the study's `src` folder. Only write-ups, code and small result files (<500 KB) were copied.

### Not staged

Nothing.

### Scrubbed

Absolute local paths were replaced with relative paths or `<local>` in: none. SHA256SUMS lines for these files will not match the staged copies.

## Credit

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
