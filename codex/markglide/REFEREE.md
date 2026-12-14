# Referee report: markglide

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** Did a constant-velocity extrapolation of the four most recent half-hour AIS chords predict the 01:00 UTC Dec 14 position within 1.5 km?

**Headline.** Four-chord forecast missed by 195 m, last-chord by 203 m; a 20-minute stop inside 22:30-01:00 is bounded at <=15.82 min at 12.2 kt (24.06 min at 15 kt); no inference about wreckage.

**Numbers rerun or checked.** Not rerunnable: fixes.npz, ../../fix01/src/fixes.npz and the sites file are absent; source.txt holds only a commit hash and payload hash (not the track), so the fixes cannot be rebuilt. Read score.txt/history.txt/pred.csv: misses 195.1 m (mean), 202.7 m (recent), 8810 m (stationary), 4437 m (half speed); new chord 9.514 kt at 78.99 deg; stop bounds 15.816 and 24.064 min; history 'fast' qualifying case 1, 0 within 1.5 km (median 6.02 km). Re-derived the stop-bound formula from score.py; consistent.

**Referee notes.** A one-point forecast test: 1 success among 1 fast-straight cases, so it supports 'transit continued', nothing more. The README concedes the forecast time is not strictly prospective. 'Recorded before retrieval' (commit c3c06ea) and 'no closer sampled position for any of 1,326 checks' are not in any shipped file. The bound is on stationary time given chords and a speed cap, with a 300 m allowance; it is a loose bound, not a detection of a stop.

**Referee FATAL-list mentions (none falsify the claim):**

1. **markglide**: the claim that a forecast was recorded before the next public update ("c3c06ea"), and the 195/203 m misses, rest on `fixes.npz` (absent) and `../../fix01` (absent); `source.txt` holds only two hashes, so the track cannot be rebuilt. Only the generated `score.txt` supports the numbers. "No closer sampled position for any of 1,326 checks" appears in no shipped file.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: score.txt: mean 195.1 m, last-chord 202.7 m, stop 8810 m. Stop bound "12.2 kt across interior fix 15.816" min matches.
- Ledger rigor notes: PLAN 1738d12 was frozen before retrieval but after the event time. The README is honest that this is a held-back reconstruction, not a forecast. Only one earlier fast segment exists to compare.
- Location relevance: NONE. Live search-ship tracking, not the aircraft.
- Dropped threads: None.
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.

## What was staged and excluded

Staged from the study's `src/` folder: 11 files, 8,609 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `.git/`: excluded dir (vcs/cache/replay clone)
- `fixes.npz`: type not published (.npz), 6,238 bytes

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
