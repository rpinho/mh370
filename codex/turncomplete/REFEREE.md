# turncomplete: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Complete the native 5 m check of the 370 overview-positive endpoints from turnnative.
- **Headline:** 51 of 420 endpoints are blank in the nominal displays. Of the 370 checked here, one (row 327) loses coverage.
- **Numbers rerun / recomputed:** `results.csv` (370 rows): `all_blank` = 1 (row 327). Deep Tow coarse=1 → visible 369 / 1 lost. AUV coarse-positive 47 → 45 visible; lost rows 17 and 378. DHJ-covered 93 (65×256, 28×0). Row 327: nearest Deep Tow pixel 12.037 m, 538 within 100 m, 60,998 within 1 km, AUV 0 in 1 km. `mapped.csv`: 50 rows with `display`=0 plus row 327 = 51.
- **Notes:** (1) `windows.npz` absent, so `audit.py` was not rerun. (2) The 12.037 m, 538 and 60,998 figures are in `results.csv` and `result.txt` only. (3) Counts are for **display pixels**. A blank display pixel is not evidence of an unsurveyed seabed, and the README says so. (4) Row 327 is blank at center in both Deep Tow and AUV but has visible pixels 12 m away, so the "39 blank 1 km disks" count is unchanged. Downstream studies (turnreach, turnsurvey, turntracks, warmturn) use the 50/39/37/29 classifications from the overview, which is the more conservative set. (5) The "overview averaging hides a single zero" mechanism is shown synthetically only. The source algorithm is not identified.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **HOLDS**
- Ledger check: results.csv: 370 rows, all_blank = 1 (row 327) ✓. AUV coarse+ / native− at rows 17 and 378 ✓. Row 327 has its nearest Deep Tow pixel at 12.037 m and 538 within 100 m ✓.
- Rigor notes: Freeze 26e0961 came before results. All 370 were checked with no selection. The half-cell convention error was tested. Byte-range receipts are present.
- Location relevance (ledger): NONE
- Dropped threads: None. The synthesis is taken up by aispriority.

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 16 files, 162,208 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `dir:./.git`: vcs/env/cache/scratch duplicate dir
- `windows.npz`: excluded type (.npz), 120202 bytes, sha256 9d449726e80627ee683c683b3c94ab3c6b3ce3b91e91ea965eaa82f32bfbfc75

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
