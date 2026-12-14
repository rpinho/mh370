# Referee record: flapturns

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS
- **Question:** Do ship-velocity-correlated apparent currents at three navigation-defined turns (FNCM transect) justify an instrument correction (β) at the local turn?
- **Headline:** The near (local) turn by itself does not establish a correction; remote double turn shows β≈−0.018+0.036i (pooled) but depends on the first event (86% weight); omitting it gives +0.003+0.007i
- **Numbers rerun or rechecked:** Reran turns.py (stdlib, ~1.5 s) in /tmp/referee_rerun/flapturns: output IDENTICAL to result.txt (62 lines) when run under Python 3.14 (fails under 3.9 with a fromisoformat 'Z' error – README requires 3.11+). All README numbers match result.txt: events 865/556/50 km, pairs 40/30/39, weights 85.9/9.1/5.0%, β values, radii .01901/.04411/.05825, pooled −.01814+.03614i, omit-first +.00337+.00691i vs .03405, equal weight −.00069+.01715i, separation .04225 < .06133, local-only radius .04276 (13/108) vs .05825 (386/1066), .249/.300 m/s at 3.311 m/s, 1° power 8–10%, scramble false alarm 17.3% vs 4.55%. Input hashes checked by the script itself.
- **Notes:** Wording is conservative and the numbers support it. A reader should know: the pooled "exceeds all 6000 draws" is driven by one event; the local-turn test has low power (1° transverse injection detected only ~8–10%, 3° ~46–86%); events share observations; "ship velocity" is centred GPS (no heading); a constant offset or a true current proportional to ship velocity is unobservable; resampling gives no frequentist coverage.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS (descriptive)
- **Ledger check:** result.txt matches the README table (weights 0.8591/0.0906/0.0504. Pooled −0.01814+0.03614i. Omitting event 1 gives +0.00337+0.00691i, under radius 0.03405. Local radius 0.04276, 13/108).
- **Rigor notes:** Single commit, no PLAN or freeze. Window selection is navigation-defined but chosen by the analyst. The depth-difference version cancels β (abs 0.0087), so a barotropic current cannot be excluded. Uncertainty radii are honestly called non-frequentist.
- **Location relevance:** NONE.
- **Open threads:** Same unresolved instrument-vs-model question as flapshipflow/flapshipref. No calibrated heading record was found.

## What was excluded and why

- Codex source: `work/flapturns/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
