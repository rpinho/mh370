# Referee report: markdec14

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** Did one surface line cross the midpoint of two paired image centroids on Dec 20 2014 (05:22 UTC, SW, 1.8 kt, 7.7 m offset)?

**Headline.** A candidate surface line crossed the midpoint at about 05:22 UTC with 7.7 m offset (idealized alignment, not positioning precision); no attribution to a sensor pass; conditional crossing 06:34-07:29 UTC for a 4-7 km lag.

**Numbers rerun or checked.** Not rerunnable: all 7 SHA256SUMS entries point to ../../simsmall, ../../marknav etc. (absent), so audit.py cannot regenerate expected.txt. Read shipped expected.txt against README: 4096/4096 injections and 0 nulls, 1003 scrambled false crossings / 1 after full-run screen, offset -7.7 m at 05:22:23 with n=7 aligned obs, bracket 04:42:40/06:12:01 both 1.8 kt, Dec 24 neighbour lane -1609 m, lag table (4 km 06:34, 7 km 07:28:30, 10 km 08:22:32), ETOPO1 4697.7 m, cable max horizontal 6.475/7.677 km, 16.42-16.58 min. All match.

**Referee notes.** Result is stated only as a surface-AIS coincidence; the README itself says no specificity is claimed (time scrambling makes 1003 local crossings), the pair and area were selected for study, and parallel ~1.6 km lanes exist by design, so a 7.7 m offset is not evidence of a sensor pass (other-lane offsets: 1.6, 3.2, 4.8 km...). Cable-lag crossing times use an illustrative, generic 8-9 km cable, not a measured payout. Raw monthly DBFs, pairs.csv and ETOPO file absent, so everything rests on expected.txt as shipped.

**Referee FATAL-list mentions (none falsify the claim):**

5. **markgeo15 / markgrid / markdhjnav / markdec14 (wording rather than numbers)**: each headline sentence is stronger than its own frozen test ("recurring separation", "broad region repeats", "plausible lead", 7.7 m offset), mitigated by hedges in the same README; a reader should take the caveats in the row, not the first sentence.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: Recomputed from the expected.txt bracket fixes (04:42:40 along 1.1904/across 0.0049 NM, 06:12:01 along -1.4866/across -0.0155 NM). The interpolated crossing is at 05:22:23, across -7.73 m, which matches. Neighbouring lines sit at about 1,600 m spacing (-1609, +1601 m), so a lane at the midpoint is expected by design.
- Ledger rigor notes: PLAN 86d0ef1 came 3 min before the README. The area and pair were chosen before the test, which the study admits. The time-scramble null gave 1003 false crossings (1 after screening), so it claims no specificity. Wording is honest.
- Location relevance: NONE. It concerns attributing an image feature to a 2014 tow line, not the aircraft.
- Dropped threads: No daily sonar log or line-to-pass attribution for Dec 19-21 was found. Dec 25 may repeat the Dec 24 line, which was not checked.
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.

## What was staged and excluded

Staged from the study's `src/` folder: 8 files, 25,576 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `__pycache__/`: excluded dir (vcs/cache/replay clone)
- `.git/`: excluded dir (vcs/cache/replay clone)
- `.gitignore`: type not published (no ext), 13 bytes

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

`verify.sh` was re-scrubbed on 2026-12-15. The first path scrub also removed the closing brace of a `${VAR:-path}` default, so the copy the referee saw failed `sh -n`; the local path is now `$LOCAL` and the script parses.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
