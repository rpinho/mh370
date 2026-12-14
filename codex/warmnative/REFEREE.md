# warmnative: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Does native 5 m Deep Tow imagery exist at the additional 399 modeled contacts?
- **Headline:** All 399 101×101 windows contain varying imagery with no zero cells (42–255).
- **Numbers rerun / recomputed:** `mapped.csv`: 399 rows, all `passed`=1, all `display`=1 and `dt`=1, 399 unique coordinates. `result.txt` arithmetic: 399 × 101² = 4,070,199 cells; distinct 1,063,126; shared with the earlier 105 = 190,616; extra 872,510 = 1,063,126 − 190,616; groups 466,463 + 152,494 + 444,169 = 1,063,126. Tile-straddling 49 + 92 − 8 = 133. Max center offset 3.447 m.
- **Notes:** (1) `native.npz` absent; `audit.py` not run, so image content is not rechecked. The window statistics are taken from `result.txt` and are internally consistent. (2) "Imagery present" is not "inspected" or "good quality". The README says so. (3) The 399 contacts are branches of shared trajectories, so the counts are not independent samples. (4) Agreement between the two batches cannot detect a shared georeferencing error.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **HOLDS**
- Ledger check: native.npz: shape (399,101,101), uint8, min 42, max 255, zero count 0 ✓. 399×101² = 4,070,199 cells ✓.
- Rigor notes: Freeze 7f2856a came before extraction. 2,717 overlapping pairs agree. Shared pixels with the earlier 105 contacts agree.
- Location relevance (ledger): NONE: the contacts lie on imaged seabed. Imaged does not mean inspected (stated).
- Dropped threads: None.
- **Added from the ledger (referee did not raise this):** The ledger reviewer (with NumPy) checked native.npz directly: shape (399,101,101), uint8, min 42, max 255, zero count 0. This confirms the image-content claim the blind referee could not recheck.

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 12 files, 99,073 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `dir:./.git`: vcs/env/cache/scratch duplicate dir
- `native.npz`: excluded type (.npz), 3047004 bytes, sha256 261563e4d413652a0a24e53d0bb0ec9016e39710923d2b002e9732bee795f60e

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
