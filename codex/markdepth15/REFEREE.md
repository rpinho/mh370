# Referee report: markdepth15

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** Is terrain at the 15 frozen disk centres steep or shadowing, esp. 1357 and the 671/674 pair?

**Headline.** Component 1357 sits on steep relief (50 cells within 500 m span 741 m, plane 40.03 deg); 671 and 674 do not share a robust modeled shadow.

**Numbers rerun or checked.** terrain.py/stress.py not rerunnable (rasters ../../records/grid.tif etc. absent). outputs.sha256 for the 6 shipped CSVs: all OK. Spot-checked README vs CSV: 1357 native 741.17 m / 40.03 (36.77-41.42) deg, stress 39.203 deg tail 0.0037, disk span 165.17 m, 6 cells; 671/674 sep 792.48 m, critical 25.47/0.0, 2/15 at 20 m, 1/15 at 40 m; backscatter tails 99.0/16.2/64.5 %; all match.

**Referee notes.** Source SHA256SUMS 12/15 entries unreadable, so the CSVs are internally consistent but not regenerated here. Slope is from a ~125 m grid; README itself says no instrument-path or shadow cause follows. 0.37 % is an unadjusted, overlapping local exceedance, not a significance test.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: sites.csv 1357: disk_n 6, disk span 165.17 m, h1km 631.37. midpoint.csv 671/674: separation 792.48 m, critical 25.47/0.0 m, both-obstructed 2/15 at 20 m and 1/15 at 40 m. All match the README.
- Ledger rigor notes: PLAN f79360a came 5 min before results. Controls: 4096 annulus centres and synthetic planes/ridges with 0 disagreements. Local tails are unadjusted, which it admits. The 150 m grid is coarse.
- Location relevance: NONE
- Dropped threads: The finer "Optimal" bathymetry (NCI links 404) and an independent second depth survey were never obtained. The actual sensor path is unknown.
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.

## What was staged and excluded

Staged from the study's `src/` folder: 19 files, 325,046 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `__pycache__/`: excluded dir (vcs/cache/replay clone)
- `.git/`: excluded dir (vcs/cache/replay clone)
- `.gitignore`: type not published (no ext), 13 bytes
- `research/dapds00.nci.org.au_optimal_bathymetry.html`: type not published (.html), 39 bytes
- `research/start`: type not published (no ext), 2,048 bytes
- `research/dapds00.nci.org.au_cleaned_point_clouds.html`: type not published (.html), 39 bytes
- `research/optimal.xml`: type not published (.xml), 45,352 bytes
- `research/info`: type not published (no ext), 585 bytes
- `research/thredds.nci.org.au_optimal_bathymetry.html`: type not published (.html), 39 bytes
- `research/thredds.nci.org.au_cleaned_point_clouds.html`: type not published (.html), 39 bytes

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

`verify.sh` was re-scrubbed on 2026-12-15. The first path scrub also removed the closing brace of a `${VAR:-path}` default, so the copy the referee saw failed `sh -n`; the local path is now `$LOCAL` and the script parses.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
