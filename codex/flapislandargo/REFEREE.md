# Referee record: flapislandargo

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Did any Argo float surface within 100 km of Réunion or Mauritius (Nov 2014–Jul 2015), and in particular at the time of the Dec 3 2014 FNCM transect?
- **Headline:** Only one float (1901793) — 5 GPS episodes, 10 fixes, Jun–Jul 2015, 60.05 min total, 60.75–83.96 km from Réunion centre, none within 100 km of Mauritius; none at Dec 3 2014
- **Numbers rerun:** Stdlib recompute from episodes.csv, hits.csv, inventory.csv, selection.csv: five episodes, Σdt = 60.048 min ✓; Réunion distances 60.752–83.961 km ✓ (mine 60.75–83.91 on spherical R); Mauritius distances ≥ 186 km for the episodes, nearest non-episode pair 106.428 km (inventory min_ma) ✓; 20 local hits (within=1), 26 unrelated Dec-window hits with within=0 ✓; 363 candidate files/243 floats, 150 files/97 floats checked ✓; 151-row inventory. indices.sha256: the two Argo index files (../../flapargo/raw/ar_index_global_*.gz) and 3 others absent, so selection can't be re-derived; index/run/episodes/validate not rerun (needs numpy/netCDF + trajectory raw).
- **Notes:** Negative-result inventory limited to GDAC indices dated 13 Dec 2026; the README states omissions are possible (bounds errors, floats without dated profiles). Distances are to island centres (Réunion 55.53E 21.12S; Mauritius 57.55E 20.25S), not shorelines; the Mauritius 100 km test is marginal (106.4 km; 96.8 km if centre is shifted 0.1°) — correctly flagged. The 35,789-record count and the independent spherical re-check are prose-only here. Two fixes per episode give net motion only; no velocity or current inference.

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** episodes.csv: dt sum 665.28+959.04+665.28+717.12+596.16 = 3602.9 s = 60.05 min. Distances range from 60.752 to 83.961 km. Match.
- **Ledger rigor notes:** No PLAN (inventory study). Limits of index-based screening are disclosed.
- **Location relevance:** NONE
- **Dropped threads:** None.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`, `__pycache__`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 1 x .gitignore.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
