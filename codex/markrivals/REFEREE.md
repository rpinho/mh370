# Referee report: markrivals

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Do three conditional model "leaders" differ in how well public imagery/tracks support a 2018 survey having covered them?
- Headline: Stored grid gives both rivals full 2018 coverage (fractions 1; detection 0.975/0.925) but the progress trace puts them 19.1/18.3 km outside the main strips; lead (63,15) has no coverage in any layer; removing the 2018 contribution moves the historical rival's ratio vs lead 0.334→1.290 (45–75 s) and 0.347→1.341 (45–90 s), ties at 0.303/0.343 of nominal
- Numbers rerun or recomputed: audit.py/stress.py not rerunnable (rasters, ../../markgrid, markflowpath absent). Read shipped outputs: summary.csv/audit.txt edge_km 74.44/19.12/18.28, GP native 24/25 and 25/25 visible centers ✓; stress.txt 0.3336→1.2902, 0.3466→1.3409, crossovers 0.3034/0.3429 ✓; all-detection rival ratio bounds 0.51–1.53 straddle 1 ✓ (as README says); model.csv, operator.csv, tracks.csv present
- Referee notes: Image presence ≠ acquisition acceptance; the progress trace and the operator slide are generalized maps that may share geometry, so "outside the strips" has several-km registration uncertainty. The historical rival result is a scenario (2018 contribution removed), not a finding that 2018 work was absent. Surface-track proximity cannot show underwater coverage.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: model.csv oi18_frac = 1.0 at all 25 cells of both rivals. summary.csv trace_inside = 0, edge_km 19.12/18.28. stress.txt 45–75 s: ratio 0.3336 → 1.2902, crossover 0.3034 ✓.
- Rigor: Single commit, no plan. Descriptive cross-check. Honest that missing data prevents a decision.
- Location relevance: POINTS-TO 34.19°S 94.01°E, conditional on dropping the suspect 2018 credit. Later mask studies (markregionfit, markrepeat, markstriptest) found the ranking unstable.
- Dropped threads: Taken up by markstriptest/markalltiles: the 2018 mask is over-filled.
- **Raised in the ledger, not by the referee:** Ledger: there was no plan commit. The 34.19°S 94.01°E pointer holds only if the suspect 2018 credit is dropped, and later mask studies (markregionfit, markrepeat, markstriptest) found the ranking unstable.

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `dir:.git` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
