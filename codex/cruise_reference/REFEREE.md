# Referee: cruise_reference

## Verdict: PASS-WITH-NOTES

Blind referee (clean-room Claude, saw only the staged files):

- **Question:** Are the cruise frequency differences unusually large?
- **Headline:** All four tracks miss a strict 7 Hz limit, yet 68.4–70.9% of independent 6-observation samples have a range at least this large.
- **Numbers rerun:** Yes, exact. `scores.csv` and `stress.csv` identical. Range 14.16–14.54 Hz, half-range 7.08–7.27 Hz. All table percentages reproduce, including 79.8–81.1% (R-only) and 60.2–62.8% (phone mean).
- **Notes:** Residuals are copied from `joint_ref`, not shown here. The smaller sigmas are transferred from other channels as a sensitivity assumption. The pair is chosen as observed extremes. The README says so.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS.
- At sigma 4.3177 Hz the exceedance falls to 18.7% and 16.4%. The README reports this as a sensitivity.

## Excluded from staging

- folder .git (1): git history
- Source folder used: `src/` (the `fresh/` rerun clone and top-level logs were not staged).

Raw inputs are listed with hashes in the study's SHA256SUMS, so a later rerun can be checked.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
