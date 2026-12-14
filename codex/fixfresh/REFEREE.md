# Referee report: fixfresh

## Referee verdict: PASS-WITH-NOTES

**Question (referee's reading):** Between the 15:30 and 16:00 UTC fixes on 13 Dec, how far did the ship move and did it come closer to any of 22 reference points?

**Headline:** The ship moved 113 m. It was 183.21 km from A and 153.04 km from sample 13102. None of the 22 points had a new closest approach since 6 Dec.

**Numbers rerun or recomputed:** Not rerun: `calculate.py` needs `fixes.npz` (unstaged). Recomputed from `compare.csv`: 22 rows. `last_km − entire_new_segment_lower_km` is 0.1127–0.1128 km everywhere (the 113 m). A = 183.2125 km and 13102 = 153.0422 km. `new_min_km = prior_min_km` for all 22. The smallest margin over an earlier fix is 138.585 km (13102). 25 km at 50 km/h × 0.5 h is correct. 113 m over 0.5 h is 0.12 kt, consistent with the 0.1214 kt claim.

**Referee notes:** The 113 m is only visible as a difference in `compare.csv` (the script prints it, but no result file stores it). It is consistent with the checkable numbers but cannot be reproduced. Wording is appropriately limited ("surface vessel only").

## Ledger notes (independent re-review, read after the blind verdict)

Ledger verdict: HOLDS. Location relevance: NONE.

WGS84 move recomputed as 112.7 m and 0.1214 kt from the ship-track file. Superseded by later fixes, which agree.

## What was excluded and why

Staged from the study's `src` folder. Only write-ups, code and small result files (<500 KB) were copied.

### Not staged

- `fixes.npz` (4972 bytes): type not published (data/binary/other)

### Scrubbed

Absolute local paths were replaced with relative paths or `<local>` in: none. SHA256SUMS lines for these files will not match the staged copies.

## Credit

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
