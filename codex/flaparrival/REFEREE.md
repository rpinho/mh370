# Referee record: flaparrival

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Do simulated drift origins A (34.81S 92.69E) and SE (35.87S 92.435E), ~120 km apart, rank differently for Western Australia / Réunion / shoreline contact?
- **Headline:** "Drift cannot resolve these two origins": ordering flips with current-grid resolution, wind timing, dry-cell treatment, arrival window; no basis to rank search areas
- **Numbers rerun:** Stdlib recompute from CSVs: phase.csv +6 shift row (9.609 vs 18.354 coarse; 14.087 vs 8.405 native; npos 0/12) ✓; densewa.csv 6.36/14.90, 11.34/5.96 ✓; densesummary r100 values/intervals match the Réunion table (6.467 vs 6.464, 7.35 vs 7.05, 5.94 vs 6.62) and native intervals include 0 ✓; rates.csv 204/374, 585/184 ✓; effects.csv total 2.323 pp [2.079, 2.576] ✓; touchsummary 2408/29/514, 2311/24/484 ✓; sectorcount native 118 vs 91 ✓. `shasum -c dense.sha256`: all OK except 1 external file (../../flapwindqc/src/valid_508.npz absent); WINDOW.sha256: ../../flapdaily/src/windows.npz absent. Simulations (transfer.py, dense.py, touch.sh…) not rerun: need numpy, BRAN/wind/wave arrays, sibling envs, all absent.
- **Notes:** Conclusion is a negative/"cannot resolve" claim and is supported by the shipped tables. Caveats: (1) README top table uses the unshifted (pre-6 h-lead-correction) wind and is labelled historical; use the corrected rows. (2) Not reproducible here: depends on ../../flap* siblings and private arrays; links to sibling READMEs and `WIND.md` (coordinator audit) are dead in this folder. (3) Réunion/WA/touch counts are model-internal; CIs are simulation-noise only (shared flow fields, repeated starts). (4) Many scenarios were defined after seeing earlier results (README admits this); treat as exploratory. (5) 120 km separation vs grid resolution means sign flips are expected.

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** phase.csv +6 h row: coarse 9.609 vs 18.354%, native 14.087 vs 8.405% (matches the 14 Dec section). touchsummary native v6: near 2408/2311, first touch 29/24, dry-near-no-touch 514/484. censorsummary native nearest: 397/341. All match the README.
- **Ledger rigor notes:** Heavily staged. Freeze files (PLAN, STABILITY, WEST, FACTOR, NOVEMBER, MONTHLY) say which checks came after results. The top table is pre-wind-correction and is labeled "historical". Negative claim, so overclaim risk is low. One untidy point: the top late-2014 table still shows the uncorrected 12 h values.
- **Location relevance:** NONE. Explicitly no search ranking.
- **Dropped threads:** (1) The README says "earlier time-resolved products including Réunion require separate checks" after the +6 h fix. The dense section re-did Réunion, so this is done. (2) "Independent trajectories near the shore are needed": flappassage and flapmemoryhour address this partly.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 1 extension-less raw/cached data chunks.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
