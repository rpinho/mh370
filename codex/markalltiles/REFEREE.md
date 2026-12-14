# Referee record: markalltiles

## Blind referee verdict: PASS-WITH-NOTES (derived-only)

- Question: How sensitive is the ranking of block (45,9) (and the model leaders) to earlier GA imagery in cells that lacked a local depth sample?
- Headline: 1,168 of 35,691 depth-missing cells (of 47,300) have majority earlier imagery (1,166–1,169 across sampling choices), about 1.78% of the short model's mass. Block (45,9) ranks 55th at baseline, 1st with mapped strips, 54th with earlier imagery only and 36th with regional terrain. "No single square is robust enough."
- Numbers rerun or recomputed: `replay.sh` cannot run: it checks sibling `../../seabed/*.tif` and a `surveygap` Python env, none staged. Recounts from the CSVs match: 35,691 missing, 1,168 / range 1,166–1,169, mass 0.01780 (short), ranks 55 / 1 / 54 (`chart_oldonly`) / 36 (`chart0`), remove-recent changing leader (43,8)→(39,8) at 14.79% (short) and 15.20% (long), optimised baseline leader (61,14).
- Notes: The ranks and fractions follow from the staged tables, but the underlying rasters and the model are absent, so the tables can't be re-derived. Case keys (`line…` vs `chart…`) are not defined in the README. I inferred that `chart` is the regional-terrain variant and `line` the original one. The README's "54th after adding only the earlier imagery" is `chart_oldonly` under the terrain layer, while `line_oldonly` gives 188th. A reader cannot tell which "baseline" the 54th belongs to. Nonblank pixels are not accepted-survey quality (stated). Assumed independence and detection coefficients are unmeasured (stated). Wording is appropriately conditional.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS (minor omission)
- Ledger check: omissions.csv 1166-1169 and 0.01779-0.01782 match. cases.csv short: baseline 55, strip 1, chart_oldonly 54, chart0 36 match. changes.csv remove_recent short 0.1479 and long 0.1520 match. Not mentioned in the README: under the "line" terrain variants block (45,9) ranks 119-188 (line0 130, line_oldonly 188).
- Rigor notes: Plan first (23ee95d) but self-described post hoc. The conclusion "no single square robust" is right and gets stronger with the omitted rows.
- Location relevance: NONE. Model sensitivity only, as stated.
- Open or dropped threads: None.
- Flag not in the blind referee's notes: Ledger adds: under the "line" terrain variants block (45,9) ranks 119-188 (line0 130, line_oldonly 188), which the README leaves out. This strengthens its own "no single square is robust" conclusion.

## What was staged and what was excluded

Staged from the study's `src/` folder: 14 files, 62 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `dir ./.git`: hidden/replay clone, VCS, env or vendored
- `maps.log`: excluded type .log (190 B)
- `terrain.log`: excluded type .log (663 B)
- `terrain.npy`: excluded type .npy (94600128 B)
- `tile.log`: excluded type .log (506 B)
- `tiles10_25.npy`: excluded type .npy (10216928 B)
- `tiles10_50.npy`: excluded type .npy (10216928 B)
- `tiles10_75.npy`: excluded type .npy (10216928 B)
- `tiles20_50.npy`: excluded type .npy (10216928 B)
- `tiles5_50.npy`: excluded type .npy (10216928 B)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
