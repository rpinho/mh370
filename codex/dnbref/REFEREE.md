# Referee: dnbref

## Verdict: PASS-WITH-NOTES

Blind referee (clean-room Claude, saw only the staged files):

- **Question:** Is the second sample real, and what does the pair look like?
- **Headline:** The signal extends beyond one sample. A single point split between adjacent rows fits. The two dark flanking pixels warrant another sensor check.
- **Numbers rerun:** No. Matches `target/background/groups/sensitivity/controls/planted/widths/flankstress/alternate.csv`: 0.26582, ratio 0.390, 7460/108/355 peers, 9 of 11,119, 2988 and 2966 passing.
- **Notes:** `verify.py:24` admits a two-impulse model passes about equally (2966 against 2988), so the fit does not tell a split point from two impulses. 69 of 355 peers (19%) have an equally strong neighbour. Noise reaches the flank value in 201–373 of 11,134 patches (1.8–3.3%). 22 of 355 peers have a neighbour as low. Only about 1030 positions are independent. The flank test was noticed afterwards. `PLAN.md` is called "preregistered" but the 8–20 scale, lunar and row restrictions came after seeing the data. "43.37" and "8,652 within 0.20 pitch" are not in staged outputs. `chips.npz` is not staged.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: WEAKER.
- The 0/355 dark-flank result holds only in calibrated C2 with one statistic. Alternative statistics give 4/355 or 1/355. 25 of 75 same-night controls fit a single light better. On dnb1855's ring the 4.89 would still miss the preregistered 5 cutoff.

## Excluded from staging

- folder .git (1): git history
- *.npz (1): cached arrays / raw grids
- *(none) (1): raw web snapshots / downloads
- Source folder used: `src/` (the `fresh/` rerun clone and top-level logs were not staged).

Raw inputs are listed with hashes in the study's SHA256SUMS, so a later rerun can be checked.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
