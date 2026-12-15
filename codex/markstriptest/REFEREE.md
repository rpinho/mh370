# Referee report: markstriptest

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: How does a closed 139-point line "fill" of the 2018 survey compare with the digitized Malaysian progress trace, and does the choice of mask change the top-ranked map block?
- Headline: Fill 148,853 km² vs trace 104,008 km²; 48,520 km² in fill but not trace (21,954 km² of it inside the earlier survey outline); 3,675 km² trace-only; removing the earlier footprint raises IoU 0.658→0.754; trace-only mask puts block (45,9) first for all three priors
- Numbers rerun or recomputed: foot.py/rebuild.py/score.py not rerunnable (surveygap env/rasters absent). From shipped areas.csv: fill 148,852.8, covered 104,007.7, extra 48,520.1, new_inside_old 21,953.9, strip_outside_fill 3,675.0, Jaccard 0.6578→0.7537 ✓; top.csv: rank-1 block for mask `strip` = (45,9) at transport base for optimized, short and long priors ✓ (also (8,9) under uniform transport for every mask, not mentioned in README)
- Referee notes: README cites area.log and rebuild.log, which are absent (not needed for the numbers above, but the claimed 8e-8 source-field agreement and the "18 of 25 cells lack depth" for block (45,9) cannot be checked). "139-point line, endpoints 191 km apart" not checkable here. Under the `uniform` transport factor block (8,9) leads for every mask, so the (45,9) statement is specific to base transport. Shape/trace derived from a digitized generalized map; the README disclaims accepted lines.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: areas.csv fill 148,852.8, covered 104,007.7, extra 48,520.1, new_inside_old 21,953.9, Jaccard 0.658 → 0.754 ✓. top.csv strip/base rank 1 = (45,9) −34.072, 94.437 for optimized/short/long ✓.
- Rigor: Plan (e4bdaf8) before results, labelled post hoc. Says "no location inference".
- Location relevance: The (45,9) lead (34.07°S 94.44°E) is an artifact: 18/25 cells have no depth samples. markalltiles drops it to 54th once earlier imagery is added. Net: NONE.
- Dropped threads: Resolved by markalltiles/marknative. The over-filled 2018 mask should be fixed in the base grid used by every other ranking study. No study found re-baselining all rankings on the corrected mask.
- **Raised in the ledger, not by the referee:** Ledger: the (45,9) lead at 34.07°S 94.44°E is an artifact. 18 of its 25 cells have no depth samples, and markalltiles drops it to 54th once earlier imagery is added. The over-filled 2018 mask also feeds every ranking study, and none of them was re-baselined on the corrected mask.

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.log` ×2, `.npz` ×1, `dir:.git` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
