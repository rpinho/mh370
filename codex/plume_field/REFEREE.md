# Referee record: plume_field

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: Can a tight cluster of 4 satellite objects (251 m span) locate a common release point?
- Headline: No. The backtracked centre moves 10.4 km between wind products, and per-object wind coefficients can fit all ten start points but transfer poorly (4.33–6.02 km).
- Numbers rerun or recomputed: RECOMPUTED from `reverse.csv`, `response.csv`, `fit.csv`, `parameters.csv`: diameters 247/282/186/560/695 m, ±2 h ranges 257–346 and 184–228 m, 168/452 and 201/389 m, transfer error 4.33–6.02 km with spans 173–305 m, fit residual ≤0.243 m and geodesic ≤1.55 m all match. R1–R2 centre separation 10.4 km checked from coordinates. **Not rerun**: `velocity.npz` is absent (`SHA256SUMS` fails), so `investigate.py` and `audit.py` cannot run.
- Referee notes: The fits have 8 free coefficients for 8 coordinate constraints, so "fits all ten" is guaranteed by construction. The README says so. The result is a counterexample to inferring an origin, not an estimate of one. The 251 m cluster was chosen by proximity (disclosed). Hindcast coarseness is not quantified.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: reverse.csv t = 364: diameters 247/282/560 m (R1) and 247/186/695 m (R2), matching. My haversine between the 1.2% centers (92.2824, −35.5710) and (92.3504, −35.6466) = 10.4 km. fit.csv transfer_m 5.46–6.02 km. Matches.
- Rigor: Plan commit 8c4e0b7 precedes. Disclosed: cluster was selected for being close, and the fit has as many parameters as data. Honest counterexample.
- Location relevance: WIDENS: an apparent tight cluster cannot fix an origin to better than ~10 km. Backtracked centers ~35.1–35.9°S 91.9–92.4°E are not location estimates.
- Dropped threads: Measured drift response or an independently identified item is named as the next step. Not available.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.
velocity.npz not staged.

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
