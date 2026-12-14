# Referee record: markwideradio

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: Do any of the 19 image openings (incl. 4 new) survive a joint flight/radio screen?
- Headline: None of the 4 additional regions passes, even with 10 km continuation and doubled timing allowance. For the earlier 15, 4 survive at 2 km/doubled and 15 at 10 km.
- Numbers rerun or recomputed: RECOMPUTED from `allcenters.csv` and `screen.csv`: group counts 0/0/0/0 (new 4) vs 0/4/15/15 (old 15) match the table. Survivors 383, 384, 438, 439 at 2 km/doubled. 15 of 19 beyond 2 km and 11 beyond 5 km of the weather-map boundaries. Four new arc distances 66.18, 66.97, 54.91, −23.06 km match. `either`/`both` columns sum to 0. **Not rerun**: `replay.sh` needs `../../markradio15` and `markwide` siblings.
- Referee notes: `allcenters.csv` shows `last_step` is 5.00 for the 4 new components in most rows, versus 0.25 for the earlier ones. The search stopped refining when no candidate remained. Whether that coarse stop is safe depends on the interval bounds, and I could not check it. The "zero survivors" holds for this model and these timing conventions only. The README does not claim wreckage evidence.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: allcenters.csv: 2 km nominal 0. 2 km doubled 4 = {383, 384, 438, 439} → markfullscan 723, 725, 931, 935. 10 km nominal/doubled 15/15, all old IDs. Matches table.
- Rigor: PLAN 95061fc, extension frozen 7e2d960 after the zero-survivor result (disclosed). Model-specific to 10 chart histories.
- Location relevance: NARROWS weakly, within one model: if anything in the GP gaps, 931/935 (34.17°S 93.83°E) and 723/725 (33.98°S 94.05°E) are the only sites that pass under 2 km of travel.
- Dropped threads: The large alternate-only enclosure was not screened. The 4 survivors have no follow-up outside marktwotrack and markvessel15.
- Added note: Ledger: the extension was frozen after the zero-survivor result (disclosed). The four 2 km-doubled survivors map to markfullscan 723, 725, 931, 935. 931/935 (≈34.17°S 93.83°E) are also the only close 2018 Seabed Constructor pass (marktwotrack, markvessel15); each piece is conditional or null alone.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.
A .zip input archive and logs not staged.

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
