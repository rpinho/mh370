# Referee: callrate

## Verdict: PASS-WITH-NOTES

Blind referee (clean-room Claude, saw only the staged files):

- **Question:** Do the phone-call frequency records give a turn direction?
- **Headline:** Pooled slopes are positive. Within channel and class they reverse to −0.0104 (early) and −0.0171 (late) Hz/s. Turn direction is not reliably identified.
- **Numbers rerun:** Partly. Recomputed from `classes.csv`: all slope table rows, status-only slopes, leave-one-out ranges, 588/720 and 444/720. Recomputed from `local.csv`: turn-table values, 41 and 21 passing rates, 6.3 and 35 ft/min.
- **Notes:** The scripts need `earlierarc`, `twocalls` and others, which are not here. The derivation of the −3.39 to −1.32 Hz interval was not rerun. Six status points per call, 1 Hz quantised. Message type and time are confounded, as the README says.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS.
- No further issues beyond the referee's notes.

## Excluded from staging

- folder .git (1): git history
- Source folder used: `src/` (the `fresh/` rerun clone and top-level logs were not staged).

Raw inputs are listed with hashes in the study's SHA256SUMS, so a later rerun can be checked.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
