# Referee record: flapmemoryhour

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** With hourly NOAA GDP estimates, can the recent (−6…0 h) or gapped (−12…−6 h) drifter velocity forecast position near Réunion/Mauritius better than staying put?
- **Headline:** Position persistence survives a 6 h gap (5 undrogued IDs <50 km: 6 h error 9.42 stationary vs 3.36 recent vs 4.62 gap km); cross-shore forecasts deteriorate sharply close to land; no landfall prediction
- **Numbers rerun:** Stdlib recompute from aggregate.csv, by_id.csv, roughness.csv: headline table 4.77/1.65/2.31, 9.42/3.36/4.62, 18.57/7.24/10.26, 35.90/18.63/23.68 km on 5 IDs/561 origins ✓; drogued 41339 6 h 3.60/2.36/3.14 (69 origins) ✓; per-ID table (e.g. 101580 11.16/3.87/4.57; 109538 12.75/3.32/6.12; 24 h 49.11/28.47/40.77) ✓; IDs beating stationary 5/5 at 3–12 h, 5 (recent)/4 (gap) at 24 h (101664 gap 23.66 > 21.95) ✓; <25 km 12 h position 18.37/11.28/14.84 and coast 10.60/8.72/12.30 ✓; non-overlapping reversal 13.38/7.15/9.72 ✓. Not rerun: scripts need numpy/zarr + ../../flapcoastref raw; SHA/manifest of raw not verifiable.
- **Notes:** The "forecast" uses a smoothed/kriged hindcast product that can use observations from both sides of a time, so recent/gap velocity may carry future information; README says it's not a true forecast and that the smoothing-vs-physics split is unidentified (a 36 h-knot null reproduces gap ratio 0.48 with no velocity memory; a 72 h filter mimics several summaries). Only 5 undrogued IDs (3 within 25 km, 5 non-overlapping histories at <25 km), overlapping hourly origins, shared weather; no population claim. "Survives" should be read as "in this product", not "real drift persists".

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** From scores.csv (flag 0, coast <50 km): 5 IDs, 561 origins. Equal-ID means 3 h 4.77/1.65/2.31, 6 h 9.42/3.36/4.62, 12 h 18.57/7.24/10.26, 24 h 35.90/18.63/23.68. Exact.
- **Ledger rigor notes:** PLAN da41412 comes before results. The README itself shows a smoothing counterexample (a 72 h filter mimics the summaries), which is honest. Only 5 IDs.
- **Location relevance:** NONE
- **Dropped threads:** It needs irregular, timestamped raw Argos fixes and a past-only estimator to separate memory from smoothing. Not done.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Excluded as over 500 KB each (path, bytes, SHA-256):
  - `scores.csv`, 8699975, `862a8d28538a336a9a29e66f615edb2a1dbc1031b94dd5619cd091ec4733bce1`
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
