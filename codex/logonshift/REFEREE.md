# Referee record: logonshift

## Blind referee verdict: PASS-WITH-NOTES

- Question: Could oscillator warm-up explain the ~18:27 frequency gap in the first log-on records (18:25:34–18:28:14)?
- Headline: Yes for some transient shapes, but the data cannot identify the shape. A decay with the time constant (54.2 s) taken from a 9M-MRO ground restart, amplitude set per route, passes ±7 Hz on 67 of 71 level paths. Straight interpolation passes 0. No route is established.
- Numbers rerun or recomputed: `sh replay.sh` (0.4 s): `sensitivity.py` output is byte-identical to `results.txt` (diff empty), and all SHA256SUMS entries OK. Matches the README on: raw 0/71, linear 0, cubic 61, exponential 67, conditional 57, any positive exponential 71, τ 54.19 s, fitted τ 41.3–62.3 s, ±5 Hz giving 8, perturbations spanning 8–67, first-reading excess 14.6–16.8 Hz, 4,096 controls passing, 78 permutations accepted.
- Notes: Conditional wording is right, and the README states most limits. Caveats a reader needs: (1) the amplitude is fitted to the acknowledgement, so 67/71 is an existence result, not a prediction. (2) Pass counts are fragile to the tolerance (8 of 71 at ±5 Hz, 0 at ±3 Hz) and to marker placement (43–62 for ±3 s shifts), and the headline does not say so. (3) The ground history comes from pixel transcription of a published figure (Holland Fig. 8), not raw data. The ground time constant rests on essentially one reference restart. (4) The 71 paths share inputs, so counts are not independent. (5) `prepare.py` and `raw.py` need absent `../../clocklink` and the ATSB PDF. The staged hashed copies were used.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: routes.csv: historical_template_hz_max <= 7 in 67/71 and <= 5 in 8/71, matching "67 to eight". any_exp = 71/71 and ack 104.9-120.8 Hz match. results.txt agrees (61 cubic, 57 conditional, tau 41-62 s).
- Rigor notes: Plan (41b65f0), then templates predeclared (44c4618) before paths. The amplitude is set from the observed ack, so the pass is partly built in. The README says this. "Any exponential fits 71/71" is a weak test. The pass count swings 8-67 with tolerance and markers.
- Location relevance: NONE. It concerns 18:25-18:28 BFO interpretation, not the endpoint.
- Open or dropped threads: "Needs more 9M-MRO restart records sampled around 90 s with independent motion and oscillator references." No public source exists (warmref reuses the same template). Still open.

## What was staged and what was excluded

Staged from the study's `src/` folder: 18 files, 56 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `dir ./.git`: hidden/replay clone, VCS, env or vendored
- `dir ./.scratch`: hidden/replay clone, VCS, env or vendored

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
