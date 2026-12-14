# Referee record: flappassage

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** In the NOAA GDP six-hourly drifter archive (1986–2025), how often does a drifter that comes within 100/50 km of Réunion, Mauritius, Madagascar or Mozambique carry a coded grounding within 30 days vs escaping?
- **Headline:** Réunion 100 km: 4/87 first approaches coded as local grounding (4.6%, Wilson 1.8–11.2%), 71 escaped beyond 200 km, 9 retained, 3 censored; Mauritius 15.4%, Madagascar 17.7%, Mozambique 25.9%; no inference to debris/beaching time/crash
- **Numbers rerun:** Stdlib recount of primary_events.csv (889 events) and primary_summary.csv: Réunion100 87 = 4 ground/71 escape/9 retained/3 censored ✓; Réunion50 67 (4/58/1/…); Mauritius50 78 → 12 ground, 59 escape; Madagascar50 441 → 78/318/13; Mozambique50 216 → 56/132/3 ✓; Wilson 1.8–11.2%, 0/28 → ≤12.1%, 4/58 → 2.7–16.4% ✓ (recomputed independently); the four IDs 24746, 32937, 57895, 70854 (years 2003–2009, endpoint 3.97–17.75 km, README 4.0–17.8) ✓; 'returned' = 2 ✓; attached/lost split 28/58/1 ✓. RAW.SHA: 7 listed raw files absent (gdp.csv.gz etc.), PRODUCTS.SHA OK for shipped products; study.py/checks.py/independent.py not rerun (numpy + raw 64 MB archive absent).
- **Notes:** Wording is conservative and matches counts. Caveats: coded 'ground' = official death code 1 + endpoint ≤25 km + date within 24 h (an attribution proxy) — four events, all 2003–2009; 'escape' = fix >200 km (71/87) and early exits can return (2 by day 30; 9 eventually); six-hour kriged tracks can miss brief groundings; cohorts overlap across sites and share weather; no drogue effect can be inferred (0/28 attached vs 4/58 lost, intervals overlap); percentages must not be transplanted to debris. The join-integrity (558/1,164 matches), Natural Earth, and 1,553-point projection checks are prose-only here.

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** Recounted primary_events.csv: Reunion100 87 = 71 escape, 4 ground (IDs 24746, 32937, 57895, 70854), 9 retained, 3 censored. Mauritius50 78 with 12 ground. Madagascar50 441 with 78. Mozambique50 216 with 56. Exact.
- **Ledger rigor notes:** PLAN e57a00f plus 2 more locks come before results. Additions after inspection (strict test, post-escape counts) are disclosed. Wilson and year-cluster intervals are reported.
- **Location relevance:** NONE. Bears on Réunion arrival modeling, not crash site.
- **Dropped threads:** None.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 1 x .gz, 2 x .zip.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
