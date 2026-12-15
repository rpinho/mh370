# Referee record: markoverlap

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: If the 2018 detection factor is removed where the Malaysian trace shows no coverage, does the ranking change?
- Headline: Yes, depending on margin: both continuous glide mixtures demote their leader to 10th–12th (3 km), 4th–5th (10 km), none at 20 km; the optimised grid keeps its leader.
- Numbers rerun / recomputed: Not rerunnable (`../../markwind`, flaphold env, `doc.kml`, master grid absent; `run.log` absent). Recomputed from `summary.csv` and `blocks.csv`: removed cells 1177/1015/586/283/161; leader ranks 10–12, 10–12, 4–5, 2, 1; the base leader stays rank 1 at every margin.
- Referee notes: A model sensitivity, not a seabed finding. The trace is secondary and the guard is centre-based (a 4 km cushion, not a footprint proof). Fréchet bounds on the joint miss probability are conservative. Says no replacement location follows.

## Referee FATAL-list items and release flags

- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS (sensitivity)
- Ledger check: summary.csv: margin 3 → 1015 cells, old rank 10–12. Margin 10 → 586 cells, rank 4–5. Margin 20 → 161 cells, rank 1. Base optimized model rank 1 at every margin (match).
- Ledger rigor notes: Plan 02318af only 85 s before the result commit (20:59:25 → 21:00:25). The freeze is nominal. Bounds are conservative (Fréchet-style).
- Location relevance (ledger): WIDENS. Leading squares swap between (43,8) 34.19S 94.01E, (39,8) 34.66S 93.43E and 35.23S 92.69E depending on margin.
- Dropped threads: "Which 2018 AUV lines crossed earlier GO Phoenix imagery and were they accepted": not obtained (same records gap).


Ledger points added where the blind referee did not flag them:

- Ledger: the PLAN/FREEZE commit precedes results by only minutes; do not cite as preregistered.

## Excluded from this staged copy

- Directories: `.git/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: .log (1) (raw or cached data, images, PDFs, logs, raw web responses).
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
