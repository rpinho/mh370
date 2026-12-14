# Referee record: marktimesweep

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: How sensitive is the Case 04 minimum peak vertical jerk to the assumed chart epoch (±0.5 s / ±2 s)?
- Headline: About 0.4 s shifts the exact-height bracket from a 23.85 lower bound to 7.97–7.997 m/s³ (a factor of about 3). Rounded heights go from 7.86 to 4.44–4.45.
- Numbers rerun or recomputed: RECOMPUTED from `exact.csv` and `rounded.csv` (exact rational arithmetic): peak jerk 7.997286 and 4.451516, max acceleration 5.9999, 1219 knots, acceleration and jerk continuity hold, 20 integer-second heights present. Rounded vs exact heights differ by ≤0.13 m (<0.1524). `scan.csv` minima (8.32 at 303.094 s; 4.51 at 303.219 s) sit above the lower bounds. **Not rerun**: `certify.py`, `witness.py`, `sweep.py`.
- Referee notes: The **upper** examples (the witnesses) check out from the files. The **lower-bound certificates** (7.97, 4.44, "covers every real time in the window") **cannot be checked**: `certify.log`, `witness.log`, `cert.json` and the sibling Arb/kinematic sources are absent. The "factor of three" holds for the exact-height case only (rounded is a factor of 1.8). The witnesses are finely tuned (slack 0.00048 Hz). The README says this and that no timing preference follows.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: certify.log: exact excluded through J 7.97, margin 0.000257 Hz. Rounded 4.44, margin 0.000526. witness.log: exact t = 303.097, J = 7.997. Rounded t = 303.231, J = 4.452. Both A ≤ 5.9999. Matches the table.
- Rigor: Plan 2e96008 frozen 6 min before the results. Rigorous (interval arithmetic plus rational dual certificates). The scrambled-pair gate accepts 2,617/4,096, and the README admits the poor specificity.
- Location relevance: NONE. It substantially weakens the earlier markkinbound "≥23.85 m/s³" argument against Case 04, because that bound depended on the epoch choice.
- Dropped threads: Treat markkinbound's 23.85 figure as SUPERSEDED by this (markepochtrade followed up).
- Added note: Ledger (from the source logs, not staged): certify.log excludes exact through J 7.97 (margin 0.000257 Hz) and rounded through 4.44 (margin 0.000526 Hz). The lower bounds hold in the source; they cannot be checked from this package. The ledger also notes this supersedes markkinbound's 23.85 m/s³ bound.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.
cert.json (808,530 bytes, over 500 KB; SHA256 7229cf0a6a4ab3b6309a01b11cb282b5d1da94d5c635953db4ba187c9cae8d73) and certify.log/witness.log/sweep logs not staged (logs). The lower-bound certificates live only in these files.

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
