# warmquality: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Do any of the 399 center windows or 3,192 matched neighbors trip the flatness, clipping, dark-patch or stripe screens?
- **Headline:** None did. A looser stripe cutoff (15) flags 2 centers and 10 neighbors. Two neighboring windows have unusually low contrast.
- **Numbers rerun / recomputed:** `results.txt`: flags [0 0 0 0 2 0] centers and [0 0 0 0 10 0] neighbors at cutoff 15; planted-bar detection 4,083 / 4,096 and 12 at a 4 px offset. `extra.txt`: smooth3 neighbors 2, smooth5 7, smooth2 0; 729-shift supplements 162 nonzero (max 1). `quality.py` controls: scrambled steps 51 and 66 (unmatched) and 1 / 2 (strict) across seeds. `terrain.txt`: slopes 7.938° and 4.978°; range 0.83–14.42 and 0.90–12.10°; old patch 24.078°. 606 shared pixels agree. Nearest simulated point 1,753.56 m. Dark components 2 / 5 / 11. Shared smooth pixels 360.
- **Notes:** (1) `checks.csv` and `extra.csv` ship, but the image inputs do not (the study needs warmnative, darkcontext, depthcontext). Replay not possible here. (2) **Wording.** "Raising the sign requirement to 23 reduced that scrambled count to zero, although one and two synthetic shuffled cases still passed across two seeds" is self-contradictory. The result is 0 on resampled neighbors and 1 and 2 on the synthetic seeds. (3) The low-contrast finding rests on a smoothness cutoff of 3, with only row 16 retained by the ratio test. The bright-window comparison set has 11 members. The README does not call this an artifact, and terrain slope cannot explain it (one depth cell spans a whole window). (4) "No flagged window" refers to frozen screens whose own detection power is partial: the displaced bar screen caught only 12 of 4,096.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **HOLDS (null result; one wording slip)**
- Ledger check: results.txt: 0 center flags; stripe-15 flags 2 centers and 10 neighbors ✓. extra.txt: 162/729 shifts pick one smooth window ✓. Slopes 7.94° / 4.98° vs 24.08° for the old patch ✓. The slip: the README says raising the sign rule to 23 "reduced scrambled count to zero", but extra.txt still shows 1 and 2 synthetic scrambled passes (0 only on resampled data).
- Rigor notes: The failed calibration was recorded (ADDENDUM e1e3c36) before the tests were applied to real data. The slope follow-up is labelled post hoc.
- Location relevance (ledger): NONE
- Dropped threads: None material.

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 14 files, 497,946 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `.gitignore`: excluded type (.gitignore), 13 bytes, sha256 32dae3052f331ee34d628ef535709b301259a45df7c7522c4d35dcf49873f00b
- `dir:./.git`: vcs/env/cache/scratch duplicate dir
- `dir:./__pycache__`: vcs/env/cache/scratch duplicate dir

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
