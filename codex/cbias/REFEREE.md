# Referee: cbias

## Verdict: PASS-WITH-NOTES

Blind referee (clean-room Claude, saw only the staged files):

- **Question:** Does the choice of phone observations change a hard-gate result?
- **Headline:** Every route passes the two phone epochs at nominal bias. Every route fails if all 80 readings must stay within 7 Hz.
- **Numbers rerun:** Yes, from committed output. `check.py` passes. Counts 51/47/0/29, 51/36/0/51, 51/46/0/46. Conditional shift −1.51 to −0.98 Hz. NLL spread 0.164–0.183. SD 2.631.
- **Notes:** The all-80 failure is marginal: the minimum over routes is 7.24 Hz against the 7 Hz cutoff. The README concedes 7 Hz is a standard deviation, so the gate is illustrative. The conditional SD follows from the assumed priors and is not a measurement. The "−1.51 to −0.98" range is for the .354 reading only. The other readings reach −1.65. The fitting scripts need sibling folders.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS.
- No further issues beyond the referee's notes.

## Excluded from staging

- folder .git (1): git history
- Source folder used: `src/` (the `fresh/` rerun clone and top-level logs were not staged).

Raw inputs are listed with hashes in the study's SHA256SUMS, so a later rerun can be checked.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
