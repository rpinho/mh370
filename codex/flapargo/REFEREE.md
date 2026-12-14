# Referee record: flapargo

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Do HYCOM/BRAN currents predict motion of Argo floats surfacing within 500 km of 35.555S 92.25E, 7–24 Mar 2014?
- **Headline:** 4 surfacings (3 floats, 70 fixes); closest 390 km; BRAN beats HYCOM on 3 of 4, not on cycle 153; cannot distinguish flow at the reference point
- **Numbers rerun:** fixes.csv = 70 fixes; table rows (obs, herr, berr, hours) match tests.csv; class-3 206: 10.66 h, 6.87 vs 2.93 km ✓; combined.csv Hwins 2/25 ✓; stress.csv 206 Hwins=0 in all rows ✓; coverage.txt 302 files ✓; broader.csv 4 files inside circle ✓; 390.0 km nearest ✓. SHA256SUMS: all `../raw/*.nc` entries unverifiable (raw absent). Model scripts not rerun (numpy, raw nc, HYCOM/BRAN subsets absent).
- **Notes:** (1) n=4 episodes, 3 floats; model preference is not a statistical result. (2) "Both models miss the observed motion" for 206: BRAN error 2.40 km is below the 4.49 km stationary error, so BRAN beats a no-motion null; only HYCOM (7.50) is worse than it. (3) Combined test is post hoc. (4) Cycle 153 favours HYCOM and flips under 0.5% wind; 152 flips under class 3 — preferences are fragile. (5) 390 km "closest observation" is a distance to a reference point, not evidence of anything at it.

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** tests.csv primary rows reproduce the README table: BRAN err 5.64/2.40/5.71/8.95 km, obs 7.52/4.49/5.42/9.32 km, durations 12.43/11.28/7.93/12.00 h. broader.csv: only 4 files have points inside the circle (5903312 D+R, 6900711, 5901664). Nearest 390.0 km confirmed. combined.csv: HYCOM wins 2/4096 (full) and 25/4096 (class 3) on cycle 206.
- **Ledger rigor notes:** PLAN cf93006 and DESIGN 3f25be2 come before results ec6f471. The combined test is labeled post hoc. n=4 episodes, 2 from the same float. Wording is honest.
- **Location relevance:** NONE. The floats are 390+ km away and the study says so.
- **Dropped threads:** None. Limits are stated as unresolvable with these data.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
