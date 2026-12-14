# Referee record: flapnative

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Does using native (0.1°, daily) vs coarse (0.4°, 3-day-reset) BRAN2023 current sampling change 30-day drifter predictions and the A vs SE (119.87 km) discrimination?
- **Headline:** Native currents+waves improve 9 of 14 endpoints (median 213.10 → 182.93 km), coarse–native predictions differ by median 119.23 km (solver step effect 0.0183 km); native waves beat both decoys on 8, split 3, lost 3 (current-only 10/3/1); model-only A/SE classifier trained on coarse falls to 69.24% on native; no ranking
- **Numbers rerun:** Stdlib check of fleet2.csv, sign2.csv, transfer.csv: wave model coarse 213.0964 → native 182.9254 km, better 9/14, delta 119.2259, step95 0.0183, daily 151.0752 ✓; A_SE native model 2: 8/3/3, model 0: 10/3/1 ✓ (sign2.csv has 60 comparison rows ✓); transfer.csv coarse-trained → native: A 93.555%, SE 44.92%, balanced 69.24% ✓, same-grid 99.32% ✓, wind-proxy 37.60% ✓. EARLY.sha256: disks.npy, forcing2.npy etc. absent; native.py/compare.py/disks.py not rerun (numpy, validated BRAN files, pinned.npy absent).
- **Notes:** Headline is hedged ("Modeling uncertainty dominates") and the numbers match. Reader should know: (1) the 213→183 km improvement is for the wave model only — for the wind model native is slightly worse than coarse (186.09 vs 183.93 km) and current-only native is 229.5 vs coarse 264.2 (a different story); picking the wave case is a choice. (2) n=14 buoys on a single start date (March 19), below the pre-set minimum of 20; one buoy censored under coarse waves. (3) id_sign p-values (e.g. 0.0078 for C5–C7) are explicitly not significance claims. (4) The classifier numbers are model-vs-model, ideal-position, no-diffusion tests; 37.6% (<50%) just indicates anti-transfer, not an accuracy.

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS (README stale)
- **Ledger key check:** sign2.csv 30 d native A_SE: current 10/3/1, waves 8/3/3 (match). imagery.csv FD0078 1.2%: previous 0.754 km, native 150.764 km, daily 164.9, coarse 189.8. imagery_controls: 1,376/4,096 within 10 km of any grade-5 point under the old field vs 0/4,096 under all BRAN grids.
- **Ledger rigor notes:** PLAN 9a7d54c, then many staged freezes (TEST5, DEPTH, PHR). DEPTH is explicitly post hoc. **README.md covers only the first two months and says "90-day test pending"**, while commits 8032327–1b19732 added 13- and 16-month cohorts (vote16.csv, sign16.csv) that are not written up.
- **Location relevance:** WIDENS. It removes the precision of the FD0078/Pléiades match, a prior location pointer.
- **Dropped threads:** The 16-month native results (vote16 e.g. A_SE 30 d 64–79%, 90 d 47–70% on 15 IDs) have no README write-up. This is the main dropped thread in this batch.

**Flagged by the ledger, not in the referee notes:** The ledger reports that README.md is stale: it covers only the first two months and says "90-day test pending", while later commits added 13- and 16-month native-grid cohorts (vote16.csv, sign16.csv) with no write-up (e.g. A_SE 30 d 64-79%, 90 d 47-70% on 15 IDs). It also notes the supplementary IMAGERY.md result: the earlier 754 m FD0078 to Pleiades PHR4_19 coincidence becomes a 150.76 km miss under BRAN (0/4,096 nearby launches reach any grade-5 object vs 1,376 under the old field), which WIDENS rather than narrows the location question. The referee's notes do not mention either point.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 11 x .npy, 4 x .npz, 1 extension-less raw/cached data chunks.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
