# Referee report: markfullscan

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** How many fully enclosed image gaps in the GO Phoenix GP rectangle admit a WGS84 disk of radius 120 m?

**Headline.** Fifteen distinct enclosed gaps admit a 120 m disk under both DHJ-zero conventions; lower limit at smallest success 125.774 m, greatest rejected upper limit 112.126 m; one boundary-touching blank region recorded separately.

**Numbers rerun or checked.** Not rerunnable (four ~GB GeoTIFFs absent; 6 of 16 RESULTS.sha256 files (the .npz archives) not shipped; the C++ reducer needs the data). From shipped CSV/JSON: primary 27 enclosed components, 15 has_disk=yes / 12 no; dhj0valid 25 components, 15 yes / 10 no; min lower of successes 125.774 m, max upper of rejects 112.126 m; the 15 witness points are identical (to 1e-5 deg) in both runs; summary.json 27/25 components, 12 immediate certificates, 0 unresolved, 1 boundary. All match README.

**Referee notes.** Gap = a pixel is zero. README states that zero may be real low amplitude and that treating GP's GDAL all-valid mask literally gives zero blanks, so the count is conditional on the zero-is-blank convention and the pixel-rectangle model without navigation error. Not a sonar-coverage or detectability statement (README says so). The component of 15 includes all gaps within the outer GP rectangle only. Hash lists cover the CSV/JSON, which I verified present; replay claim (clean clone reproduced) is the author's.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: From primary_refined.csv and dhj0valid_refined.csv: 15 has_disk = yes each, the same 15 witness latitudes (-32.99 to -34.58). Min success lower bound 125.774 m, max reject upper bound 112.126 m. Matches.
- Ledger rigor notes: PLAN dff4a3a, then controls ed039e1, then scan. This is the right order. Interval bounds are conservative. 4096 injections and scrambles behaved. It is explicit that these are image properties, not coverage.
- Location relevance: NONE directly. Possible unscanned holes, but operational coverage is unknown.
- Dropped threads: Whether each of the 15 gaps was actually unsonified. This was pursued piecemeal (markdepth15, markgeo15, markframe9, markjoin5, markdhjnav) and resolved for none.
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.

## What was staged and excluded

Staged from the study's `src/` folder: 25 files, 55,213 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `__pycache__/`: excluded dir (vcs/cache/replay clone)
- `.git/`: excluded dir (vcs/cache/replay clone)
- `dhj0valid_boundary.npz`: type not published (.npz), 242,775 bytes
- `primary_unresolved.npz`: type not published (.npz), 400 bytes
- `primary_enclosed.npz`: type not published (.npz), 7,594 bytes
- `.gitignore`: type not published (no ext), 18 bytes
- `dhj0valid_enclosed.npz`: type not published (.npz), 7,548 bytes
- `dhj0valid_unresolved.npz`: type not published (.npz), 400 bytes
- `primary_boundary.npz`: type not published (.npz), 243,154 bytes
- `tmp/replay/`: excluded dir (vcs/cache/replay clone)
- `tmp/coarse.so`: type not published (.so), 33,512 bytes
- `tmp/flags.npy`: type not published (.npy), 206,426,783 bytes

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

`replay.sh` was re-scrubbed on 2026-12-15. The first path scrub also removed the closing brace of a `${VAR:-path}` default, so the copy the referee saw failed `sh -n`; the local path is now `$LOCAL` and the script parses.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
