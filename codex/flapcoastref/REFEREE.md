# Referee record: flapcoastref

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Does hourly vs six-hourly NOAA drifter product cadence change which drifters pass within ~5–50 km of Réunion/Mauritius (Mar 2014–Jul 2015)?
- **Headline:** Drifter 133651 closest to Réunion: 5.39 km (hourly, 04 UTC) vs 6.99 km (six-hourly, 06 UTC); cadence alone can change a 6 km screen; 1/2/3/4 undrogued drifters within 10/20/25/50 km of Réunion, 0/0/0/2 Mauritius
- **Numbers rerun:** Stdlib recompute from closest.csv, sensitivity.csv, displace.csv: 5.386/6.989/7.042/6.483 km ✓; phase range 5.39–7.46 ✓; Mauritius 32.42/33.46, sep 1.47 ✓; island-centre 35.84/65.99 ✓; counts within 10/20/25/50 km (Réunion 1/2/3/4; Mauritius 0/0/0/2) ✓; 00→06 UTC vectors 12.71/12.35, diff 0.39 ✓; 1,536 undrogued windows median/p95 0.206/0.793 ✓; Réunion-50 km 69 windows 0.218/1.019 ✓; Mauritius 25, 0.372/0.751 ✓; max 4.87 ✓. raw/6hour.csv, osmc*.csv, zarr/zalt/z6 json match manifest SHA-256. Pipeline (verify/controls/freeze/metrics) not rerun: needs numpy/shapely/pyproj and absent raw (hourly.csv, GSHHG zip, zarr chunks — ~all of raw/ absent).
- **Notes:** Hourly-based statistics in the matched-estimates table (n=1783/8897/…, medians 0.140/0.456…) and the 10,681/1,806 counts cannot be rechecked: hourly.csv and match.csv are not shipped (only six.csv, displace.csv, closest.csv, sensitivity.csv). Caveats: Argos drifter positions are model-estimated; the 5 vs 7 km difference is within real position/shoreline uncertainty, so the claim is correctly only "cadence can change a screening decision"; "undrogued" = NOAA's inferred drogue flag; samples are serially correlated and not an error vs ground truth; distances exclude islets/reefs; the control claims (4,096 injected offsets, 53,248 false pairs …) are prose-only here.

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** closest.csv: 133651 R hourly 5.38641 km at 2014-09-19T04, six-hour 6.98937, lin-interp 6.48286, thinned 7.04182. Undrogued counts within 10/20/25/50 km of Réunion are 1/2/3/4 (133651, 101664 15.41, 109538 24.08, 101580 32.03). Mauritius within 50 km: 2 (133651 32.42, 109286 37.78). hourly.csv 10,681 rows and six.csv 1,806 rows, as stated.
- **Ledger rigor notes:** PLAN 06c8772 comes before results. Good controls (4,096 injections, scrambles). The README states that the ERDDAP regional query alone would have missed 7 IDs, which is a useful catch.
- **Location relevance:** NONE
- **Dropped threads:** None.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.deps`, `.git`, `check/.git`, `check2/.git`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 3 x .das, 3 x .gitignore, 1 x .html, 2 x .log, 1 x .nc, 3 x .xml, 1 x .zip, 847 extension-less raw/cached data chunks.
- Excluded as over 500 KB each (path, bytes, SHA-256):
  - `match.csv`, 1519737, `f7c0212b08756c030a808fd7f6aca66930397bc00b1537e797be8621a8fbdf28`
  - `hourly.csv`, 1191427, `0e3b4bf50066eb1a62fe92cda1f0256bfd6f49dd1ca939dd7c6aac005656398d`
  - `check2/match.csv`, 1519737, `f7c0212b08756c030a808fd7f6aca66930397bc00b1537e797be8621a8fbdf28`
  - `check2/hourly.csv`, 1191427, `0e3b4bf50066eb1a62fe92cda1f0256bfd6f49dd1ca939dd7c6aac005656398d`
  - `check/match.csv`, 1519737, `f7c0212b08756c030a808fd7f6aca66930397bc00b1537e797be8621a8fbdf28`
  - `check/hourly.csv`, 1191427, `0e3b4bf50066eb1a62fe92cda1f0256bfd6f49dd1ca939dd7c6aac005656398d`
  - `raw/hourly.csv`, 1568090, `d634ed1289bee7e407725171932accfa6c89e0ffdea5efc29bedc38be34f1542`
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
