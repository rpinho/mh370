# Referee report: markflowpath

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** Do glide onset time and assumed historical detection probability change which 10x10 nm square leads in a weighted-path model?

**Headline.** Yes: the observations cannot select a 10x10 nm square. Original leader ranks 86 (45 s) -> 18 (60 s) -> 2 (75 s) -> 1 (80 s) -> 3 (90 s); a 0.90989 multiplier on detection moves the leader 468 km.

**Numbers rerun or checked.** Not rerunnable (INPUTS 26/26 absent; paired.log, run.log, test.log, 45_75.npy not shipped). OUTPUTS: 6 CSVs hash OK. Checked paired.csv vs README table (ranks 52/88/151 -> 86 etc., 2.17/3.33/4.71/5.21/6.15 %, median FL 282.98/259.13/235.43/227.54/211.88 = 28,298...21,188 ft, 6.4 % and 83.7 % in band) and switch.csv (0.90989, 0.91665, 0.90226, 0.90781; 468.1 km; recent crossover 0, 1.03 % mass). All match.

**Referee notes.** "Old leader ranks 14th (45-75 s) and sixth (45-90 s)" is not in any shipped CSV. The 5-s sweep and crossovers were added after seeing 45 s and 75 s, and README says that. All weights (glide share 25 %, onset range, drag envelope S=427.8 m2, mass 174,369 kg) are assumptions, and the study is a sensitivity analysis, not an estimate. "Choosing 80 s because it recovers the original leader would be circular" is the right caution and the study states it.

**Referee FATAL-list mentions (none falsify the claim):**

3. **markflowpath**: "old leader ranks 14th (45-75 s) and sixth (45-90 s)" is not in any shipped CSV.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: paired.csv: 45 s rank 86 and fraction_in_FL 0.064, 75 s rank 2 and 0.837, 80 s rank 1. switch.csv 45_75 all: crossover 0.90989, rival 468.11 km away at 34.659S 93.433E. Top square mass 0.01034, i.e. 1.03%. All match.
- Ledger rigor notes: PLAN 4ffb92a came before the main analysis. The 5 s sweep and crossovers were added after seeing 45/75, which it discloses. It avoids the circular "pick 80 s" choice. Force envelopes are exploratory.
- Location relevance: WIDENS. The leader flips between about 32.5S 97.8E and about 34.7S 93.4E under a 9% detection change.
- Dropped threads: "Actual historical mission coverage at the competing blocks" and "independent constraints on the transition". Coverage was partly attempted (markrivals, marknewcoverage, markearlymaps) with no authenticated records. Transition constraints were not done.
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.

## What was staged and excluded

Staged from the study's `src/` folder: 16 files, 58,216 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `.git/`: excluded dir (vcs/cache/replay clone)
- `paired.log`: type not published (.log), 6,068 bytes
- `45_90.npy`: type not published (.npy), 378,528 bytes
- `run.log`: type not published (.log), 4,466 bytes
- `test.log`: type not published (.log), 868 bytes
- `45_75.npy`: type not published (.npy), 378,528 bytes

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
