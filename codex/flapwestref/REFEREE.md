# Referee record: flapwestref

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** Blind replication: for each simulated scenario and ID group (floor(ID/2048)), how many trajectories come within 50 km of the WA mainland coast by quarter-day 1080, and how robust is this to distance method, threshold, early stops and time sampling?
- **Headline:** Counts per scenario×group (e.g. coarse-both 370…427, coarse-high group 4 only 13 hits but 2,035 early stops without hit); independent method agrees on all 221,184 scenario-ID classifications; threshold/timing/early-stop sensitivities change leaders
- **Numbers rerun or rechecked:** From results.csv, audit.csv, referee.csv, stops/results (stdlib): the 12×9 README table matches hit50 exactly; 12 scenarios × 9 groups × 2,048 = 221,184 ✓; 29,175 events, 28,817 whole-day, +9 interpolation ✓; referee: 12,361,619 positions, 5 UTM disagreements, 0 after refinement, 271 near-threshold records ✓; 1 ambiguous-at-1 m (fine-wind group 7) ✓; 3 terminal-extra IDs ✓; early stops coarse-high group 4: 2,035 (4 dry + 2,044 exit, 0 dry-nohit), fine-high 2,001 ✓; leader changes: coarse-both 7→4 at 75 km and coarse-high 8→6 ✓, replica/wave/wind group 4 at all radii ✓. SHA256SUMS: all 14 pinned raw payloads absent. Scripts not rerun (need ../raw trajectories, geometry).
- **Notes:** Counts cannot be regenerated; I audited the result tables and their internal consistency. README never states what "group" or each scenario physically represents (no question/headline sentence), so the table is a measurement, not a conclusion – appropriately, it explicitly refuses to infer interception/stranding. The domain window (110–122E, 18–36S) truncates trajectories so counts are lower bounds of "any approach"; the early-stop caveat is large (e.g. group 4 under coarse-high).

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** results.csv: coarse-both group hits 370/486/360/102/1439/906/674/1498/427 = table. hit75 group 4 1,619 > group 7 1,583 (leader switch at 75 km, as stated). coarse-high group 4: 13 hits, early_exit 2,044, exit_nohit 2,035.
- **Rigor notes:** Design frozen before scoring, and the group labels were blind. Good.
- **Location relevance:** NONE. It is a referee for flaparrival's WA counts.
- **Open threads:** None. flaparrival consumed it.

## What was excluded and why

- Codex source: `work/flapwestref/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
