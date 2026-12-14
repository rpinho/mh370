# Referee record: missionref

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: In the final 14:30–18:00 UTC recovery window, can the paired route to A and 12062 be flown under different assumed ship handling, and can any ship reach the 399 southern contacts?
- Headline: Feasibility flips with assumptions: e.g. 12.2 kt cap and 20 min slow handling gives an exact window 17:39:34.04–17:40:49.20. No ship at 50 km/h gets nearer than 261.18 km to any southern contact.
- Numbers rerun or recomputed: RECOMPUTED from `paired.csv`, `southern.csv` and `checks.txt`: the full 7-row table (grid first/last times, exclusions) matches. Exact window 574.04 s–649.20 s past 17:30, sphere 570.11–652.03 s, critical cap 11.911906 kt, 0.06297 m/s², −27.58 km at 60 h, −2.75 km at 25 min, 14:30 witness at 76 h, 261.18 km, and 5.1314/4.2930/3.7846 kt all match. **Not rerun**: `fixes.npz` (listed in `SHA256SUMS`) is absent, so `mission.py` and `referee.py` fail.
- Referee notes: The result is a conditional existence proof about one hypothetical route on a public reconstruction, with positions treated as exact. The README says so clearly. The exact 20-minute window was derived after seeing the grid result (disclosed). The "variable 12.2 kt, 20 min" cell is knife-edge, since the 25 min case is excluded by 2.75 km. Do not quote the 75 s window as an operational estimate.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: checks.txt: 12.2 kt window 574.04–649.20 s after 17:30 = 17:39:34.04–17:40:49.20. Critical cap 11.911906 kt. Accel 0.062975 m/s². southern.csv 26.998 kt floor 261.187 km. Southern necessary 5.1314/4.2930/3.7846 kt. Matches.
- Rigor: Frozen 61bdae3 first. The exact-window case was derived after the grid result (disclosed). It is about present-day ship operations, not the aircraft.
- Location relevance: NONE (about 2026 search operations, not the wreck).
- Dropped threads: Short-cadence vessel positions / ops logs for 17:00 UTC 13 Dec: not public, not done.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.
fixes.npz not staged.

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
