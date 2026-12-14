# warmref: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Do the last two signals depend on receiver warm-up, and does a paired restart correction change which tight trajectories fit?
- **Headline:** None of the 39 tight no-drift trajectories fits the paired restart correction at ±13 Hz. With the full grid, 262 tight matches with restart vs 39 without, and no overlap.
- **Numbers rerun / recomputed:** `final.txt`: ±13 Hz all=5,169, none 255, coupled 912, both 30; half ±6.5: 3,524 timing, none 39, coupled 262, both 0; −28/+18: 759 / 1,907 / 312 / early 14; selected 39 → coupled 0 at ±13, 39 at wide noise. `overlap.csv` 30 rows, `profiles.csv` 262 unique rows, all within the 17–130 Hz acknowledgement range. `early.txt`: 8 / 67 (connector), 53 / 67 (pressure), 55 / 66 (ground compensation) at ±5 / ±7 Hz; ACK shift 104.93–120.81 Hz; first request 10.2–26.3 below; 16.753–19.288 Hz extra; 0 feasible warm-ups. Drop 178–184 and 132–230 Hz. Hashes OK.
- **Notes:** (1) Replay needs `logonshift`, `poweredjoin` and NumPy; not rerun. (2) **Convention sensitivity is large.** The early-flight pass count at ±5 Hz moves from 8 to 55 depending on how aircraft velocity is projected. No equipment record settles this. The headline depends on assumed Holland-style offsets (17–130 Hz, request 0–6 Hz above acknowledgement) taken from much longer outages. (3) "No trajectory belongs to both tight sets" holds at half tolerance only. At ±13 Hz 30 overlap. (4) Both models share starting states, weather, geometry and the −38 Hz correction. More passes with a restart does not favor a restart, as the README says.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **HOLDS**
- Ledger check: final.txt counts match every table cell (255/912/30/0; 39/262/0/0; 759/1,907/312/14) ✓. I recomputed: all 262 profiles.csv rows satisfy ack 17–130 Hz, request−ack 0–6 Hz, and both bursts within ±6.5 Hz after correction (262/262). Early check 8/67, 53/67, 55/66 ✓.
- Rigor notes: Prereg fb445bd came first. The report itself says the restart model has extra freedom, so higher pass counts cannot favour it.
- Location relevance (ledger): NONE. hotwater shows the 399 new contacts lie within 1.87 km of the earlier 105.
- Dropped threads: The frequency convention (surface-scaled vs horizontal velocity) changes the early fits from 8 to 55 passes, and no equipment record has resolved it. No later study did.
- **Added from the ledger (referee did not raise this):** The ledger adds that no later study resolved the frequency-convention question (8 vs 55 early passes).

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 12 files, 58,686 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `dir:./.git`: vcs/env/cache/scratch duplicate dir
- `dir:./.scratch`: vcs/env/cache/scratch duplicate dir

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
