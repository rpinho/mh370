# terminalfootprint: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Does a one-second change in an unobserved bank hold move modeled water contacts across the Deep Tow display edge?
- **Headline:** Four contacts move 1.71–1.74 km between 60 s and 59 s; all four go from on-imagery to off-imagery.
- **Numbers rerun / recomputed:** `bankmap.csv`: i=71–74 moved 1.720 / 1.740 / 1.712 / 1.731 km. `display` 1→0 from 60 to 59 s for all four; `atsb` stays 1; at 54 s `display` and `atsb` both 0. `spatial.csv`: pass counts 0/102/102/102/7 and 402 failures (143+41×3+136) match. `mapped.csv`: 313 rows, all `display`/`dt_vector`/`atsb`=1, all `oi18`/`oi25`=0. `comparison.csv`: 4 of 715 decisions differ between solvers (README: 4). `quickmap.csv`: 8 rows, all on imagery. Pass-time ranges match. SHA256SUMS OK.
- **Notes:** (1) Replay not possible here (needs sibling `southmask`, `seabed`, `finalheight` and NumPy). (2) **Selection is post hoc**, and the README says so: the four were chosen for proximity to the edge after seeing results. This is a counterexample to inferring coverage from a transmission point, not an effect size. A 1 s change moves a contact 1.7 km mainly because the endpoint is ~600 s downstream and a 25° bank turns about 1.8°/s. The result says only that edge-adjacent contacts flip. (3) The "18 of 42,568 samples blank" and the 25 m lattice figures (950–1,006 m) are in `adjacent*.csv` but not rederived here. (4) "On imagery" is display-pixel presence, not usable resolution or accepted inspection. (5) The 330 kt CAS screen excludes faster uncontrolled descent, and the passing routes require >88.557 s after the last message.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **HOLDS (as an explicitly post hoc counterexample)**
- Ledger check: spatial.csv: steep 0/143; recover, left and right each 102; 45 s recovery 7. That gives 313 ✓. All 402 rejects have CAS ≥ 330.001 kt ✓. mapped.csv: 313/313 display=1, ATSB=1, OI=0 ✓. bankmap.csv: at 0 s display=1; at −1 s display=0 but ATSB=1; at −6 s both 0, for all 4 ✓. Shift for row 71 between 0 and −1 s is about 1.72 km ✓.
- Rigor notes: PLAN 4ba30d3 came before results. BANK.md (vary the hold) was written after seeing the edge and is labelled post hoc. The cases were chosen because they sit near the edge, so a flip there is expected.
- Location relevance (ledger): NONE/conditional: under these dynamics every passing endpoint lies on already-imaged seabed (88.7–89.9E, ~38S). Only post hoc bank tweaks leave it.
- Dropped threads: The decisive check is the original line files plus accepted inspection records; never recovered (marklineobs: none). The 88.557 s impact deadline is still unresolved: jointflight says no model survives it.
- **Added from the ledger (referee did not raise this):** The 88.557 s impact deadline remains unresolved; a later study (jointflight) says no model survives it. The decisive check (original line files plus accepted inspection records) was never recovered.

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 29 files, 561,587 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `dir:./.git`: vcs/env/cache/scratch duplicate dir

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
