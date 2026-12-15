# Referee report: markgeo15

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** Do the four frozen pairs of GP blanks share a repeated mask width/heading (~800 m separation, ~133 deg)?

**Headline.** The GP image contains a recurring separation and heading, but evidence for a single blank width or specific masking process is weak; the frozen broad test failed and the narrower follow-up is exploratory.

**Numbers rerun or checked.** Not rerunnable (3.3-G-pixel GP raster absent; SHA256SUMS 5/6 unreadable; components.csv and dyads.csv not shipped). OUTPUTS: 10 shipped CSV/JSON hash OK. Checked README table vs summary.csv/tight_nulls.csv/mapped.csv: narrow D 80-1000 13 pairs, 11 blocks, displaced mean 1.90 (adjusted p 0.01025), local-size 6.64 (p 0.745); broad 35 pairs/20 blocks; dyad offsets present. Match.

**Referee notes.** The first sentence ("recurring separation and heading") rests on a narrow window (750-850 m, 130-140 deg, 1044 windows) chosen after seeing the original centroids, so it is post hoc; the frozen test failed (README says so). Family correction cannot remove the adaptive window choice. Local-size permutation is not significant, i.e. the match is in the vector, not in size. 931/935 is perpendicular to the others. 'Blank' = zero value, and 22 of 36 GP regions have data in other rasters. Not evidence of sonar acquisition.

**Referee FATAL-list mentions (none falsify the claim):**

5. **markgeo15 / markgrid / markdhjnav / markdec14 (wording rather than numbers)**: each headline sentence is stronger than its own frozen test ("recurring separation", "broad region repeats", "plausible lead", 7.7 m offset), mitigated by hedges in the same README; a reader should take the caveats in the row, not the first sentence.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: summary.csv and tight_summary.csv are consistent with the README table (18/13/9 narrow pairs, 15/11/8 blocks). The four dyad distances 834.5/826.6/805.0/779.5 m appear in mapped.csv per the README.
- Ledger rigor notes: The frozen broad test (66fac55) **failed**. The narrow window (405d44b) was chosen after seeing the four pairs. The family correction over 150-1550 m x 0-175 deg partly addresses this (adjusted 0.00073 for D 240-1000), but the size screens are also adaptive. Recurrence is exploratory and the README says so.
- Location relevance: NONE. Most likely an acquisition or processing line-spacing artifact.
- Dropped threads: "Check track geometry with independent positions." Not done (needs line navigation, same block as markdhjnav).
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.
- Ledger: the frozen broad test failed; the positive narrow-window result is post hoc (disclosed).

## What was staged and excluded

Staged from the study's `src/` folder: 30 files, 106,449 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `.git/`: excluded dir (vcs/cache/replay clone)
- `dyads.csv`: over 500 KB, 1,146,505 bytes, SHA256 6ee03ec1a5b2b4090ce9a2e0b7436e59b5a8dac6332019c147c57bd135ae7962
- `components.csv`: over 500 KB, 1,183,954 bytes, SHA256 2f343913db62089133c482cdba145eb215db9c62562d24e76bf9e2488805f6d1
- `.gitignore`: type not published (no ext), 18 bytes
- `tmp/replay/`: excluded dir (vcs/cache/replay clone)
- `tmp/runs.so`: type not published (.so), 35,080 bytes
- `tmp/gp8.npy`: type not published (.npy), 31,234,688 bytes
- `tmp/union4.npy`: type not published (.npy), 156,224 bytes
- `tmp/union8.npy`: type not published (.npy), 95,680 bytes
- `tmp/gp4.npy`: type not published (.npy), 50,316,288 bytes
- `tmp/other4.npy`: type not published (.npy), 155,136 bytes

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

`replay.sh` was re-scrubbed on 2026-12-15. The first path scrub also removed the closing brace of a `${VAR:-path}` default, so the copy the referee saw failed `sh -n`; the local path is now `$LOCAL` and the script parses.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
