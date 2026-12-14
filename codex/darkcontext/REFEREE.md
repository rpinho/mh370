# Referee: darkcontext

## Verdict: PASS-WITH-NOTES

Blind referee (clean-room Claude, saw only the staged files):

- **Question:** How far does the dark patch extend beyond the cutout?
- **Headline:** The apparent size runs from tens of metres to over a kilometre with the intensity cutoff.
- **Numbers rerun:** No. Table values match `result.txt`: 127/88 px at cutoff 80, 284 px and 272 m at 100, 352 px at 120, 1948 px and 1136 m at 150.
- **Notes:** "Three pixels join the second component outside the crop" is not in any output. Components need at least 20 pixels in the crop, which is not stated. The cutoff-120 second component (1126 px, touches a tile seam) is omitted from the table. The 4096 controls only test labelling. `PLAN.md` was written after seeing row 10 clipped. `context.npz` is not staged.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS.
- Superseded in part by depthcontext, which agrees.

## Excluded from staging

- folder .git (1): git history
- *.npz (1): cached arrays / raw grids
- *.png (1): figures and image tiles (not in the include list)
- Source folder used: `src/` (the `fresh/` rerun clone and top-level logs were not staged).

Raw inputs are listed with hashes in the study's SHA256SUMS, so a later rerun can be checked.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
