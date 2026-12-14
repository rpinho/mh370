# Referee record: markmask

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: How far must the ship deviate from interpolated hourly positions for the proposed January sortie to fit?
- Headline: Two unusually large hidden turns (> ~8.5 km each at launch and recovery, one > 8.85 km) would be needed. No evidence of a vehicle or wreck.
- Numbers rerun / recomputed: Not rerunnable (tracker `.js`, `hidden.csv` absent). Recomputed from `summary.csv`, `controls.txt`, `stress.txt`, `compare.txt`, `analytic.txt`, `route.txt`: thresholds 8.48/8.45/8.85 km and 7.98/7.95/8.75 km; 6.72 km analytic; 14 kn is 5.74 min short; the table medians and maxima (0.710, 5.728, 11.999; 3.225, 10.196, 22.422; 0.558, 4.050, 10.094; etc.).
- Referee notes: The per-period "above 8.854 km" counts (8, 0, 0, 0, 6, 420) are not in any shipped CSV (`summary.csv` has only >142, >300, >1000 m columns). The hidden-midpoint test uses 2 h spacing; the requirement is one hour. Only the Nov/Dec 2026 tracks have half-hour data (146 and 22 matched cases). The results rest on one hold model (20 min, 15 kn, instantaneous turns) and on a public reconstruction of the track, not raw AIS. "Unusually large" is relative to those tracks; 8 of 574 January midpoints exceed 8.854 km.

## Referee FATAL-list items and release flags

- Claim(s) with no supporting output file in this folder, read as unverified: per-period "above 8.854 km" counts.
- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS (conditional)
- Ledger check: summary/analytic: event departure lower bound 6,724.9 m at 256 subdivisions (README 6.72 km triangle bound). README table: Jan 2 h spacing has 8/574 hidden midpoints above 8.854 km, Dec 1 h has 0/617.
- Ledger rigor notes: Freezes d2b910f and 87d18f7 before measurement. The README states the strong requirement mostly vanishes without mandatory stops.
- Location relevance (ledger): NONE (it is about a vehicle-sortie hypothesis, not the aircraft).
- Dropped threads: Its own falsifier, independent sub-hourly January 2026 positions, was not obtained (AMSA January subset not used).


## Excluded from this staged copy

- Directories: `.git/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: .js (8) (raw or cached data, images, PDFs, logs, raw web responses).
- Notable excluded data files (SHA256, size in bytes):
  - `sc2.js` a292b95a9aa9cb7c6dbb94c4f1987ccc05eba228a9215ebed24de4bbfb15b1c9 (52,331)
  - `sc3.js` 9f953f670222b5bca755f5fc2a6c6a9d1d9c5e0c762145d4e9c7b64a93ccec04 (55,878)
  - `current.js` 4fd9f2abb274fbd65c96ca834dc18f74d414d425bd52896c426b90ccc2a5a1f6 (62,587)
  - `phase1.js` 54efcdc5e6196da3f618d0dc9ac1cef87d7347241d618d9da2f3d8751918d40a (32,928)
  - `phase2.js` e2dc0a50476bb3a7fcb68132ec3152c4e09a2801ee2cd0dba65a6629200430a5 (46,550)
  - `hidden.csv` 9ada5241355798e7cb870b9f019ad5e135720dbb796f16c4fef249ec9f18e718 (976,675)
  - `phase3.js` 474a90f05801bc7d06c54168ede7bb2eb1817915daa37e9b384e4fa1910fd4a9 (49,852)
  - `sc4.js` e3611f100979cd094095e75c9a519a101abefe61314c8e3221a5608e2eb4e233 (52,649)
  - `sc1.js` 9f31099ff4aa7a3f24b0f856f0cd7caf12098b15803161db592a8e668625fde4 (22,400)
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
