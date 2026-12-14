# Referee record: flapsolver

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** Does shrinking the time step / using RK4 rescue the drift-based origin test (A vs SE, 119.87 km) and are the integrators numerically converged?
- **Headline:** No: all 9 integration settings agree on every scored A–SE comparison at 90 d (16 drifters; currents & wind+currents 62.5%, waves 50%); but individual tracks shift up to 412/300/476 km between 6 h midpoint and fine RK4, flipping 6 of 19 outcomes at 0.816 km (52.6→42.1%)
- **Numbers rerun or rechecked:** From scores.csv/stability.csv/cases.csv (stdlib): 90 d A_SE rows n=16, 0 flips in all 27 model×setting rows, 0.625/0.625/0.5 ✓; stability medians 0.63/0.90/0.97 km, max 412.29/299.99/476.07 km ✓, mid vs rk at 0.375 h max 2.84/0.57/13.84 km ✓, wave median error ~600.2–600.6 km (README "about 601") ✓; C5_C6 currents mid6 0.526→0.421 with 6 changed IDs ✓; C5_C8 waves 0.553→0.474 ✓. results.sha256: cases.csv matches, traj.npy absent. Scripts not rerun (ocean.npz, wave.npz, paths.csv, traj.npy absent).
- **Notes:** The core number (A_SE agreement) is trivially robust because n=16 binary votes at 0.5/0.625 with ties resolved identically; 10/16 vs 8/16 is not a difference between current and wave models and README only says "picked … half the time". "Fewer than the required 20 drifters" – the 20 threshold is not in the PLAN.md present here (unverifiable). The “19 common drifters” (stability) and “16” (A_SE) sets differ, both disclosed. Cannot regenerate trajectories.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** scores.csv: at 90 d with n = 16 on axis A_SE (119.87 km), win = 0.625, 0.625, 0.5 in all 9 settings for models 0/1/2. stability.csv max shifts at 6 h midpoint 412 / 300 / 476 km. mid vs RK4 at 0.375 h: 2.84 / 0.57 / 13.84 km. Exact.
- **Rigor notes:** Plan frozen first. It states that it failed its own ≥20-drifter requirement. Inherits unshifted 12 h NCEP winds from flaphold.
- **Location relevance:** NONE (origin test is at chance).
- **Open threads:** (1) Needs more surviving undrogued drifters to reach the planned n ≥ 20. Not done. (2) Not re-run with flapwindqc's +6 h wind correction.

## What was excluded and why

- Codex source: `work/flapsolver/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- excluded type (.npy): 1
- excluded type (.npz): 2
- `paths.csv`: over 500 KB (2761730 bytes, sha256 19115a45b2b863497a35f79d1c4a1784da78999b320a04683d640ca71b07a8e6)
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
