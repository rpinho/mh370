# warmturn: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** How much does the unobserved bank hold time change whether endpoints fall on public sonar imagery?
- **Headline:** 50 of 420 new endpoints fall outside the public imagery; 37 of those are also outside the reconstructed earlier search; 29 stay outside in all 136 samples.
- **Numbers rerun / recomputed:** `mapped.csv`: 420 rows, all `passed`=1; `display`=0 for 50 (left 10 / 20 / 30 / 40 s: 2 / 6 / 10 / 6; right 70 / 80 / 90 / 100 / 110 s: 2 / 6 / 8 / 6 / 4); `display=0` and `atsb=0` for 37; 14 states, 10 contribute. `results.txt`: 24 left plus 26 right; 29 with no sampled neighbors; chords 118.10–139.38 left and 119.89–141.29 right (README "118–141"); 28 repeats ≤ 8.6e-11 m; refined max 0.0234 m; max energy error 0.0241 m. Zero blanks at 59 / 60 / 61 s.
- **Notes:** (1) Plot and replay inputs (`turns.png`, siblings) absent; `bank.py`/`checks.py` not run. (2) **Selection:** 14 of 133 starting states, chosen after learning that bank duration mattered. The README discloses this and the counts are not probabilities. (3) "Outside the public imagery" is an **overview** classification. turncomplete later finds one extra native blank (row 327), which does not change these counts but means "all 420 on imagery except 50" is an overview statement. (4) Left holds of 10–40 s and right holds of 70–110 s are an artefact of the chosen scenario geometry. Zero hold still includes 12 s roll-in and roll-out.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **HOLDS (explicit counterexample)**
- Ledger check: mapped.csv: recomputed 50 blank, 37 outside ATSB / OI18 / OI25, 29 with all 1 km samples clear ✓. Blanks only at left 10–40 s and right 70–110 s ✓. Step refinement moved endpoints ≤2.4 cm ✓.
- Rigor notes: PLAN 556e321 came first. The 14 start states were picked after the bank sensitivity was already known (stated). The turns are unobserved.
- Location relevance (ledger): WIDENS (conditional): an unobserved bank hold can carry modeled endpoints outside the searched strip, into two pockets at ~89.3–89.6E 38.2–38.4S and ~88.1–88.6E 37.2–37.4S. aispriority shows these are beyond the strip's outer edges. edgeprior finds no simulator record supporting the full recovery + turn + glide sequence, so the support is weak.
- Dropped threads: None. The follow-ups were done (turnnative, turncomplete, turnsurvey, turnreach, turntracks, edgepair, edgeprior, aispriority).
- **Added from the ledger (referee did not raise this):** Location context the referee did not give: the blank endpoints fall in two pockets (~89.3-89.6E 38.2-38.4S and ~88.1-88.6E 37.2-37.4S) beyond the outer search-strip edges. A later study (edgeprior) found no simulator record supporting the full recovery + turn + glide sequence, so support for these pockets is weak.

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 12 files, 193,386 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `dir:./.git`: vcs/env/cache/scratch duplicate dir
- `turns.png`: excluded type (.png), 147244 bytes, sha256 e260773640973b6d3a002cfbad895f7f3c37582c70333fe6fcd680c8c31af49a

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
