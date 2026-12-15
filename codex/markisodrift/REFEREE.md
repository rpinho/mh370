# Referee report: markisodrift

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** Does the temperature history in a shell isotope record (49 USF dated entries, Feb 25 - Jul 28 2015) separate a southern from a northern drift region?

**Headline.** No robust discrimination: late-approach median RMS 2.1621 C (south, 172 complete of 609) vs 2.1420 C (north, 103 of 375), centred 1.1053 vs 1.0911 C; only 16 / 8 launches within 100 km on the last day; raw contrast changes sign at 10 deg extra motion.

**Numbers rerun or checked.** Not rerunnable (INPUTS 53/53 absent: tracks.npz, NOAA SST cache, USF CSV). summary.csv hash matches OUTPUTS. Read summary.csv (scale 1, late, native): left20 south 609/185/172, rms 2.1621, centred 1.1053; north 375/110/103, 2.142, 1.0911; final left20 south 16, north 8; left10 north 2.078 vs south 1.9898 (sign flip vs left20). All match README.

**Referee notes.** Differences of 0.02 C raw / 0.014 C centred between regions are far below the ~1 C residual scatter and below any plausible SST product error, so the statement 'no robust discrimination' is the only supportable reading, and the README says that. 172 and 103 are the 'complete' counts, the other tracks lack a sample (dry/terminated), which is selection. The preference over reversal may be plain seasonality (README says). Isotope temperatures depend on a modeled chronology. summary.csv also holds a scale-0.75 and other sensitivity blocks not discussed in the README.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: summary.csv scale 1, native, left20: south 609/185/172 rms 2.1621 centred 1.1053, north 375/110/103 rms 2.142 centred 1.0911. Matches.
- Ledger rigor notes: PLAN efef178 came 1 min before. It reproduced 72 track hashes. Censoring and the modelled chronology are disclosed. The null result is honestly worded.
- Location relevance: NONE
- Dropped threads: Matched drifters with in situ temperatures plus a stranding model. Not done.
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.

## What was staged and excluded

Staged from the study's `src/` folder: 8 files, 18,510 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `.git/`: excluded dir (vcs/cache/replay clone)

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
