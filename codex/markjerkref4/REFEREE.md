# Referee report: markjerkref4

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** Over Case 04's final ten one-second heights, what terminal-acceleration jerk limit is needed for the aircraft to stay above 10 m after a one-second hold (exact vs +/-0.5 ft heights)?

**Headline.** The critical jerk lies between 2.96 and 2.97 m/s3 for exact heights and between 2.18 and 2.19 for rounded heights; extra samples beyond a third add little (about 8 % narrower velocity range for exact, <1 % rounded). Idealized vertical projection, no physical likelihood.

**Numbers rerun or checked.** Not rerunnable (../../markradio15/src/boeing.zip absent; rational.csv, the exact-witness file, not shipped). OUTPUTS: cert.csv, input.csv, mesh1/4/16.csv and witness files hash OK. cert.csv vs README table: all 14 rows match (e.g. J=3 exact 10.3795-10.4085, rounded 19.0537-19.0693; 2.96 -> 9.955-9.964, 2.97 -> 10.064-10.073; 2.18 -> 9.880-9.893, 2.19 -> 10.016-10.029). input.csv 484 ft = 147.5232 m, 691->484 ft = -63.0936 m/s checked by hand.

**Referee notes.** Bracketing is in cert.csv with 16-cell outer brackets, so '2.96-2.97' is a bracket on the best attainable minimum, not a measured jerk. The 10 m threshold, the 2.5 g load limit and the 1 s hold are model choices. The README says 'other trajectories satisfying the same samples fail at every listed limit', which confirms this is a best-case existence bound. Witness arithmetic (fractions) is documented but its file is not here, so the 'exact witness' claim could not be checked.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: (484-691) ft x 0.3048 = -63.0936 m/s, which matches. cert.csv brackets 2.96 to 9.955-9.964 m and 2.97 to 10.064-10.073 m (exact). Rounded: 2.18 to 9.880-9.893 m, 2.19 to 10.016-10.029 m. Matches.
- Ledger rigor notes: PLAN e621615 came 4 min before. Rational-arithmetic certificate for the 1 s brackets. Limited physical meaning, which it says.
- Location relevance: NONE
- Dropped threads: Same as markjerk15: no empirical jerk ceiling.
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.
- Ledger: inherits the 132 Hz threshold, which is sensitive to ephemeris precision (see markephem).

## What was staged and excluded

Staged from the study's `src/` folder: 17 files, 322,822 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `__pycache__/`: excluded dir (vcs/cache/replay clone)
- `.git/`: excluded dir (vcs/cache/replay clone)
- `rational.csv`: over 500 KB, 647,241 bytes, SHA256 2756b62b4121556456150890a98b89f6d850ca47d6eec0b046dd77ddb0948527
- `.gitignore`: type not published (no ext), 13 bytes

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

`replay.sh` was re-scrubbed on 2026-12-15. The first path scrub also removed the closing brace of a `${VAR:-path}` default, so the copy the referee saw failed `sh -n`; the local path is now `$LOCAL` and the script parses.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
