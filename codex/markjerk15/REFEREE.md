# Referee report: markjerk15

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** Can a smooth (continuous-jerk) altitude curve through every published height in the window still satisfy the 132 Hz scalar condition at each anchor, and what does it cost in jerk?

**Headline.** Yes, but at much higher peak jerk: at 671 with vertical acceleration <= 6 m/s2 peak jerk rises from ~1.68 to ~19.12 m/s3 (literal heights) or ~0.27 to ~5.72 m/s3 (if integer feet are nearest-rounded). No claim that either limit is representative of aircraft motion.

**Numbers rerun or checked.** Not rerunnable (boeing.zip absent; model.py reads it). INPUTS: centers.csv, clock.csv, model.py, controls.py OK; OUTPUTS: bounds.csv, smooth.csv OK, curves.csv and smooth_curves.csv not shipped. Checked both README tables against bounds.csv (64 Hz grid) and smooth.csv: baseline 1.676/0.2674; 671 min J with A<=6 19.11-19.13 (exact) and 5.722 (half-foot); 674 19.31-19.33 / 5.81; 1357 25.31-25.35 / 8.51; A<=5 'infeasible_grid' for all four exact-height cases and 1357 half-foot while minimum-A lower bounds 5.14-5.34 exceed 5; 671 half-foot at A<=5 40.55-40.86; C3 peak J 19.199/19.393/25.549/13.433 and 5.905/5.996/8.732/2.983; snap 117.03/118.77/176.96/69.16. All match.

**Referee notes.** Existence test in a one-dimensional vertical model; horizontal motion, yaw, timing and the oscillator allowance are fixed or assumed (the 46 Hz residual allowance and 6 Hz first-only cap are inherited). The cap values (5, 6, 8 m/s2) are illustrative. Table says 19.11-19.14 where the 64 Hz grid file gives 19.1125-19.1343; trivial. Continuous jerk with 1,229 m/s4 snap is not physically plausible by itself (README says so). The brackets 'lower/upper' are numerical LP duals and were not independently re-solved here.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: smooth.csv: 671 exact peak jerk 19.199 with envelope 5.9999 and full drop 132.0020. Baseline 1.677. bounds.csv 671 A-only min 5.2495. Matches the table.
- Ledger rigor notes: PLAN a207dae, then LP and duals. Lower bounds come from an integrated dual kernel (floating, not symbolic). Caps are illustrative, which it says.
- Location relevance: NONE
- Dropped threads: No justified physical jerk or acceleration ceiling exists. Never sourced.
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.
- Ledger: inherits the 132 Hz threshold, which is sensitive to ephemeris precision (see markephem).

## What was staged and excluded

Staged from the study's `src/` folder: 17 files, 68,646 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `__pycache__/`: excluded dir (vcs/cache/replay clone)
- `.git/`: excluded dir (vcs/cache/replay clone)
- `smooth_curves.csv`: over 500 KB, 886,967 bytes, SHA256 d0542ddae5f3b822a2ff468ae5250eebbf33fedab7a0449eb25cf08b54ad5533
- `boeing.zip`: type not published (.zip), 281,237 bytes
- `.gitignore`: type not published (no ext), 18 bytes
- `curves.csv`: over 500 KB, 812,227 bytes, SHA256 5c05c7486452a8d0cdda04db83f03ebfea1df69b4d43377a1e8232c44093f5a8

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

`replay.sh` was re-scrubbed on 2026-12-15. The first path scrub also removed the closing brace of a `${VAR:-path}` default, so the copy the referee saw failed `sh -n`; the local path is now `$LOCAL` and the script parses.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
