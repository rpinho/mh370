# Referee report: markrecentdoc

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: What can public documents say about the 2025–Jan 2026 search coverage; do a uniform ship-buffer and closure of two traced open lines reproduce the reported areas?
- Headline: No public certified sonar polygon/clearance; closing the two open lines gives ~15,812–15,835 km² (areas agree within 19 km² but regions differ by 540 km²); a uniform 5.7–9.0 km buffer fitted to 7,236.40 km² cannot reproduce the Jan 14 daily 870.91 km² (new area 214–602 km²)
- Numbers rerun or recomputed: raw archives (raw/, KML, PDFs) absent so survey.py/moments.py/raster.py not rerunnable. Recomputed from CSVs: closures.csv sums 15,812.263 / 15,816.079 / 15,835.203, 539.998 disagreement, 19.124 diff ✓; moments.csv (54 cases) r 5.673–9.028, jan14_new 214.04–602.22, shortfall ≥268.69, jan14_alone 1,242–1,789 ✓
- Referee notes: Based on secondary press/wire reports and observer-traced KML tracks (not primary operator data). The buffer test is an accounting consistency check with a single fitted radius, not a test of search performance; README lists alternatives (lag, definitions) that could explain the mismatch. The 335 km² difference between totals is explicitly not assignable. 602.06 (raster) vs 602.22 (line) differ by method. Do not redistribute (README).

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: Recomputed from moments.csv: r = 5.67–9.03 km, Jan 14 new 214.04–602.22 km², min shortfall 268.69, Jan 14 alone 1,242–1,789. closures.csv sums give 15,812.263 / 15,816.079 / 15,835.203 km², and the symmetric difference is 540.0 km². All match.
- Rigor: Single commit (57306af), no separate plan. Fit radius on Jan 15, check on Jan 14: called an accounting check, not a holdout. Correct.
- Location relevance: NONE. The study explicitly says not to erase locations.
- Dropped threads: Searching after Jan 23 2026 is out of scope. A Dec 2026 tracker is used in markreach/markref, but no study accounts for area after January.

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.gitignore` ×1, `dir:.git` ×1, `dir:__pycache__` ×1, `dir:raw` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
