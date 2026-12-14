# Referee record: flapjoint

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Replicating Tetrick (2026) ocean-colour anomaly at 89–94E 37–39S: is the late-March 2014 peak reproducible and how distinctive/timed is it vs 2003–2023(24)?
- **Headline:** Late-March peak reproducible; but chlorophyll, POC and Kd490 were already ranked first of 21 years in Feb 10–Mar 5 (also vs 2024); 7/8 Table-3 ranks replicate (PIC does not); VIIRS agrees (not shipped); cannot identify a plane/debris
- **Numbers rerun:** Stdlib recompute from table3.csv, timing.csv, panel.csv, correlations.csv: Table 3 rank match 7 of 8 (PIC 9 vs printed 7) ✓; unweighted z 4.3144/3.4743/3.3399 (README 4.31/3.47/3.34) ✓; day-41/49/57 (Feb 10–17, 18–25, Feb 26–Mar 5): 2014 rank 1 for all three variables, coverage 0.577/0.929/0.997, pair wins 19/19, 19/19, 20/20 = 58 per variable ✓; 103 eligible year-date combos (+5 in 2014 all_top, no other year, also with 2024 extension) ✓; 50% coverage gate keeps 3 of 5 2014 dates, 25% gate day 81 min z = 3.54 ✓; n=20 pairwise r 0.924–0.983 ✓. 1,056 grid hashes (sources.csv) / NASA grids and panel.py/checks.py not rerun (netCDF/numpy, grids absent). VIIRS (flapviirs) claims not checkable here.
- **Notes:** Wording is careful. Notes: (1) "first of 21 years" in February for a spatial box selected from the very paper being replicated (README says site/variables are selected) — no look-elsewhere correction, ranks of three highly correlated variables (r 0.92–0.99) are one test, not three. (2) Feb-10–17 coverage is only 58% of the box; comparisons are restricted to ≥25% shared area and sensitive to cloud pattern. (3) The 58 'comparisons' per variable overlap and are correlated. (4) "Elevated colour before the loss rejects an onset entirely after March 8" holds only for the broad regional elevation; README correctly leaves a smaller March-8 perturbation unresolved. (5) PIC discrepancy unresolved.

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** table3.csv: z 4.3144/3.4743/3.3399 vs printed 4.32/3.48/3.36. PIC rank 9 vs printed 7. timing.csv days 41/49/57: all three rank 1, pair wins 19/19, 19/19, 20/20 (=58), coverage 0.577/0.929/0.997. panel.csv: 103 combos, all_top only in 2014 (days 65–97).
- **Ledger rigor notes:** PLAN 66cbd2c and BEFORE 74674e4 come before results. BEFORE was written after seeing March–April, which is disclosed. Correlations among the three bands (0.92–0.98) are disclosed.
- **Location relevance:** NONE. It weakens a third-party ocean-color signal as an MH370 marker, since the elevation predates the loss.
- **Dropped threads:** PIC rank discrepancy (9 vs 7) unresolved. "A smaller additional perturbation around March 8 remains unresolved" (flapviirs exists but only daily coverage on Mar 8 was 24.8%).

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 1 x .log.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
