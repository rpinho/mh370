# Referee record: flaptidal

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** What is the barotropic tidal (HAMTIDE11a, 9 constituents) velocity over each of five surface intervals of Argo float WMO 1901793?
- **Headline:** Five east/north tidal components (e.g. cycle 27 −0.04096 E, cycle 25 −0.05091 N m/s); sign convention verified by momentum check (M2/S2 alignment 0.954/0.994 vs −0.736/−0.801 reversed)
- **Numbers rerun or rechecked:** README table equals tidal.csv to printed precision for all 5 cycles; checks.txt gives M2/S2 alignments 0.95386/0.99356 and reversed −0.73648/−0.80069 ✓; sensitivity statements recomputed from tidal.csv: nearest-grid max shift 0.00331 (cycle 25 N) ✓, no-nodal max 0.00119–0.00120 ✓, alt-astronomy ≤0.0000414 ✓, 1-min timing ≤0.000279 ✓; segment durations in raw/segments.csv equal end−start; verify/ is byte-identical to the top level. hashes: only 1 of 39 listed raw files present. checks.py/timing.py not run: HAMTIDE ASCII/DAS/binary and Argo NetCDF absent (and pyTMD/UTide not installed).
- **Notes:** The harmonic synthesis itself cannot be recomputed here, so tidal.csv values are checked only against the README and the stored checks.txt. The velocity-file phase sign is inferred, not documented by Hamburg; the supporting momentum test uses wet interior nodes only and the README states it cannot confirm absolute epoch. Depth-averaged barotropic tide only (no internal tides); no uncertainty claimed.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** tidal.csv matches the README table. Nearest-grid sensitivity: cycle 25 N −0.05422 vs −0.05091 = 0.00331, as stated. Momentum-balance sign check M2/S2 alignment 0.954/0.994 vs reversed −0.736/−0.801 (checks.txt).
- **Rigor notes:** Single commit, no frozen plan. It is a deterministic calculation, so that matters less. The current-phase sign convention is inferred, then tested by momentum balance.
- **Location relevance:** NONE. Input to flapcycle.
- **Open threads:** None.

## What was excluded and why

- Codex source: `work/flaptidal/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 8
- excluded type (.ascii): 26
- excluded type (.das): 26
- excluded type (.dods): 18
- excluded type (.html): 2
- excluded type (.nc): 2
- excluded type (.xml): 2
- excluded type (noext): 2
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
