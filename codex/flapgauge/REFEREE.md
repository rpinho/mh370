# Referee record: flapgauge

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Are there measured (not modelled) current components with UTC/depth around Réunion/Mauritius, Mar 2014–Jul 2015, available for checking drift models?
- **Headline:** Only one public timestamped component record found: FNCM L'Atalante ADCP transect west of Réunion on 3 Dec 2014 (173 vetted vectors at 52.34 m, 162 within 100 km, closest 35.93 km); SWAC station only gives summary stats; no Mauritius time series; searches incomplete
- **Numbers rerun:** Stdlib recompute from fncm_local52.csv / fncm_firstbin.csv / swac_table.csv / samples.csv: 224 local profiles, 175 good first bins, 49 QC-4 first bins, 173 at 52.34 m (+1 each at 124.34/148.34 → also 76.34 appears in the 1,418-row file) ✓; 162 within 100 km, closest 35.930 km ✓; time span 03:26:42–10:52:45 UTC (03:30:47 first good-52 m vector) ✓; 1,418-row broader crossing ✓; swac means 0.20/0.23/0.16 m/s at 5/9/41 m ✓; FABB 4,010 local timestamps 2006–10, zero in window ✓. RAW.SHA: ~211 entries unverifiable (only .meta.json files shipped; no NetCDF blocks/PDFs); PRODUCTS.SHA OK where present. count/audit/surface/controls not rerun (numpy, netCDF raw absent).
- **Notes:** A data-availability inventory, not a result about currents; wording is appropriately limited ("incomplete searches cannot rule out other archives", failed queries ≠ zero counts). Caveats: negative findings (no other local timestamped current data; no Mauritius series) depend on catalogue/API queries that cannot be replayed here; the one usable transect is a single ship track sampled every few minutes at 52 m (not surface), with tides and shipboard processing; the SWAC numbers are pooled over two campaigns including Jan–Feb outside the window and are tidal-mean speeds, not daily vector means. The 'closest 35.93 km' is to the island centre point 55.53E 21.12S, not shoreline.

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** fncm_local52.csv: 173 rows, 162 within 100 km of 55.53E 21.12S, closest 35.93 km. Exact match.
- **Ledger rigor notes:** PLAN e411b70 comes before the search. Blocked or timed-out sources are explicitly not counted as zeros. Good.
- **Location relevance:** NONE
- **Dropped threads:** "Depth-matched transect check" at 52 m: done later in flapshipref/flapcross. Raw SWAC components were not obtained (see flapgaugetime).

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 9 x .nc, 3 x .pdf, 93 extension-less raw/cached data chunks.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
