# Referee record: flapwave

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** Does adding ERA5 Stokes drift (and choice of which term is rotated 20° left) change which simulated release disk best approaches Réunion by day 508?
- **Headline:** Yes: southernmost disk 88 vs A 220 (rotate extra term only) but 88 vs 20 when whole leeway vector rotated; 10° gives 4 vs 268; buoy test shows no clear wave-model skill (30 d median 194 vs 218 km; 90 d 466 vs 685 km)
- **Numbers rerun or rechecked:** Copied folder, reran ref.py (independent SciPy/complex-vector/calm/direction controls): all passed (field err 2.1e-15, diffusion variance 1.014/1.000). Compared README table to hits.csv: all 30 cells match (primary 220/266/273/238/88/286; new seed 252/262/234/263/123/302; 10° 268/221/256/249/4/74; rotate-all 20/27/16/25/88/37; wave-only 6/5/6/2/0/0); 11 cases × 6 sites × 4096 = 270,336 ✓; south dry 3,062 / exited 21 ✓; dry0 case leaves r100 unchanged ✓; validation.txt: 30 d 193.71 vs 217.65 km, 12/26 closer; 90 d 465.82 vs 684.94, 16/24 closer, only 1/24 within 120 km ✓. SHA256SUMS 19/20 OK (wave.npz absent). run.py not run (needs indian_holdout/ocean.npz, wave.npz).
- **Notes:** Primary hits.csv not regenerable here. For the southernmost disk 3,062 of 4,096 primary paths (and 3,390 at 10°, 1,063+2,838 in the zero-rotation case) terminate on a dry cell, so counts such as 88 and 4 come from a minority of survivors; README discloses this. Sign flips between tables (88 vs 220 and 88 vs 20) demonstrate sensitivity to modelling choices, which is what the headline claims – no ranking is supported. Buoy test (26/24 tracks) can't validate the extra flaperon term (stated).

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** hits.csv primary r100 A 220, SE 266, 12062 273, ref 238, south 88, north 286. rotate_all 20/27/16/25/88/37. left10 south 4. validation.txt: 30 d medians 193.71 (current+wave) vs 217.65 (shortcut), 12/26 improved. 90 d 465.82 vs 684.94. Exact.
- **Rigor notes:** Preregistered first. Southern disk loses 3,062/4,096 to dry cells, disclosed. Winds/currents share the flapreach pipeline (unshifted NCEP).
- **Location relevance:** NONE (by design). Together with flapreach it shows Réunion arrival cannot rank origins.
- **Open threads:** (1) Not re-run with the +6 h wind correction. (2) 75% dry loss for the south disk needs coastal handling (flapsegment exists but was applied only to A/SE in flaparrival). (3) No field validation of the rotated extra term for a damaged flaperon.

## What was excluded and why

- Codex source: `work/flapwave/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- excluded type (.npz): 1
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
