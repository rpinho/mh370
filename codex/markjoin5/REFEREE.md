# Referee report: markjoin5

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** Do five image openings (1119, 1120, 1136, 1302, 1005) overlap earlier survey records (31,513 indexed features, 23 anchors)?

**Headline.** No new opening passes both checks: only 1302 is enclosed under both DHJ-zero conventions, and its witness is 0.91 m from an earlier native_1 point, 372.35 m inside a Deep Tow ring; the other disks have no overlap with indexed features, nearest anchors 102.20/102.35/110.38/48.58 km, but depend on the zero convention.

**Numbers rerun or checked.** Not rerunnable (INPUTS 9/9 absent; run.log not shipped). OUTPUTS: near.csv, disk.csv, second.csv, context_check.csv hash OK. Read: disk.csv (1119/1120/1136/1005 'no overlap'; 1302 full, signed 372.3497 m), second.csv (nearest 102200.02, 102353.99, 110379.06, 48580.08 m; 1302 0.91 m with 12 keys within 2 km), context_check.csv (all in swath row 3 box, context-model nearest 35.2 km...). Match README.

**Referee notes.** 'No overlap' means no overlap with an index that README says omits product edges, so it cannot establish unsearched ground (README states so). 1119 and 1120 coordinates are the same A/C points as in markdhjnav (91.69855 E, 36.57203 S and 91.70403 E, 36.57761 S), so the two studies are not independent; markdhjnav reports surface chords near them. The 1005 'point' is an illustrative center, not a unique location. Distance to a drawn ring is not a distance to sampled imagery.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: disk.csv: 1302 full in sss_deeptow-4051.27157 at 372.35 m inside. 1119/1120/1136/1005 no overlap. near.csv 1119 nearest 102,200 m and 1120 102,354 m, matching 102.20/102.35 km.
- Ledger rigor notes: PLAN 54e780d came 2 min before. Two implementations, the same GEOS. It says absence from the index does not mean unsearched.
- Location relevance: NONE
- Dropped threads: Original DHJ line masks and ping-level nav across 1119/1120. Not obtained (same block as markdhjnav).
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.

## What was staged and excluded

Staged from the study's `src/` folder: 10 files, 12,178 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `.git/`: excluded dir (vcs/cache/replay clone)
- `run.log`: type not published (.log), 226 bytes

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
