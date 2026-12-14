# Referee: dnb1855

## Verdict: PASS-WITH-NOTES

Blind referee (clean-room Claude, saw only the staged files):

- **Question:** Is one bright night-time sample, and its weaker neighbour, an unusual image feature?
- **Headline:** A bright sample and a weaker neighbour occur in the same satellite scan, supporting an unusual image feature.
- **Numbers rerun:** No. Matches `result/full/independent.txt` and `dates.csv`: 7.74 m, scores 11.67 and 4.55, 3.081 max (16,700 centres), 664/1050/855 other maxima, 1.918 and 1.576 other nights.
- **Notes:** **The weaker sample scores 4.55, below the pre-set threshold of 5.** The pair fails the bolded criterion for "both", and "unusual feature" leans on a post-hoc rank. `CRITERIA.md` says "before opening radiances", but the pair was already known. The 17 other nights differ in geometry. The detector-only 7.59 subset rests on 14 samples and is post hoc. The 37.40°/98.23° geometry and "state field 6 is night mode" are not in outputs. 18 dated cutouts are not staged.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: WEAKER.
- dnb1855 and dnbref use different background rings (scale 0.06198 vs 0.05761). The only preregistered test failed. The comparison region was chosen after others had picked this spot.

## Excluded from staging

- folder .git (1): git history
- *.npz (18): cached arrays / raw grids
- *.png (1): figures and image tiles (not in the include list)
- Source folder used: `src/` (the `fresh/` rerun clone and top-level logs were not staged).

Raw inputs are listed with hashes in the study's SHA256SUMS, so a later rerun can be checked.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
