# turnnative: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Are the 50 overview-blank modeled endpoints also blank at native 5 m resolution?
- **Headline:** All 50 are blank at their containing pixels; 39 have no visible Deep Tow pixel within 1 km.
- **Numbers rerun / recomputed:** `results.csv` (50 rows): `blank_center`=50, `blank_1km`=39; Deep Tow within 100 / 250 / 500 / 1,000 m = 0 / 3 / 5 / 11; AUV 0. Of 37 outside outlines, 36 blank 1 km (one at 18,666 → 583 m). Finite elevation 47 (−3,934.2 to −3,518.7 m); nearest catalogue point 33.363 km. `result.txt` matches the control-327 text and the 13-row inside group (0 / 3 / 5 / 10).
- **Notes:** (1) `tiles.npz` and `depth.npz` absent, so `audit.py` was not rerun. (2) "Blank" means no pixel in that **display layer**. The README says that does not mean uninspected. (3) The nine controls were chosen from the overview, and control 327 turned out to be a false positive. That is disclosed, and turncomplete follows up on it. (4) Neither the catalogue (43 points) nor the depth grid (150 m) bounds actual inspection.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **HOLDS**
- Ledger check: result.txt: 50 blank centers, 39 blank disks ✓. Deep Tow within 1 km for 11 rows (50−11 = 39) ✓. Outside-outline subset: 36/37 blank disks, 1 at 583 m ✓. Nearest catalogue pin 33.36 km ✓.
- Rigor notes: Prereg ff28c4d came first. Paired controls were used. One control (327) failed and was kept as a regression case, which is honest.
- Location relevance (ledger): NONE by itself. aispriority later shows all 39 sit beyond two outer survey edges, not inside internal holes.
- Dropped threads: The acquisition-record follow-up was done (turnsurvey, turntracks); nothing decisive was found.

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 16 files, 134,988 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `depth.npz`: excluded type (.npz), 73999 bytes, sha256 2933ac146ae49e8e33f3c37c2d9a7cdcef84d9ef102c8615c9a76a6b666acbcc
- `dir:./.git`: vcs/env/cache/scratch duplicate dir
- `tiles.npz`: excluded type (.npz), 2469375 bytes, sha256 a2f8e756f4b4a53286dadd7d160482e226125591e820a11d25ca9f939e18a92b

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
