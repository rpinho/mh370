# Referee report: markframe9

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** At 95.19659 E, -33.17799, is the GP (blank) image opening confirmed by the other native rasters (DHJ, phase 0/1)?

**Headline.** The ~622 m radius GP-only opening at the query has alternate-raster values everywhere except a 25.27 m2 residual 7.75 km away, so the GP blank is a GP-only opening and the investigation closes there.

**Numbers rerun or checked.** Not rerunnable (rasters in ../../* absent; all 9 SHA256SUMS entries unreadable). result.txt hash matches OUTPUTS (2a11b421...). Read result.txt vs README: query values GP 0 / DHJ 37 / P0 0 / P1 207, EDT 621.762 m (bracket 616.96-626.57), 693,397 px, 17,499,448 m2, D 4720.27 m, centroid 5.514 km, DHJ cover 99.938886 %, P1 47.789516 %, union 99.999856 %, missing 25.26605 m2 (two methods), prior component 95203, 29.57 km to 75. All match.

**Referee notes.** Statement is about displayed pixel values only. It depends on treating value 0 as blank (GP declares no nodata) and on 1-255 as valid in the alternate rasters; the alternate union counts a DHJ pixel of any nonzero value. No inference about survey quality or aircraft. Rest of the 'closes the investigation' wording applies to the frozen stopping rule, not to the seabed.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: result.txt union coverage 99.999855618%, missing 25.26605 m², the same by GEOS. Recomputed the equivalent radius sqrt(25.27/pi) = 2.84 m, which matches.
- Ledger rigor notes: PLAN 3a89deb came 3 min before. The stopping rule was frozen and followed. Independent clipping agrees.
- Location relevance: NARROWS (trivially). It removes one apparent image gap as a lead.
- Dropped threads: None. It closed itself by its frozen rule.
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.

## What was staged and excluded

Staged from the study's `src/` folder: 9 files, 19,373 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `.git/`: excluded dir (vcs/cache/replay clone)
- `.gitignore`: type not published (no ext), 18 bytes
- `tmp/replay/`: excluded dir (vcs/cache/replay clone)

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

`replay.sh` was re-scrubbed on 2026-12-15. The first path scrub also removed the closing brace of a `${VAR:-path}` default, so the copy the referee saw failed `sh -n`; the local path is now `$LOCAL` and the script parses.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
