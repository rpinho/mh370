# twocalls: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Does a shared constant offset on the voice-call C-channel frequencies let all 153 routes meet ±7 Hz?
- **Headline:** At nominal offsets every route misses; subtracting 2 Hz brings all 80 readings inside tolerance on all 153. The shared interval is about −2.94 to −1.33 Hz.
- **Numbers rerun / recomputed:** `intervals.csv` (153 rows): max lower −2.943, min upper −1.335. At correction 0: 0 routes pass; at −2: 51 / 51 / 51; at −1: 42 / 30 / 43; at −3: 51 / 51 / 47. The "other tests pass" counts are 29 (least squares), 51 (timings) and 46 (joint) and are unchanged at −2 Hz. `calls.csv`: 80 rows (29 on 3730, 22 on 373E, 29 on 3737); 51 early and 29 late. Max finite-difference difference 1.8e-6 Hz. Hashes OK.
- **Notes:** (1) Replay needs `earlierarc`, `longwidth`, `uniformfit`, `dynamics` and NumPy; not rerun. (2) **Wording.** "Missed at least one voice reading by over 7 Hz" can be misread as an excess of 7 Hz. The truth is that the discrepancy exceeds the 7 Hz tolerance. The required shift is only 0.24–3.97 Hz. (3) The −2 Hz is a sensitivity probe, not a measurement. The README says so. The Hz values are integers, so the intervals reflect quantization. (4) The lower end of the shared interval (−2.94) comes from the early call and the upper end (−1.33) from the late call. The early call alone would allow up to +5.7 Hz and the late call alone down to −8.5 Hz. Three channel IDs share one correction, and allowing separate corrections would loosen the result. (5) The three fit families reuse data, and the joint fit used the earlier call summary.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **SUPERSEDED by cbias (and allchannels). The numbers agree; the framing does not.**
- Ledger check: intervals.csv: I recomputed the intersection as −2.943 to −1.335 Hz ✓; 0/153 contain 0 Hz, 153/153 contain −2 Hz ✓. Per-family counts 29/51/46 match src.log ✓.
- Rigor notes: Plan bbbe799 came before results. The weak point is the criterion: every single reading must be within 7 Hz. cbias (same day) shows the published model treats 7 Hz as a standard deviation. Under the published two-epoch test every route passes at nominal. So "nominal fails" comes from the strict cutoff, not from the data. allchannels finds −1.5 Hz passes all frequency checks on 51 fits, while −2 Hz leaves 8 failures.
- Location relevance (ledger): WIDENS: the voice-call check has no real geographic selectivity, so it should not be used to narrow the arc.
- Dropped threads: None. cbias, allchannels and callrate followed up.
- **Added from the ledger (referee did not raise this):** The referee did not flag that this study is superseded by later studies (cbias, allchannels). Its "every route fails at nominal" result comes from requiring each of the 80 voice readings to be within 7 Hz. The published model treats 7 Hz as a standard deviation, and under that model every route passes at nominal. allchannels finds a -1.5 Hz shift passes all frequency checks on 51 fits, while -2 Hz leaves 8 failures. Read this study through cbias: the voice calls do not narrow the arc.

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 7 files, 30,119 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `dir:./.git`: vcs/env/cache/scratch duplicate dir

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
