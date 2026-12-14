# Referee record: flapindependent

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Using reciprocal (back-and-forth) passes of the research ship in the pre-Dec-1-2014 FNCM record, what ship-velocity response K does the ADCP current show?
- **Headline:** K = 1.01231+0.02685i, |K| 1.01266, 1.5192° clockwise (N+iE); only 7 episodes; no target-period data; stability in later periods not established
- **Numbers rerun:** **Recomputed in stdlib** from the seven per-episode K values printed in result.txt: equal-weight mean 1.012309+0.026850i, |K| 1.012665, 1.5193° ✓ (README 1.5192, rounding of the printed inputs); leave-one-out estimates all 7 ✓; first-4/last-3 split 1.571°/1.450° ✓, radius/day variants (0.5 km 1.646°/5 d, 2.5 km 1.496°/12 d, ≥3 m/s 1.419°/23 d) and depth bands (52 m: 1.00882+0.02906i) present in result.txt ✓; sign-null 2/128, phase scramble 0/10,000, quiet exceedance 0/5,000, power at 0.01 = 86–88% ✓ (as printed). survey.py (needs numpy + ship.npz/prior.npz) not rerun — neither data file is shipped, so the 117 contrasts/76 records/7 days could be checked only against result.txt's own summary.
- **Notes:** Headline arithmetic is internally consistent, but all inputs are absent, so selection (thresholds "chosen after inspecting navigation coverage") and the underlying numbers can't be replicated here. "Independent" = different estimator, not independent data: same FNCM voyage/indices (1711961–1731467) as flapcross; its K (1.0153+0.0277i) differs from this one by 0.003 in the real part but within each other's intervals. Bootstrap ranges (

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** Mean of the 7 episode coefficients in result.txt = 1.012309+0.026850i, abs 1.01266, 1.5193°. replay/result.txt is byte-identical to src/result.txt. Agrees with flapcross (1.56°) within its bootstrap range.
- **Ledger rigor notes:** No PLAN file. The README admits thresholds were chosen after inspecting navigation coverage. Only 7 episodes. Explicit deterministic error bound, and the K=1 counterexample is shown.
- **Location relevance:** NONE
- **Dropped threads:** None.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 1 x .npz.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
