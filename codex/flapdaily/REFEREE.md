# Referee record: flapdaily

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** From the seven archived AMSA/JACC daily search charts, can the first-appearance day of the southernmost searched cluster be bounded?
- **Headline:** Best defensible first-appearance interval is March 31 or April 1; no cell assignable to a single day; April 1 plan matches geometry; nothing about crash location
- **Numbers rerun:** Stdlib recompute from window_stress.csv, windows.csv, challenge_plan.csv, ambiguity.csv, shift.csv, april1_compare.csv: 5,887 seen / 19 contradictory / 3,014 bounded / 926 two-day / 466 Mar31–Apr1 (460 south, 11,648.6 km²) ✓; 0 unique at 15 km ✓; margin 35/100 km → 360/51 south ✓; no-margin 181 unique & 459 contradictory ✓; plan overlap 0/460 Mar31 vs 460/460 Apr1 at 15 km, 100/409 Mar31 at 35/100 km ✓; ±0.15° shift 324 of 448 ✓; JACC IoU 0.969, nominal 220,185 km² ✓. RAW.SHA: 17 OK, 43 listed files absent (PDFs/images); PRODUCTS.SHA 34 OK, secondary.geojson, increments.npz, nominal.npz, official.npz (and windows.npz) absent. Pipeline (replay.sh) not rerun: needs numpy/ffmpeg/raw PDFs.
- **Notes:** The cell-level claims depend on image processing of raw charts that are not shipped, so detection thresholds can't be re-derived here; only the derived tables check out. Headline "best defensible" is a judgement: the interval is conditional on cumulative-map consistency, calendar/time-zone labels (README admits the date labels could shift by a day; 'Mar 31 or Apr 1' is a chart label, not a verified UTC day of flying), yellow plan overprint hiding the intervening chart, and 35 km-margin sensitivity cuts the count from 460 to 360 and 100 km to 51. Plan polygons ≠ actual coverage. Secondary (Nesterov-digitised) numbers (448/460, 324) are on digitisations, not verified coverage. Wording largely hedged appropriately; no crash-location claim.

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** windows.npz: 5,887 cells ever gray, 19 contradictions, 3,014 bounded, 926 in the shortest window, 466 Mar31–Apr1 cells of which 460 are south of 34.5S. Exact match.
- **Ledger rigor notes:** Many precommits (b950cf4 … 846fa76) before the result. Failed checks are kept (hatch calibration, perimeter test). Honest.
- **Location relevance:** NONE. This is search-coverage timing, not aircraft location.
- **Dropped threads:** Decisive follow-up stated: an unoverprinted March 31 layer or the original daily AMSA GIS files with crew logs. No sibling obtained these (needs a data request).

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 7 x .html, 1 x .jpg, 1 x .mp4, 4 x .npz, 12 x .pdf.
- Excluded as over 500 KB each (path, bytes, SHA-256):
  - `secondary.geojson`, 637697, `de479bae15bdf28b2dc1adf55b19d9a4b60cf85e93e52ed6fd9c5cfdef74c8e6`
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
