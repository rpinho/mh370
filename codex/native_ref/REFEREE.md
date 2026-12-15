# Referee record: native_ref

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Do the Deep Tow sonar cutouts at the 105 modeled contact positions contain featureless, saturated, dark or striped regions compared with nearby windows?
* Headline: No center window was flagged. One of the 840 comparison windows (SW of position 10) was dark and striped. A 173-pixel dark region lies 237 m from the nearest point.
* Numbers rerun: Consistency check of every README number against results.txt, dark.txt and checks.csv (the single flagged row: ratio 0.2009 = 44/219, stripe 51). Everything matches.
* Referee notes: Not rerunnable (../powernative with native.npz and mapped.csv is absent). The detector is very selective: a 20-unit bar is caught 6 of 4,096 times. "No flag" is therefore weak evidence of absence (the study says so).

## Referee detail

- **Claim vs files.**
  - results.txt shows center flags all zero and comparison flags of 1 dark, 1 stripe≥30, 8 at ≥15 and 1 at ≥45.
  - checks.csv shows the single flagged window: row 10, offset (−32, +32), southwest with y positive pointing south. It has min_ratio 0.200913 (44/219) and stripe 51.
  - Groups: 25 and 59.
  - Matched shifts: 713 and 3,564.
  - Bars: 4,083, 20 and 6.
  - dark.txt shows 173 pixels at 237.33 m, touching x=0 and y=100 (left and bottom edges). The threshold 80 split gives 77 and 61; threshold 120 gives 215.
- **Caveats.**
  - The study depends on ../powernative (native.npz and mapped.csv), which is not here. Neither the pixel data nor the "modeled position 10" identity can be checked.
  - The stripe detector catches 20-unit bars only 6 times in 4,096 and misses bars offset by 4 px. A clean result says little about whether objects are absent (stated).
  - Overlapping windows are not independent (stated).

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
