# Referee: aiscounter

## Verdict: PASS-WITH-NOTES

Blind referee (clean-room Claude, saw only the staged files):

- **Question:** Do paired intensity steps at blank edges recur in intact strips?
- **Headline:** All 34,228 native Deep Tow zeroes in the 40 × 34 km box belong to one omission. Paired changes alone do not diagnose a processing error.
- **Numbers rerun:** No. Matches `count/area/scan/minus/plus/referee/adversary.txt`: 34,228 zeroes, 143 of 436,082, 0 of 268,883, 1044/4096 planted recovered.
- **Notes:** "One omission" rests on all zeroes lying in a ±500 × ±700 m box. There is no connected-component test. The detector recovers only 1044 of 4096 planted steps, so a null result is weak. `ATTACK.md` and `CHECK.md` were written after seeing the 143 hits. `example.txt` shows 34,526 zeroes on the display grid against 34,228 native. This is unexplained.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS.
- A synthetic calibration bug (filter wraparound) was found and fixed in commit 7cf7b3e, and the fix is documented.

## Excluded from staging

- folder .git (1): git history
- *.npy (1): cached array
- *.npz (3): cached arrays / raw grids
- *.png (1): figures and image tiles (not in the include list)
- Source folder used: `src/` (the `fresh/` rerun clone and top-level logs were not staged).

Raw inputs are listed with hashes in the study's SHA256SUMS, so a later rerun can be checked.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
