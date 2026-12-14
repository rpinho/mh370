# wavewindow: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Were wave heights at the hypothetical launch rougher than at pickup, for the logged Armada 86 05 track?
- **Headline:** Both models give Hs > 4 m at launch and < 3 m at pickup (NOAA 4.28 / 2.93 m, ECMWF 4.43 / 2.78 m).
- **Numbers rerun / recomputed:** Recomputed from `track.csv` (369 fixes) with stdlib code: launch index 235 (10 Dec 21:30) NOAA 4.278 and ECMWF 4.427 m; pickup index 365 (13 Dec 14:30) 2.932 and 2.778 m; both at the 0.943 empirical rank; pair maximum rank 197 of 239. Median model difference 0.268 m, max 0.559 m. Threshold disagreements 101 (3 m) and 3 (4 m). Six-hour mean range 2.242–4.760 (NOAA) and 2.383–5.024 m (ECMWF). Max hourly change 0.180 and 0.255 m. Low-speed (≤1 kt) displacements 167 of 368. Spearman −0.1106 and +0.0182; shifts as extreme 248 and 315 (README 316; difference attributable to my spherical speed vs WGS84). `windows.csv` values match the README table.
- **Notes:** (1) `waves.npz`, `positions.npy` and the `.gitignore` are absent, so the interpolation from raw fields was not re-run. Values at the fixes come from `track.csv`. (2) **Modeled wave height at 0.25–0.5°, not on-deck conditions.** The two products share observations. No handling limit exists, and 4 m vs 5 m changes the verdict. The README says so. (3) "Launch" and "pickup" come from a hypothetical itinerary in `../mission_reality`, which is not in this batch. The comparison applies only to those times. (4) The ship-speed association is descriptive. With circular shifts 248 of 368 and 315–316 of 368 are as extreme, so no association is shown.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **HOLDS**
- Ledger check: windows.csv matches the table (NOAA 4.21–4.46, ECMWF 4.37–4.61, pickup 2.93 / 2.78–2.79) ✓. I recomputed from track.csv: the models disagree at 3 m on 101/369 fixes and at 4 m on 3/369; median difference 0.268 m, max 0.559 m; 167/368 half-hours at ≤1 kt ✓.
- Rigor notes: Plan da867f5 and STRESS were committed before extraction results. The thresholds are explicitly hypothetical.
- Location relevance (ledger): NONE
- Dropped threads: The onboard handling log and sea-state limit are not public; no follow-up is possible from public data.

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 14 files, 74,518 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `.gitignore`: excluded type (.gitignore), 13 bytes, sha256 32dae3052f331ee34d628ef535709b301259a45df7c7522c4d35dcf49873f00b
- `dir:./.git`: vcs/env/cache/scratch duplicate dir
- `dir:./__pycache__`: vcs/env/cache/scratch duplicate dir
- `positions.npy`: excluded type (.npy), 6032 bytes, sha256 f10c08c303262fc664e6fa54c72f30b5d9c10270ded43309a9fa6cc769c3acef
- `waves.npz`: excluded type (.npz), 39927 bytes, sha256 27f3bdfad17656b8a1e28fcf7b2bbb33785185eafb5a2c5ad45ac0a08d64479b

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
