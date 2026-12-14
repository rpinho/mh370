# turnreach: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Could a long unobserved turn plus a plausible AUV round trip put any of the 50 blank contacts in reach, given the logged ship track?
- **Headline:** "No, under the tested assumptions." The best of the 50 is short by ≥24.71 km (76 h, 0 h overhead, 50 km/h ship) and ≥85.80 km with 9 h overhead.
- **Numbers rerun / recomputed:** `summary.csv` WGS84 76 h / 50 km/h: `blank_outside` `best_zero_km` −24.718, `best_spare_km` −85.806; `blank_inside` −30.54 and −91.63. `possible9h`=0 for both blank groups. `handling.csv` and `zero.csv` match the README table (8, 6, 2, 0, 0; 4; 62/65/70/76 at 0 min). Constructive witness: row 403 (state 132, 110 s) at 10 min handling, spare 2.644 km, 02:30 + 1,153.66 s = 02:49:13.66. Row 374 LP bound −0.078. Other numbers from `checks.txt`: 12.2 kt visible margin −3.27 km; 370 / 13 / 37; 36 / 29 neighbors; OI distances 167.0 and 66.5 km; 333 = 44 + 289 verified witnesses.
- **Notes:** (1) `display.npz` and `fixes.npz` absent; replay needs NumPy, SciPy, Shapely and sibling studies. (2) **"No" applies only to the 50 blank contacts.** Under the same extreme assumptions 8 of the 420 contacts do pass (76 h, 9 h overhead, 50 km/h), all over visible imagery. The README says this. Quote the headline with that scope. (3) The result depends on assumed lifetime (≤76 h), speed 3.665 kt, exact ship positions, the 50 km/h ship cap (the observed rate was ~9 kt) and a single launch/pickup pair. The last assumption is "single contact". (4) Zero-overhead cases are stress tests. A 76 h vehicle is hypothetical, and 60 and 65 h give 0 for all blank contacts. (5) The ship period (6–13 Dec 2026) differs from turnsurvey's 21 Nov–13 Dec window, so deficits are not comparable between the two.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **HOLDS**
- Ledger check: summary.csv, blank_outside, WGS84, 76 h, 50 km/h: best spare −85.806 km (9 h overhead) and −24.718 km (0 h) ✓ (README truncates to 85.80 / 24.71). Sphere vs WGS84 agree within 0.3 km.
- Rigor notes: Frozen 89fa7c6 before the accessibility calculations. Upper bounds and constructive witnesses match. Results assume exact public positions and a single launch and recovery (stated).
- Location relevance (ledger): NONE: this says the current mission could not plausibly have covered these synthetic points. It does not move the aircraft.
- Dropped threads: Short-cadence original ship and AUV navigation (not public).

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 21 files, 773,414 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `dir:./.git`: vcs/env/cache/scratch duplicate dir
- `display.npz`: excluded type (.npz), 928891 bytes, sha256 0854ded49c189f221d3e45cf52a313768101ab48a8586712b5fcd86f4a81cea1
- `fixes.npz`: excluded type (.npz), 6048 bytes, sha256 6d6871a1dd83438b2a5c74ef18ace2a5f36be4e2011e294eafb95068212e0e3d

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
