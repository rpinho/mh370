# Referee record: flapmemory

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** For drifters in coastal cells that BRAN marks as land, does carrying the last wet velocity (or using observed prior movement) improve the 6-h displacement forecast vs nearest wet node? Fixed-gauge side check.
- **Headline:** Actual recent movement helps predict 6-h displacement; last modelled current does not transfer the advantage; Mauritius (unseen) has the same direction as Réunion; no contact/crash rule follows
- **Numbers rerun:** Stdlib check of summary.csv, station.csv, phase.csv, trace.csv: Réunion 12 IDs/90 starts nearest 6.44, carry (hold12) 6.87, prior 5.04, gap 5.96, no-motion 7.28 ✓; Mauritius 17/120: 3.95, 4.01, 3.02, 3.78, 3.90 ✓; Mauritius difference −0.062 km (ID bootstrap −0.132…−0.001), leave-one-ID-out keeps it unfavourable ✓, 49 'changed' starts CI −0.324…+0.012 includes 0 ✓; lost-drogue Mauritius gap 4.54 vs nearest 4.36 ✓; gauge: 126 samples, chart mean 0.0518, BRAN 0.0507 (2.5 m), Spearman +0.090, weighted ρ 0.110, 1,082/8,192 rotations ✓. OUTPUT.sha256 all OK; INPUT.sha256 raw files not verified (absent). extract/compare/mooring scripts not rerun (numpy, raw absent).
- **Notes:** The README labels −0.062 km an "improvement"; it is actually carry being 0.062 km (1.6%) *worse* than nearest-wet, a small effect on 17 IDs. Réunion's carry-vs-nearest interval (−1.01…+0.008) includes zero, so "same direction" is a sign agreement, not independent significance. The "prior observed" benchmark uses actual earlier drifter positions that a free-running model lacks (README says so) and is partly just autocorrelation of kriged 6-h estimates. IDs share currents/weather; intervals are descriptive. The fixed-gauge section is a pixel readout of a smoothed plot (see flapgaugetime).

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** Equal-ID means from forecasts.csv: R nearest 6.443, carry(hold12) 6.869, prior 5.044, zero 7.281. M nearest 3.947, carry 4.010, prior 3.016, gap 3.777, zero 3.902. Exact.
- **Ledger rigor notes:** PLAN 3e10846 and FIXED 71017f7 come before evaluation. Mauritius was held out and the predeclared transfer criterion failed. Reported straight.
- **Location relevance:** NONE
- **Dropped threads:** None.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 1 x .das, 52 extension-less raw/cached data chunks.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
