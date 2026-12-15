# Referee record: markcone15

## Blind referee verdict: PASS-WITH-NOTES (derived-only)

- Question: Do the last Boeing case-4 samples determine a unique recovery direction? Which continuations are reachable under a 2.48 g, still-air point-mass model?
- Headline: No: at 16 s two continuous, energy-losing paths from the same state end 2.693 km apart (bearings −17.75°/+17.75° from the no-bank recovery; peak 2.48 g). At 30 s the endpoints are 9.333 km apart. Contact-time bounds (nominal 3.179 / 5.086 / 9.536 km at 10/16/30 s) and bearing bounds are tabulated.
- Numbers rerun or recomputed: `replay.sh` cannot run: the Boeing `.zip` is unstaged and its hashes are in `SHA256SUMS`. Recount from the staged outputs matches the README table. `outer.csv` nominal 3.1785/5.0856/9.5356 km, bearing 14.66/27.40/75.07° (README rounds outward to 14.67/27.40/75.08), secant 20.41/34.49/vacuous, broad 25.47/39.45/vacuous. `knots.csv` endpoint separation 2,693.33 m at T=16 and 9,333.22 m at T=30. `examples.csv` bearing −15.21/+20.29° and heading −48.69/+54.02° at T=16 (vs. +2.54° no-bank; ±17.75°). `release.csv` stop 42 s gives −98.06°/+103.43° and sink 0.227 m/s. 2 g gives 3.526 s and 1.090 km.
- Notes: The README's numbers reproduce from the staged data. Every example depends on assumed force limits, a 10 m contact floor, a smooth pullout, still air and a point mass, and the README says so. The 16 s "unique direction" conclusion is for a 2.48 g example family, not an enumeration of the true envelope. A 2 g cap is shown to be infeasible for the last observed specific force. The last estimated state is a quadratic extrapolation from three 1 Hz samples. Wording is appropriately limited.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: Recomputed from examples.csv (T = 16, turn +-1): endpoints at bearings -15.21 deg/4,420 m and +20.29 deg/4,414 m give separation 2.693 km. T = 30 gives 9.333 km. Headings -48.69/+54.02 deg, matching.
- Rigor notes: Plan first (b189ea3). Point-mass, still air, assumptions flagged. The 60 s variant is labelled exploratory.
- Location relevance: WIDENS (slightly). Terminal direction is unconstrained beyond about 10 s.
- Open or dropped threads: "Check track geometry with independent positions" (scorecard). Not done.

## What was staged and what was excluded

Staged from the study's `src/` folder: 23 files, 300 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `boeing.zip`: excluded type .zip (281237 B)
- `dir ./.git`: hidden/replay clone, VCS, env or vendored
- `dir ./__pycache__`: hidden/replay clone, VCS, env or vendored
- `dir tmp/check/.git`: hidden/replay clone, VCS, env or vendored
- `tmp/check/boeing.zip`: excluded type .zip (281237 B)

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
