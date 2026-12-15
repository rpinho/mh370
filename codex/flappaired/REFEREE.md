# Referee record: flappaired

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Do modelled drift trajectories (GDP-climatology and SODA currents, windage, launch proxy at 7th-arc) support a shared origin for the ten confirmed/almost-certain debris pieces, and how sensitive is this to the arc geometry and shoreline rules?
- **Headline:** Shared-origin likelihood ratio 3.59 (GDP) / 2.11 (SODA) with dry ASCAT, but date permutations match/exceed in 7.1% / 13.6%, and only 26% / 22% of simulated common origins pass the 95th percentile; launch proxy is 51–81 km east of the Geoscience Australia 40,000-ft reference arc; "no reliable location"
- **Numbers rerun:** Stdlib check of evidence.csv, geometry.csv, crossarc.csv, real.csv: ratio 3.589 / 2.105 (dry, ten_mix), permutation tails 0.071 / 0.136 of 8,192, power 0.264 / 0.224 ✓; at 35°S proxy 93.630°E vs sea-level first-message contour 92.768°E ✓, nearest-distance range 38.9–84.6 km over 31 parallels ✓; proxy→GA reference 51.4–81.2 km, independent-vs-GA offset 4.43–7.96 km ✓; real.csv expected captures among 71 exits 37.89 (8.03 gated) ✓. arcresult.csv shifts 0.118° (GDP) / 0.491° (SODA) ✓; not checked: 609,281/516,676 and 249,038/208,846 capture counts (not derivable from shipped CSVs without rerun); real.sha256 refers to sibling files (flappassage, flapcoastgeo coast.bin) absent here (7 failures); simulations (all.sh/sensor.sh/arc.sh) not rerun — need numpy, C code inputs, shared random arrays, and a local venv path hard-coded in run.sh.
- **Notes:** The headline LR 3.59 is described as weak by the study's own permutation (7–14%) and power (22–26%) numbers; no location claim is made, and the README repeats this. The result depends on modelled recovery, windage, selection of the ten pieces and on proxy launch geometry (proxy is ~50–80 km from the reference arc; shifts of mean latitude 0.1–0.5° and ±0.17° with coast rules). Matched blocks aren't independent trials; "16 matched blocks" counts must not be treated as 16 tests. Many README statements link to sibling studies not shipped here.

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** evidence.csv dry ten_mix: GDP 3.5888 (perm 0.0710, power 0.264), SODA 2.1052 (0.1364, 0.224). shoreevents.csv official (ga) totals: 609,281 with 249,038 >100 km, SODA 516,676 with 208,846. Inland >25 km under the 25 km rule is 28.3%. Match.
- **Ledger rigor notes:** Many staged freezes. Labels are honest ("no location"). It also exposes that the upstream drift launch proxy sits 39–85 km (51–81 vs the GA line) east of the first-message arc, an input-geometry flaw in earlier drift studies.
- **Location relevance:** NONE. The shared-origin evidence is not significant, and the 0.12–0.49° arc substitution shift is a sensitivity only.
- **Dropped threads:** (1) The Nature's Valley registry item is unmatched. (2) The 40,000 ft service line is "pending reconciliation". (3) Earlier studies that used the east-shifted launch proxy were not systematically re-run on the corrected arc (only this sensitivity).

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 2 x .npy.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
