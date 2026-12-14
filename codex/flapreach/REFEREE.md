# Referee record: flapreach

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** Can simulated drift to Réunion (flaperon wave/leeway hypothesis) rank the southern endpoint sites (A, SE, 12062, 35.6S, extreme south/north of 313 contacts)?
- **Headline:** No: the ranking flips with a 10° change in drift direction (southernmost 78 vs A 11 at 20° left; A 57 vs south 2 at 10° left), so no secure ranking
- **Numbers rerun or rechecked:** Copied folder to /tmp/referee_rerun/flapreach, reran ref.py (independent SciPy/complex-vector controls): all passed (field error 2e-15, diffusion variance 1.014/1.000, "12 x 4096" controls). Checked all 24 table cells and the 81/1,299 and 1,784/1,691 loss figures and 319,488 = 13 cases×6 sites×4096 against hits.csv: all match. SHA256SUMS 12/12 OK. run.py NOT rerun: needs ../indian_holdout/ocean.npz and ../terminalfootprint/mapped.csv (absent).
- **Notes:** The primary hits.csv counts cannot be regenerated here, only audited as a file. Counts are small (2–78 of 4096) and in the 10°-left/increment-only rows the southern extreme loses ~1,700 of 4,096 tracks to domain exit and another ~1,700 to dry termination, so "2" is not a like-for-like count; README discloses this. The sign/direction of the effect (not the magnitudes) is the only supportable reading; README's "no secure basis" wording is right. Not a CSIRO reproduction.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** hits.csv primary r100: A 11, SE 41, 12062 10, ref 18, south 78, north 39. left10: 57/75/61/53/2/13. All match the README. South primary loses 81 exits + 1,299 dry of 4,096. At 10° it loses 1,784 + 1,691.
- **Rigor notes:** Plan frozen 3 min before run, with an explicit "twofold separation across the whole panel" rule, which is applied and failed. Winds are NCEP R1 at 00/12 UTC reference labels, i.e. before flapwindqc found the +6 h valid-time lead. This is a negative claim, so it is robust to that.
- **Location relevance:** NONE (by design).
- **Open threads:** (1) Not re-run with the +6 h wind correction from flapwindqc (flaparrival re-ran only A vs SE). (2) What happens to the heavy dry/exit losses for the south site under real coast handling was never redone for the six-site panel. flaparrival TOUCH used flapsegment for A/SE only.

## What was excluded and why

- Codex source: `work/flapreach/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
