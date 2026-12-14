# Referee record: markalong

## Blind referee verdict: PASS-WITH-NOTES (derived-only)

- Question: Does keeping the along-arc displacement of the RAT glide (paired tangent) change the north-vs-south comparison of scenario mass?
- Headline: The paired tangent moves N−S by +0.94 pp (95% MC [0.74, 1.15]) for full transport with the strip mask, and the south still leads by 1.61 pp. The footprint mask matters more: the outline mask favours the north by 12.68 pp. No location is determined.
- Numbers rerun or recomputed: `run.sh` cannot run: it needs sibling `../../flaphold` env and the external `markgrid` grids/terrain arrays (INPUTS.sha256 lists them). Recount from `summary.txt`/`validation.txt` matches the README: the 6-row table (e.g. full/strip 22.07/19.52 → 21.54/19.93, +0.94 [0.74,1.15], TV 2.53), joint gap −1.61 (so the south leads), outline +12.68, positive-sign −0.18 [−0.30,−0.06], negative +1.88 [1.48,2.29], shuffle 0.24 [0.17,0.31], crossed/local +0.87/+0.88, 54 scenarios/5 peak changes, 50% RAT −1.69→+0.04 [−0.63,+0.71], crossed −0.73, TV check 0.000602, 4,096 controls, 3,995/101 on/off-grid, 16 wrong-sign recoveries.
- Notes: The MC intervals cover only the sampled glide inputs under fixed priors. The README says so. The sign of the equal-sign bank assumption matters a lot (−0.18 vs +1.88). The sign-reversal control recovered only 16 of 3,995 cells, so the control validates the code but shows the result depends strongly on sign convention. Both results rest on a restricted grid and scenario masses. The README is careful not to claim a location. "The footprint assumption had a larger effect" is true (12.68 pp vs 0.94 pp). The two mask rows are fully different objects, though. The 12.68 pp is a level difference between masks, not an effect of the same intervention.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: summary.txt: paired full/strip across -2.549, joint -1.610, so the shift is +0.939. Outline joint gap +12.676. Crossed design -2.890 to -2.022, a shift of +0.868. All match.
- Rigor notes: Plan first (f44d335), frozen before regional results. The equal-sign assumption is flagged: the positive sign alone gives -0.18. Honest that MC intervals exclude model uncertainty.
- Location relevance: NONE. A shift of about 1 point is negligible next to the mask choice.
- Open or dropped threads: "Next isolate the areas behind the footprint difference." I found no follow-up in this batch.

## What was staged and what was excluded

Staged from the study's `src/` folder: 16 files, 794 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `dir ./.git`: hidden/replay clone, VCS, env or vendored
- `dir ./.replay`: hidden/replay clone, VCS, env or vendored
- `effects.csv`: over 500 KB (910566 B) sha256=05f2d42dac5f0d007cc29d85343d5ef83934ccd1e6742f75739273cff7387cd9

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
