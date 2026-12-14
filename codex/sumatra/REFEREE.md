# sumatra: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Do 153 prior fitted routes pass near the reported light W of Sumatra at 18:55:37?
- **Headline:** Closest route passes 4.1 km from the estimated aircraft position. Timing-only family: 40.5 km.
- **Numbers rerun / recomputed:** `check.py` run: all asserts pass. From `light.csv`, per-family minima match the README table: joint 4.059/3.374/11.756 km (10,700 m / 38,000 ft / sea-level light); least squares 18.683/18.084/26.399; timings 40.503/40.004/47.006. ±120 s minimum 1.508 km (README 1.51). `light.csv` and `frozen.txt` hashes OK.
- **Notes:** (1) `light.py` could not run: it needs earlierarc/longwidth/uniformfit/dynamics and NumPy, so the CSV is not regenerable here and `frozen.txt` input hashes are unchecked. (2) 4.1 km is the minimum over 153 routes, and the three families were fitted without the light. A nearest-of-153 distance is not a test of any route. The README says this and also says the light is unidentified. (3) The 10,700 m reference point is a linear rescale of a 9.36 km displacement, which is a rough approximation. (4) The ±120 s figure uses the same data and is diagnostic only.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **HOLDS**
- Ledger check: light.csv: recomputed family minima 40.50 / 18.68 / 4.06 km (10.7 km estimate), 40.00 / 18.08 / 3.37 (38,000 ft point), 47.01 / 26.40 / 11.76 (sea-level light). The ±120 s nearest is 1.51 km. 153 rows = 51×3 ✓.
- Rigor notes: Plan aec9f4d committed before results 267c52f. Input hashes frozen, no refit, all 3 families kept. The "independent integration" uses the same motion equations, so it only shows numerical agreement (stated). Light identity is unverified (stated).
- Location relevance (ledger): NONE: these are pre-existing routes. A 4 km pass is conditional on the joint family and says nothing about the endpoint.
- Dropped threads: None. The "larger deviations" were done in lightjoin, lightkin and lightwind. Light identity was tested in dnb1855 and native1855 (no heat signature).

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 8 files, 28,658 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `dir:./.git`: vcs/env/cache/scratch duplicate dir

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
