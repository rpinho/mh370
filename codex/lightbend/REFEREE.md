# Referee record: lightbend

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: How does the worst timing miss change as the later turn moves 20:15→21:45?
* Headline: 21:00→21:30 cuts the worst miss from 48–60 μs to 31–33 μs
* Numbers rerun: Full 7-row table recomputed from `epochs.csv` (357 rows); all ranges and ≤58 counts match; closure ≤0.041 m; 0 trials meet 29 μs
* Referee notes: `run.py`/`check.py`/`figure.py` need unstaged `lightjoin`/`sumatra`, so "21:00 reproduces earlier fits" is uncheckable; PLAN says 48–61 (data: 48.35–60.30); 21:30 is best of 7 epochs tried; PNG not staged

## Referee detail

#### Question
In the light-constrained joint fit of 51 states (17 endpoints x 3 weather fields), how does the worst hourly timing miss change if the assumed later course adjustment is moved from 20:15 to 21:45 UTC in 15-minute steps?

#### Headline
"Moving the assumed course adjustment from 21:00 to 21:30 cut the largest hourly timing miss from 48–60 μs to 31–33 μs." All 17 endpoints in all 3 weather fields fall in that narrow range, so geographic discrimination is weak.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- `shasum -a 256 -c SHA256SUMS`: epochs.csv OK.
- `run.py` NOT rerun: it imports ../lightjoin/both.py and needs earlierarc (via lightjoin), neither of which is staged. `check.py` NOT rerun: it reads ../lightjoin/fits.csv (missing). `figure.py` NOT rerun: it needs ../sumatra/light.csv (missing).
- Recomputed from epochs.csv: 357 rows, unique (site, wind, bend), 7 x 51, 17 sites x {ERA5, R1, R2}.
- tmax equals the recomputed max |t1941..t2241| exactly.

| bend s | UTC | tmax range | ≤58 | README |
|---|---|---|---|---|
| 4500 | 20:15 | 75.99–100.19 | 0 | 76–100, 0 |
| 5400 | 20:30 | 66.72–86.71 | 0 | 67–87, 0 |
| 6300 | 20:45 | 57.52–87.90 | 2 | 58–88, 2 |
| 7200 | 21:00 | 48.35–60.30 | 44 | 48–60, 44 |
| 8100 | 21:15 | 39.16–46.28 | 51 | 39–46, 51 |
| 9000 | 21:30 | 30.82–32.68 | 51 | 31–33, 51 |
| 9900 | 21:45 | 30.82–52.52 | 51 | 31–53, 51 |

All match.

- Other checks:
  - status = 0 for all 357 (no failed solves).
  - joined = 1 and pass_f = 1 for all.
  - pass_t = 0 for all, and no row has all four |t| ≤ 29 ("No trial met the 29 μs screen" OK).
  - check_light max 0.040 m and check_arrival max 0.041 m (<0.1 m OK).

#### Checks done
SHA check, full recount of the table and text claims from epochs.csv, and a code read of run.py, check.py and figure.py.

#### Notes/caveats
- It cannot be checked here that the 21:00 rows reproduce lightjoin/fits.csv exactly (check.py:7), because lightjoin is unstaged. The fitting code (lightjoin/both.py) is also absent, so the fits themselves cannot be audited.
- comparison.png was excluded from staging (_STAGING.txt:6), so the README image link is broken here.
- PLAN.md:3 says the 21:00 model missed by "48–61 μs". The data give 48.35–60.30, which the README correctly rounds to 48–60. The PLAN figure is a minor inconsistency.
- 21:30 is the best of seven tested epochs. This is model-dependence exploration, and the README says the later turn is an assumption.

#### FATAL items
none

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `comparison.png`: type excluded (.png) 190422 6d56ed916f38fab6d95e1dbfa07aa4a733579dac025ebd91211360a2fe8fe228

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
