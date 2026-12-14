# Referee record: pressureheight

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: Does using FL380 pressure altitude change the straight-route timing test?
- Headline: The looser 58 µs fit at 37.75°S survives. The stricter 29 µs fit fails everywhere on this grid.
- Numbers rerun or recomputed: RECOMPUTED from `results.csv` (checksum OK): counts of latitudes within 58 µs, after halving the duplicated rows for the two quadratures, are R1 tas 5/5/6, mach 3/4/5 and R2 tas 6/6/7, mach 5/6/7 (base / fixed / ray), exactly the README table. Residual maxima at 37.75°S for the shifted origin are 53.0–53.3 µs. No row is ≤29 µs (minimum 41 µs). Origin moves 556–560 m; longitude 88.8021 → 88.8085°E. **Not rerun**: `check.py` needs `lightwind` and stored weather in sibling folders.
- Referee notes: `results.csv` holds each latitude twice (182 rows for 91 latitudes), so counts must be halved. The README table is already per latitude. The 58 µs threshold is described as having no significance interpretation. The README says the original authors' height convention is unknown, so both origins are shown.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: results.csv (2,184 rows = 91 lats × 2 n × 12 combos; n = 240/960 identical): counts ≤ 58 μs base 5/3/6/5, fixed 5/4/6/6, ray 6/5/7/7. 0 rows ≤ 29 μs (min 41.03). 37.75°S ray: 53.28/53.29 (R1), 53.02/53.06 (R2), lon 88.8085, height 11,992 m. Matches.
- Rigor: Freeze 4d0d3ec first. "Wider criterion has no joint significance". Conditional on the light-source premise (ulich36).
- Location relevance: NONE beyond the conditional scenario: keeps the 37.75°S 88.81°E straight-route example alive only at the loose 58 μs criterion.
- Dropped threads: Whether the light came from the aircraft is explicitly unaddressed. terminalpressure and pressurefuel followed.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
