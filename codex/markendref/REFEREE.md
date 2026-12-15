# Referee report: markendref

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** Does a concentration of simulated glide endpoints (classes 2a/2b) reflect optimizer ancestry rather than observation constraint?

**Headline.** The highest-count 25 km neighbourhoods each descend from a single original Latin-hypercube row; equal-family weighting moves the 25 km peak 383-388 km (2a) / 143-145 km (2b); alternate glide directions leave scores unchanged. No probability meaning.

**Numbers rerun or checked.** Not rerunnable (audit.py needs results/viable_endpoints.npz and the upstream generator; lineage.csv not shipped). results.json read directly: n 2822/2907, roots 19/19, largest 771/1057, Kish 7.53/5.20, peaks 5/37/112/249/515 and 9/59/141/363/796, 25 km tie shifts 383.15-387.51 and 143.04-144.70 km, rotated shifts 204/251/340 and 113/143/208 km, outside-flag subsets 1603/1148 rows, 16/10 roots, 223/268 rows, shifts 260.3-264.4 and 135.2-141.7 km. All match README.

**Referee notes.** The 25 km peak is one root for 2a/2b-all, and two/three roots in the outside-flag subsets, so "one row per class" holds only for the all-rows case (README says so). At 50 km the 2a peak moves only 18 km, so the ancestry effect is scale-dependent (README notes). Claim concerns the generator, not the aircraft. "Fresh clone reproduced byte for byte" is the author's statement and could not be reproduced here.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: From lineage.csv: 2a has 2822 rows, 19 roots, largest family 771, Kish 7.528. 2b has 2907 rows, 19 roots, largest family 1057, Kish 5.203. Exact match to the README.
- Ledger rigor notes: FREEZE d1807b5 preceded coordinate inspection, per the log order. The replay matched 6 fields exactly on 5,729 rows. Equal-root weighting is labelled a stress test, not a correction.
- Location relevance: WIDENS. Glide heading rotations of ±90 deg keep identical scores and move endpoints 113-340 km. Upstream clusters carry no geographic probability.
- Dropped threads: A proposal-density-corrected sampler is needed (see markgrid).
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.

## What was staged and excluded

Staged from the study's `src/` folder: 8 files, 22,538 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `.git/`: excluded dir (vcs/cache/replay clone)
- `lineage.csv`: over 500 KB, 1,450,153 bytes, SHA256 a9f7273ea9749b92fb43231412a6c402af682f19d65303880a86e15db2d5b165
- `class2b_rec_glide.npz`: type not published (.npz), 283,193 bytes
- `.gitignore`: type not published (no ext), 42 bytes
- `class2a_full_glide.npz`: type not published (.npz), 252,372 bytes

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
