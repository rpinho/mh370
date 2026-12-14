# Referee record: markvertical

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: Is the fitted descent between the two BFO readings consistent with vertical kinematics and energy?
- Headline: Screening on vertical kinematics alone has little power (about 10,118 of 12,288 scrambled losses pass). All 2,907 branch-1 rows need drag/weight ≥0.18, above 2.5/15.
- Numbers rerun or recomputed: RECOMPUTED against `results.txt`: the 4-row table (35/1453/2883/1726 for start A; 28/1777/2907/2792 for start B), 502 intersect A and 0 intersect B, 2,049 kt, 7,549–17,583 ft, median 17,003, D/W bounds 0.182–0.451 (median 0.334), 1,357 at 4,000 ft lost / 200 m/s, and 0.68–0.71 g all match. Control lines match. **Not rerun**: the `s0_*.npz` input archives are absent.
- Referee notes: The "502 of 2,822" denominator is not in `results.txt`. 2,822 could not be verified. The energy argument is correct as stated (D/W ≥ Δ/path), and the README frames 2.5 and 15 as illustrative. It says it does not validate a 777 model.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS (sensitivity caveat)
- Ledger check: results.txt line 25–26: start A [35, …, 1453, 1726, 2883], start B [28, …, 1777, 2792, 2907]. Matches. Scrambled admissible 3,357+3,364+3,397 = 10,118/12,288 (matches). Not in the README: under the high BFO pair (14,800/25,300) linear easing fits 636/370, and under the low pair 0.
- Rigor: No PLAN or freeze (single commit 5e164be). The midpoint pair is "illustrative". The 35-vs-2,883 contrast depends strongly on which BFO pair is chosen (0 to 636). The README admits the screen has low discriminating power.
- Location relevance: NONE.
- Dropped threads: Pullout/control-history feasibility (6-DOF) is named as unmodeled. markrecovery picks up part of this.
- Added note: Ledger flag the referee missed: there is no PLAN or freeze, and the 35-vs-2,883 contrast depends on the chosen BFO pair. Under the high pair linear easing fits 636/370 rows; under the low pair 0. The README reports only the midpoint pair. Cite it as an illustration, not a result.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.
s0_*.npz input archives not staged.

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
