# ulich36: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Does the public map trace's 18:55:37 point match the reported light, and can a direct track from the proposed aircraft position reach ~37.5°S consistently with the radio data?
- **Headline:** The 18:55:37 point lies 16 m from the rounded light and 9.37 km from the proposed aircraft position. A direct track is geometrically possible. (The folder title is "The map trace is in apparent image coordinates".)
- **Numbers rerun / recomputed:** `trace.csv`: 186.099° / 183.725°; map marker 0 m and plane 9,372.7 m; raw 15.66 m; 186° miss 8.96 km for the aircraft. `early.csv`: −28.05 / −15.61 µs (polyline) and −42.82 / −30.11 µs (direct). `lines.csv`: 89.22744°E at 37.5°S, 477.36 kt; residuals −31, +28, 0, −103, −40 µs. `dense.csv`: the 18 latitude ranges in the README table all match, e.g. 38,000 ft ±29 µs wide −36.75 to −37.70, ±58 µs −36.30 to −38.05. The 4,096-case controls are in `replay.sh` and are not rerun.
- **Notes:** (1) **Title overclaims.** "The map trace is in apparent image coordinates" is not shown. The body only says the 16 m / 9.37 km pattern "can arise from mixing image and physical coordinates" and that it "would be inappropriate to infer an error in the authors' solution". Retitle before release, e.g. "The map trace passes through the light, not the proposed aircraft position". (2) Minor: the README says the 186° geodesic "misses the visible light by 0.38 km". `trace.csv` gives 0.389 km (map marker) and 0.379 km (raw point). (3) The map is a secondary trace (±2 km by the site's own statement), and the southern extension is a sketch. The 460–500 kt range was found after seeing coarse results, and the latitude table is a single-geodesic, fixed-altitude grid with free speeds at each epoch. No Doppler, wind or turns. (4) Not rerunnable here (NumPy); `routes.geojson` not shipped, only its hash and extracted trace.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **HOLDS**
- Ledger check: dense.csv: recomputed passing-latitude extrema for all 3 altitudes and both windows, e.g. 38,000 ft 36.75–37.70 / 36.30–38.05 ✓. lines.csv: 477.36 kt and residuals −31 / +28 / 0 / −103 / −40 μs ✓.
- Rigor notes: Plan 3ed6ef9 came first. ROBUST.md (0.05° dense grid) was added after the coarse grid and is labelled post hoc. The 460–500 kt range is admitted as explored after seeing results. No Doppler, no winds, constant altitude (all stated).
- Location relevance (ledger): NONE: this is conditional on an unverified light. The band overlaps the existing 37–38S modeled region. It is not a search area (stated).
- Dropped threads: The original v3.6 trajectory table was not found (Discord-only). Doppler and winds were partly covered by lightwind and lightjoin.

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 16 files, 74,411 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `dir:./.git`: vcs/env/cache/scratch duplicate dir

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
