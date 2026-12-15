# Referee record: allchannels

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Can one additive frequency offset fit every satellite channel for 153 frozen route fits?
* Headline: Timing-only fits: −2 Hz leaves 8 of 51 failing; −1.5 Hz passes all 51; the three per-model common intervals do not intersect
* Numbers rerun: `controls()` (4,096 interval cases) rerun and passing; table recomputed from common.csv: exact; check.py passes
* Referee notes: common.py needs 5 absent siblings. Which model label maps to which fit, and "upper limit from the late phone call", cannot be verified here

## Referee detail

- **Can't rerun.** common.py imports `../earlierarc`, `../locationwidth` and reads `../longwidth`, `../twocalls`, `../uniformfit`, all absent. replay.sh also compiles `../locationwidth/walk.cpp`.
- **Rerun.** SHA256SUMS OK; check.py passes. I extracted `bounds()` and `controls()` and reran them: "4096 verified".
- **Recomputed from common.csv:**
  - Fits passing at −2 Hz: 19 (bend_speed), 43 (timings), 0 (joint), so 8 of 51 timing-only fits fail.
  - All 51 timing fits pass at −1.5 Hz.
  - Common intervals: −1.627..−1.149, −1.914..−1.335, −1.250..−1.174.
  - Last column: 29 / 51 / 46.
  - Joint and timings intervals are disjoint, so "no common intersection" holds.
  - Removing the final bursts changes no limit (low = no_final_low for all 153).
- **Caveats:**
  - The mapping of labels to fits (bend_speed = "Least squares", timings = "Smallest worst timing miss") is plausible but defined in absent code.
  - The last column is the timing-pass count. Timing is independent of a frequency shift, so this is not a separate joint test.
  - "Upper limit came from the late phone call": `ub = 1` is the upper voice extreme taken from `twocalls/intervals.csv` (absent). Which call it is cannot be confirmed.
  - At −1.5 Hz only 34 of 51 joint fits pass; the headline is correctly restricted to the timing-only fits.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
