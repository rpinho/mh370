# Referee record: marklines15

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Do the 18 GP pair midpoints sit on independently predicted survey lines?
- Headline: 16 of 18 midpoints are within 37 m of a predicted line; the lines are ~1,600 m apart; the blanks sit ~400 m either side.
- Numbers rerun / recomputed: Not rerunnable (GP raster and AIS-like inputs absent). Recomputed from `fit.csv`: 16/18 with \|offset\| ≤ 37 m (max 36.0 m, pair 17); exceptions are pairs 3 and 4 (−588, −176 m); headings 44.15–45.25°; pitch 1600–1610; 31–59 reports. `phase.txt`: 82/83 = 98.8%. `null.csv` tails .000031 (the floor for 65,536 draws).
- Referee notes: The "independence" is partial: the line fit uses anonymous slow-vessel reports that the README says share many records across checks. Pairs were selected at 750–850 m separation, so the half-pitch relation is partly built in. With a single shared phase the tails weaken to .0628 and .0081, so the midpoint test is not significant at .05 under that stress. The data cannot separate the mechanisms the README lists.

## Referee FATAL-list items and release flags

- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: fit.csv | offset | ≤37 m for 16/18 (max 36.0 at pair 17). Pairs 3 and 4 are at 588 and 176 m. null.csv 15 km all: adj p 3.05e-5 / 3.05e-5; outside 2.5 km 6.1e-5 / 3.05e-5 (all match).
- Ledger rigor notes: Freeze c5f002d. Ship reports near the targets were excluded when fitting. Clustered null with one phase per cluster. The README reports the conservative shared-phase stress (.0628 / .0081). Pairs were pre-selected for 750–850 m spacing and 130–140° orientation, which the README states.
- Location relevance (ledger): NONE. Survey geometry only.
- Dropped threads: Supersedes markpair15's line claim and agrees with it.


## Excluded from this staged copy

- Directories: `.git/`, `tmp/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: (noext) (1) (raw or cached data, images, PDFs, logs, raw web responses).
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
