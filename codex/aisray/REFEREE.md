# Referee: aisray

## Verdict: PASS

Blind referee (clean-room Claude, saw only the staged files):

- **Question:** Is there a geometric shadow inside the observed omission?
- **Headline:** No geometric shadow appears in any of 18 intact-line scenarios. This does not explain the missing imagery.
- **Numbers rerun:** No. Matches `rays.txt`, `placebo.txt`, `independent.txt`, `controls.csv`: shadow fraction 0.0 in 18 rows, overlap 0.9645 (0.9684 for 1600/1000), placebo corr −0.175.
- **Notes:** The null depends on the terrain relief and the nadir sample. The flat-bottom control scores higher than real terrain (0.9797). The 0.9684 figure is the best of several parameter sets and is not labelled post hoc.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS.
- The README states that the centre and orientation are imposed from the blank. rays.py.bak differs only in a print label.

## Excluded from staging

- folder .git (1): git history
- *.npz (2): cached arrays / raw grids
- *.bak (1): backup copy of a script
- Source folder used: `src/` (the `fresh/` rerun clone and top-level logs were not staged).

Raw inputs are listed with hashes in the study's SHA256SUMS, so a later rerun can be checked.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
