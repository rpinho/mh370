# Referee report: markgrid

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** Is the original grid's leading 10x10 nm square (near 32.64 S, 97.35 E) stable under fresh optimizer runs, and is its 66.69 % glide share robust?

**Headline.** The broad region repeats (about 26-30 % of mass inside 100 km vs 31.8 % originally) but individual squares do not: four fresh runs give four different leaders 38-227 km away, old leader ranked 5-36; 75.98 % / 66.69 % / 14.43 % reproduced.

**Numbers rerun or checked.** Not rerunnable (INPUTS 9/11 absent; 11 of 21 OUTPUTS missing; raw/ not usable here). Of the shipped tables restarts.csv, broad.csv, origins.csv, families.csv, comparison.csv: README table matches restarts.csv exactly (distance 152/38/227/174 km, rank 17/36/5/34, original-ten 5.81/7.73/8.19/4.90 %, baseline 0.75977/0.66690/0.14434, TV 0.00627, 'new_mean' rank 2, joint 90.03 %); 100 km circle mass 0.318 vs 0.260-0.295 matches broad.csv.

**Referee notes.** 'The broad region repeats' is graded without a null: README gives the 31,400 km2 circle area but no baseline mass for a random circle of that size (by my rough count of 47,300 2x2 nm cells ~650,000 km2 the circle is ~5 % of the grid, so 26-30 % looks like real enrichment, but this is not computed in the study). The 100 km test was added after seeing leaders move. All restarts share the same generator, mask and 75/25 mix, so spread is numerical sensitivity, not an uncertainty interval. Dominance of root 135624 (87.94 % of first-square weight) is read from families.csv. Rerun was not possible.

**Referee FATAL-list mentions (none falsify the claim):**

5. **markgeo15 / markgrid / markdhjnav / markdec14 (wording rather than numbers)**: each headline sentence is stronger than its own frozen test ("recurring separation", "broad region repeats", "plausible lead", 7.7 m offset), mitigated by hedges in the same README; a reader should take the caveats in the row, not the first sentence.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: restarts.csv rep1-4 delta_km 152.25/38.32/227.15/174.00, original_ten 0.0581/0.0773/0.0819/0.0490, and the baseline is reproduced (TV 0.00627). comparison.csv glide0.14 vs 0.15 brackets the 14.27% break-even. Matches.
- Ledger rigor notes: PLAN 7f25280 is minimal and unblinded, which is stated. ADD.md and SEEDS.md were frozen before reruns. The 100 km test was added after seeing the peak moves, which it discloses.
- Location relevance: WIDENS. The leading square near 32.64S 97.35E is not stable. Only the broad ~100 km region survives, and under fixed model assumptions.
- Dropped threads: "Fresh trajectory calculation with explicit sampling weights and a likelihood for the terminal frequency sequence." markproposal plus markflowpath partly do this (importance sample, last pair excluded). A terminal-BFO likelihood was not done. "Authenticated underwater navigation records" were not obtained.
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.

## What was staged and excluded

Staged from the study's `src/` folder: 34 files, 377,616 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `.git/`: excluded dir (vcs/cache/replay clone)
- `class2b_rec_glide.npz`: type not published (.npz), 283,193 bytes
- `angles.npy`: type not published (.npy), 16,682,976 bytes
- `class2a_full_glide.npz`: type not published (.npz), 252,372 bytes
- `seeds/0_0.log`: type not published (.log), 229 bytes
- `seeds/s1_1.npz`: type not published (.npz), 344,706 bytes
- `seeds/s1_0.npz`: type not published (.npz), 321,858 bytes
- `seeds/0_1.log`: type not published (.log), 220 bytes
- `seeds/2_1.log`: type not published (.log), 220 bytes
- `seeds/s3_0.npz`: type not published (.npz), 322,530 bytes
- `seeds/s3_1.npz`: type not published (.npz), 350,106 bytes
- `seeds/2_0.log`: type not published (.log), 229 bytes
- `seeds/4_1.log`: type not published (.log), 220 bytes
- `seeds/4_0.log`: type not published (.log), 229 bytes
- `seeds/s2_0.npz`: type not published (.npz), 323,986 bytes
- `seeds/3_1.log`: type not published (.log), 220 bytes
- `seeds/3_0.log`: type not published (.log), 229 bytes
- `seeds/s2_1.npz`: type not published (.npz), 350,946 bytes
- `seeds/s0_1.npz`: type not published (.npz), 350,826 bytes
- `seeds/1_0.log`: type not published (.log), 229 bytes
- `seeds/1_1.log`: type not published (.log), 220 bytes
- `seeds/s0_0.npz`: type not published (.npz), 318,050 bytes
- `seeds/s4_0.npz`: type not published (.npz), 319,282 bytes
- `seeds/s4_1.npz`: type not published (.npz), 343,386 bytes
- `raw/viable_endpoints.npz`: type not published (.npz), 668,214 bytes
- `raw/master_grid_2x2nm.npz`: type not published (.npz), 846,495 bytes

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Codex's internal embargo note was reworded on 2026-12-15 to "no social-media posts about MH370 until the owner's go-ahead" (JSON key `social_embargo` renamed `embargo`); `STAGING_CHANGES.tsv` lists the files with both hashes.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
