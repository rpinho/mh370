# Referee record: markvessel15

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: Do surface positions of a survey vessel at 15 candidate centres meet a frozen "exceptional proximity" rule?
- Headline: No centre meets the frozen exception rule. Centres 935/931 are closest (0.995 km, 1.208 km pair).
- Numbers rerun or recomputed: **RERUN** `controls.py` (about 1 s): output identical to the first 6 lines of `results.txt`. RECOMPUTED from `ranks.csv`, `pairs.csv`, `fixes.csv`, `descriptive.csv`: 935 annulus 0.000366 / Bonferroni 0.010985 / family 0.1549, corridor 0.000122 / 0.003662 / 0.1169, 1357 ranks 0.140 and 0.300, 431 at 2.961 km (rank 0.112), 935 triple 5.878 km. `passing both designs []` is consistent. **Not rerun**: `evaluate.py`, `adjacent.py` (need `sc*.js` archives, absent).
- Referee notes: The headline is consistent. 935 and 931 pass the two single-metric tests but fail the family-wide adjustment (15.5% / 11.7%). The README states the rule is "adjusted ranks ≤0.05 by both approaches". "The archive spans a 16-hour gap" for centre 431 means the largest in-between gap, not the whole interval. The source is an hourly, possibly processed third-party archive with ~250 m quantisation. The README flags that a 1 km threshold is fragile.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS (null)
- Ledger check: results.txt: annulus min 1.20844 km, unadjusted/Bonferroni/family 0.000366/0.010985/0.154888. Corridor 0.000122/0.003662/0.116929. Passing both designs = []. Matches README 0.0110/0.0037 and 15.49%/11.69%.
- Rigor: Frozen 5026cff before measurement. Family-wise control is done properly, and the null was reported rather than spun.
- Location relevance: NONE.
- Dropped threads: "Timestamps to check against actual mission logs" (935/931 25 Feb 06–07 UTC, 1357 11/13 Mar, 431 17/29 Mar). Not done; needs OI logs.
- Added note: Ledger: the null was reported rather than spun; mission-log timestamp checks (935/931 25 Feb 06–07 UTC) remain undone.
- Licence check (Amendment 2): this study does not use the AMSA AIS data. Its inputs are the Seabed Constructor hourly position series (sc1–sc4.js), cached from snapshots of a public JS vessel series alongside the CC BY 4.0 lilani-dk/mh370-open-search-map material. The staging agent could not confirm a licence for the vessel series itself. Those files are not staged; the staged CSVs hold derived fixes and distances only. Not held.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
