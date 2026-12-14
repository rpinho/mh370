# Referee record: markaltjoint

## Blind referee verdict: PASS-WITH-NOTES (derived-only)

- Question: Can a more flexible vertical curve (exact interpolation of the same 20 integer heights) satisfy both broad radio channels at 1005?
- Headline: A flexible vertical curve can satisfy both broad radio channels and both timing calibrations locally. Sensitivity only: the curve is fitted to the observations and needs far larger jerk than the baseline. A specificity control failed (2,715/4,096 shuffled pairs pass).
- Numbers rerun or recomputed: `replay.sh` cannot run: `test.py` and `validate.py` need `../../markradio15`, `../../markaltcontinue` inputs and `../../env`. Recount from `fits.csv` matches the README table. Peak jerk, 32-step grid: exact 1.677 / 25.086 / 91.310, ±0.499 ft 0.363 / 8.346 / 43.099 m/s³. The 8-step exact broad fit is 28.308. Common offset 71.135 Hz and errors −27.95/+17.95 Hz within −28/+18. Worst timing 0.5493. Tight (±13 Hz) is infeasible at caps 6 and 8. Shared-only is infeasible at cap 6.
- Notes: The title ("reverses the classification at 1005") is stronger than the body, which says it "does not overturn" the earlier exclusion and calls it a sensitivity result. A reader should treat the title as over-worded. The failed specificity control (only 1,381 of 4,096 rejected) means passing the broad gate has almost no evidential value. The README discloses this, and `CONTROL.md` is retained. The curve is optimised to the same data (circular). Infeasibility claims are for a discretised linearised LP.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: fits.csv n = 32: baseline 1.677, broad 25.086, shared cap 8 91.310 (exact). +-0.499 ft: 0.363/8.346/43.099. Tight +-13 Hz is infeasible in all runs. Broad errors are pinned at -27.95/+17.95, the edges of the 0.05 Hz margin. All match.
- Rigor notes: Plan (07444d9). The failed control is kept and published (CONTROL.md). This is an exemplary disclosure. The fitted curve is optimised to the observations and sits exactly on the gate edges.
- Location relevance: NONE. The broad gate is shown to be non-discriminating.
- Open or dropped threads: "Seek independent restart and velocity measurements." Not available. Open.

## What was staged and what was excluded

Staged from the study's `src/` folder: 15 files, 241 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `check.log`: excluded type .log (287 B)
- `dir ./.git`: hidden/replay clone, VCS, env or vendored
- `run.log`: excluded type .log (283 B)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
