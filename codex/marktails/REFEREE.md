# Referee report: marktails

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Do replaced cross-arc tail distributions (RAT glide / spiral samples) change the south-vs-north regional shares?
- Headline: Pooled RAT glide runs: 104/450 (23.11%) displaced past +50 NM vs 0.326% for the grid's 11.91±14 NM normal; 40 beyond +90 NM; all 450 spiral runs flag structural breakup; replacing RAT alone moves S/N 24.15/20.38 → 22.40/19.66 (drift on) and 12.28/11.95 → 10.70/10.92 (drift off)
- Numbers rerun or recomputed: simulate.py/project.py not rerunnable (src.score_mh370 and the ../../markgrid grids absent). Recounted from the six samples*.csv (150 rows each): glide runs (samples32000/32197/32591) >50 NM = 40+31+33 = 104/450 ✓, >90 NM = 18+10+12 = 40 ✓; spiral runs (30000/30197/30591) 0 >50 NM, structural_breakup True in 450/450 ✓; 1−Φ((50−11.91)/14) = 0.326% ✓; effects.csv replace_glide @0.25 weight, strip mask: 22.40/19.66 (drift all) and 10.70/10.92 (none) vs upstream 24.15/20.38 and 12.28/11.95 ✓; seeds 0/197/591 give 21.7–22.5 (S)
- Referee notes: Tail frequencies come from three seeds of 150 draws under a fixed speed-controller, normal-heading, small-bank assumption from six profile sites; counts "characterize simulation choices only". All spiral runs breakup-flagged, so any weight on them is a literal-trajectory problem (flagged by author). The 'matched all six published cross-arc statistics' check and 4,096 histogram controls could not be verified. Rank of highest square moves with kernel width (kernel10 @0.5 → (63,15)), so no stable regional preference follows — consistent with README.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: Counted samples32xxx: 40+31+33 = 104 runs ≥50 NM and 18+10+12 = 40 runs >90 NM. samples30xxx: 450/450 breakup ✓. Normal tail P(>50 \| 11.91, 14) = 0.326% ✓. effects.csv all/strip 24.15/20.38 → 22.40/19.66, none/strip 12.28/11.95 → 10.70/10.92 ✓.
- Rigor: Plan first (37d4107). 4,096 histogram controls. Honest that breakup voids a literal intact-path reading.
- Location relevance: WIDENS. The cross-arc search width under a RAT glide is underestimated by the Gaussian approximation.
- Dropped threads: Follow-up endpoint audit exists (marktailsref).

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `dir:.git` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
