# Referee record: poweredjoin

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Which powered-descent cases survive the joined fuel/timing screens?
* Headline: Counts in the table; 39 primary tight matches; 73/73 adaptive checks pass
* Numbers rerun: All counts recomputed from `stats.csv`/`cases.csv`/`verified.csv`; max energy error 0.0072 m; altitude ranges; `loss.csv` state 11,445 m at 10.30 m/s
* Referee notes: Needs unstaged `fuelanchor`/`terminalpressure`/`singlefuel`/`finalheight`; README:5 claims (six cases reduce to two states, 150 kg limit) uncheckable

## Referee detail

#### Question
Can a modeled single-engine segment (60 s), followed by 120 s unpowered descent on a prescribed angle grid, connect to both final satellite messages (timing + Doppler) while passing flight screens?

#### Headline
README.md:3 - yes, in this model: 39 trajectories (12 s transition) pass at half the radio tolerances, spanning 9.41-11.15 km at the first message and 9.02-10.77 km 8 s later.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- join.py / adaptive.py (run.sh): NOT rerun - need ../fuelanchor, ../terminalpressure, ../singlefuel, ../finalheight (descent.py:4, join.py:2,5, adaptive.py:6), none staged.
- shasum -a 256 -c SHA256SUMS: stats.csv, loss.csv, cases.csv, verified.csv OK.

#### Checks done
stats.csv summed over the 2 states: tau12 n 7816, all screens 255, tight 39, -10Hz 249, +10Hz 259; tau6 260/33/246/256; tau24 241/49/241/250 - exactly README.md:13-15. cases.csv row counts per tau 255/260/241 and ratio<=0.5 counts 39/33/49 agree. kin == timing in all 6 stats rows -> "both timing conventions accepted every trajectory that passed the flight screens" holds. verified.csv: 73 rows, all passed=1, max err_m 0.00715 (<0.008); primary (tau 12, tight 1) = 39 and the same (id,i) set as cases ratio<=0.5; h0 9412.4-11150.8 m, h1 9016.6-10765.1 m (matches 9.41-11.15 / 9.02-10.77 km). loss.csv: h 11444.56/11444.53 m, up -10.304 m/s (README.md:9 "11,445 m, 10.30 m/s").

#### Notes/caveats
- README.md:5 claims (six singlefuel cases reduce to two states, none passed 150 kg limit, R1 weather, 180 s) rest on ../singlefuel/tests.csv and are uncheckable here; only the two resulting states in loss.csv are visible.
- Sign mapping of the -10/+10 Hz columns depends on terminalpressure screen.scores (unstaged).
- "This demonstrates the limits of using the messages alone to infer altitude" (README.md:3) is fair as a model-conditional existence result on a deliberately chosen descent grid; counts are not probabilities (stated).
- Hermite/Doppler synthetic controls not executed.

#### FATAL items
none

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
