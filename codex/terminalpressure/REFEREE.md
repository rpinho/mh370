# terminalpressure: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** What first heights and speeds do the last two radio bursts allow, under tightened tolerances?
- **Headline:** The bursts are compatible with first heights near 4 km or near 12 km depending on assumed time since power loss. Descent rates cluster tightly (21.5–25.3 and 74.9–78.8 m/s).
- **Numbers rerun / recomputed:** `counts.csv`: 46,896 cases; 22,602 pass flight limits; 19,166 pass timing; 956 pass Doppler; ±10 Hz gives 876 and 1,019. `narrow.csv` (146 rows, 143 `narrow=1`): 93 of 94, 30 of 32, 20 of 20. Heights 10.67–11.95 / 7.49–8.58 / 3.98–4.81 km; first TAS 291–386 / 349–380 / 337–344 kt; sink0 21.5–25.3 and sink1 74.9–78.8 m/s. `checks.csv` max energy error 0.0049 m and `narrow.csv` 0.0072 m (README "below 0.008"). `cases.csv` has 956 rows, all kin=1. 24 of 24 checks pass.
- **Notes:** (1) `all.npz` is excluded; the replay (`screen.py`) was not run. (2) **The 4 km vs 12 km split is an artefact of the three assumed cutoff times** (120/240/360 s), as the README says, with 240 s in between. The result is not a bound on height. (3) Heights depend on an assumed −38 Hz oscillator correction, imposed descent profile and a nominal-endpoint weather column. Both integrators share weather, ephemeris and drag law. (4) Three of the 146 shortlist cases fail the tighter threshold when recomputed. Cases outside the shortlist might also change. Counts are search-grid counts, not probabilities.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **HOLDS**
- Ledger check: counts.csv sums: 46,896 / 22,602 / 19,166 / 956, and 876 / 1,019 at ±10 Hz ✓. I recomputed narrow.csv: 143/146 pass (93/94, 30/32, 20/20). Heights 10.67–11.95, 7.49–8.58, 3.98–4.81 km; TAS 291–386, 349–380, 337–344 kt; sink rates match ✓.
- Rigor notes: The grid and cutoffs were frozen (a489bc0) before results. The report says plainly that the height split is imposed by the 3 chosen cutoff times. The overflow defect was repaired and disclosed.
- Location relevance (ledger): NONE: the route to 37.75S is fixed, with no retargeting.
- Dropped threads: The oscillator correction is untested here (warmref later did it). Fuel and early-timing issues are carried by pressurefuel and pressureearly. Nothing new is dropped.

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 12 files, 380,307 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `all.npz`: excluded type (.npz), 4279165 bytes, sha256 65cfc268f7c5504d8c4fec5d5fd1e2b7cfb94927020245b6ff617343ed25820b
- `dir:./.git`: vcs/env/cache/scratch duplicate dir

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
