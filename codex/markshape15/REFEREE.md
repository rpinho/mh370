# Referee report: markshape15

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Are four pairs of gaps in four survey rasters (205/206, 671/674, 723/725, 931/935) mirror/parallel images of each other (shared survey or processing pattern)?
- Headline: A shared pass/processing pattern is plausible: separations 780–834 m, gaps 321–441 m, reflected Dice .763–.978 (mean .895; 0/8,192 rotation nulls ≥ it); but the mirror is not specific (translated Dice .906 wins 3 of 4)
- Numbers rerun or recomputed: scripts not rerunnable (raw rasters absent, INPUTS.sha256 only). Read shipped outputs: pairs.csv 205/206 sep 834.26 m, axis 43.84°, gap 430 (423–437), Dice .978/.976 ✓; main.txt mean mirror Dice 0.89483, rotation null 0/8192, permutation 1/24, axial R 0.998622 (1/8192), translated-template median Dice .8756/1.0, texture-aligned 0.59993 (5/8192) ✓ vs README
- Referee notes: Headline correctly hedged ("plausible"; mirror "not specific"). Selection caveat is real: centers chosen for large gaps and doublets visible beforehand; nulls do not simulate that selection or correlated mapping artifacts. profiles.svg referenced in README is not in the folder. Zero/256 treated as missing is an assumption. 671/674 is the weakest pair (Dice .763, 8-connectivity gives a negative gap).

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: pairs.csv 205/206 base: separation 834.26 m, axis 43.84°, reflected Dice 0.978, translated 0.976 ✓. Mean reflected (0.978+0.763+0.883+0.955)/4 = 0.895 ✓, translated 0.906 ✓, common/union mean 0.600 ✓.
- Rigor: Plan first (9662f65) and primary freeze (d8995a6) before diagnostics. The author had seen vessel timing earlier (disclosed). It reports its own non-specific result.
- Location relevance: NONE. Argues these blanks are survey artifacts, not targets.
- Dropped threads: Line-level navigation records are needed to name the pass (not public).

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.gitignore` ×1, `.svg` ×1, `dir:.git` ×1, `dir:.replay` ×1, `dir:__pycache__` ×1, `dir:tmp` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
