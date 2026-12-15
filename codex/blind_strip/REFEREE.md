# Referee record: blind_strip

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Does texture in the public 5 m sonar display pick out GA's 2022 lower-detection-probability strip at held-out ends?
* Headline: Negative. The frozen rule flagged 6 of 32 held-out stations; all 32 sections had an off-axis alert.
* Numbers rerun: `fit()` + `evaluate(dev)` on `development.npz`: `frozen.json` byte-identical to `original.json` (threshold 0.456689…, 39 stations, 2421 controls). `profile`, `repeated` and the six `dev_*` CSVs identical apart from CRLF. Held-out evaluation not rerunnable (`evaluation.npz` excluded); summary, matched, offsets, lines, secondary and thinning CSVs all match REPORT
* Referee notes: Negative result stands. The held-out numbers can only be checked against the stored CSVs. The "6.6 km NW" line is post hoc and is labelled exploratory

## Referee detail

- **Rerun:** the development fit reproduces exactly. `development.npz` has hash 4df9fafe…, which equals the hash recorded for the excluded test copy, and its 134 blocks match `train_blocks`. `frozen.json` is byte-identical to `original.json`: threshold 0.45668913860132676, 39 stations, 2421 controls, same 14 nuisance offsets.
- **Recomputed from CSVs, all matching REPORT:**
  - `summary.csv`: NE 5/15, median rank 0.9184, 63/833 alerts; SW 1/17, 0.8824, 67/1199.
  - `matched.csv`: pooled 0.843 of 2,032; same-tile 54/60.
  - `offsets.csv`: ±50/±100 m shifts give NE 38/36/33/15% and SW 24/12/6/6%.
  - `lines.csv`: −6600 m is the only majority offset at both ends (9/14, 14/17).
  - `secondary.csv`: full99 30/30.
  - `gates.csv`: sensitivity, percentile and same_tile marked failed.
- **Caveats:**
  - The held-out evaluation and `supplemental.py` cannot be rerun (`evaluation.npz`, `samples.npz`, `terrain.npz`, `purple.npy` excluded). The 120 test blocks' separation from training is therefore unverified.
  - The holdout is spatial within one feature, and the axis was fitted on all 14 marks. Both are disclosed.
  - The 6.6 km NW offset was found after inspection; it is labelled exploratory.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `MH370-blind-strip.zip`: type excluded (.zip) 24913054 8982859611dae493f8a3fde048bb96e12d6b3088395ffa72cfcaf1a76c7daf49
- `preview.png`: type excluded (.png) 138545 e473bfaa3e6c1ad147ec24b747a222f8301155eb4abedc830ea85150d9ae5e92
- `analysis/diagnostic.png`: type excluded (.png) 204562 4caae7912dd7c63a34d77fe08b81d20775cf9bde2d21f705731b483e25e150e0
- `analysis/evaluation.npz`: array over limit 581343 7a31f5e5335061896d298112afaa0bae1ebc7b6e4907fdc7f740f7cc74ce2ac2
- `analysis/data/purple.npy`: array over limit 73256 cba63bef63909b22c20e4df328cac539da7805c1511ec94eb0dd1f8cd3f8026b
- `analysis/data/samples.npz`: array over limit 18430849 1695278bb2319e7c9a7470dd25e10df23b012bb1a93cd187cd94c867673380ea
- `analysis/data/terrain.npz`: array over limit 6136895 841a0e5b6bbe03a08fdcf30e0c5bdad9e33f0efd7bb56f2684f50c33e0322694
- `analysis/data/tiles.csv`: over 500 KB 633077 8caf7f198e7d3a383052b03d5ebd2a1bd2dee792589e4adfa495b4a1694bd701
- `test/analysis/development.npz`: array over limit 679033 4df9fafe890e7ea1d6117dbc8a86a7b65bd0f4b81347904a1ab11914d4a52519
- `test/analysis/diagnostic.png`: type excluded (.png) 204562 4caae7912dd7c63a34d77fe08b81d20775cf9bde2d21f705731b483e25e150e0
- `test/analysis/evaluation.npz`: array over limit 581343 7a31f5e5335061896d298112afaa0bae1ebc7b6e4907fdc7f740f7cc74ce2ac2
- `test/analysis/data/purple.npy`: array over limit 73256 cba63bef63909b22c20e4df328cac539da7805c1511ec94eb0dd1f8cd3f8026b
- `test/analysis/data/samples.npz`: array over limit 18430849 1695278bb2319e7c9a7470dd25e10df23b012bb1a93cd187cd94c867673380ea
- `test/analysis/data/terrain.npz`: array over limit 6136895 841a0e5b6bbe03a08fdcf30e0c5bdad9e33f0efd7bb56f2684f50c33e0322694
- `test/analysis/data/tiles.csv`: over 500 KB 633077 8caf7f198e7d3a383052b03d5ebd2a1bd2dee792589e4adfa495b4a1694bd701
- `deliver/analysis/diagnostic.png`: type excluded (.png) 204562 4caae7912dd7c63a34d77fe08b81d20775cf9bde2d21f705731b483e25e150e0
- `deliver/analysis/data/purple.npy`: array over limit 73256 cba63bef63909b22c20e4df328cac539da7805c1511ec94eb0dd1f8cd3f8026b
- `deliver/analysis/data/samples.npz`: array over limit 18430849 1695278bb2319e7c9a7470dd25e10df23b012bb1a93cd187cd94c867673380ea
- `deliver/analysis/data/terrain.npz`: array over limit 6136895 841a0e5b6bbe03a08fdcf30e0c5bdad9e33f0efd7bb56f2684f50c33e0322694
- `deliver/analysis/data/tiles.csv`: over 500 KB 633077 8caf7f198e7d3a383052b03d5ebd2a1bd2dee792589e4adfa495b4a1694bd701

`SHA256SUMS`: 10 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Line endings: the copy the referee saw had CRLF converted to LF by a staging bug (the referee flagged that this breaks checksums). The files published here keep Codex's original bytes.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
