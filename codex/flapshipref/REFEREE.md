# Referee record: flapshipref

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** Independent audit: does BRAN2023 collocated to the FNCM ship transect reproduce the local (Dec 3) east velocity, and can the discrepancy be attributed to the model?
- **Headline:** Local east component differs strongly (obs−model −0.154 E) but it is also present elsewhere on the transect (−0.279) and a 2-parameter instrument correction nearly removes it; attribution unresolved, no correction recommended
- **Numbers rerun or rechecked:** From paired.csv/tests.csv/bias.csv/transfer.csv (stdlib): table reproduced exactly – local 154 profiles obs −0.117/+0.214, model +0.037/+0.176, residual −0.154/+0.038, sign 3/154 and 149/154, RMSE 0.195; rest 734: 274/665, −0.279/+0.020, 0.415; nearest-wet 173 profiles, 03:30:47–10:14:53 UTC window; sensitivities (z2.5 −0.191; levels −0.155/−0.152; noon −0.164; ±12/24 h −0.109/−0.127/−0.166/−0.169; nonlocal −0.289…−0.261); bias fits (−0.1184/−0.0971, −0.1848, −0.3416; proportional −0.0386/−0.0326); K fit 1.888°/1.0395, corrected local +0.008/−0.004, RMS 0.123; turn jump observed +0.001/+0.009 vs predicted +0.084/+0.134. Scripts not rerun (manifest.sha256: all 9 inputs absent).
- **Notes:** Inputs absent so interpolation/QC cannot be regenerated; I only audited the paired table onward. Strongly hedged wording is justified: 154 profiles are serially dependent samples of one ship passage, instrument-correction fits swing from −0.150 to +0.169 depending on training window (README says so) and "turn" analysis is exploratory with 138 pseudo-turns not a calibrated test. Uses same data as flapshipflow (not independent evidence of reality, only of the collocation arithmetic; numbers agree: 274/734, 3/173). Local profile count differs between studies (154 strict, 172/173 nearest) – both disclosed.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** Recomputed from paired.csv: local common n = 154, obs E −0.117, model E +0.037, residual −0.154/+0.038, E-sign agreement 3, RMSE 0.195. Rest n = 734, residual −0.279/+0.020, agreement 274, RMSE 0.415. Exact.
- **Rigor notes:** Plan frozen first. It independently agrees with flapshipflow. Turn analysis is labelled exploratory.
- **Location relevance:** NONE.
- **Open threads:** Same as flapshipflow: no reciprocal transect or calibrated heading data was obtained.

## What was excluded and why

- Codex source: `work/flapshipref/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
