# Referee: dnbpulse

## Verdict: PASS-WITH-NOTES

Blind referee (clean-room Claude, saw only the staged files):

- **Question:** Do VIIRS lights normally show dark flanks?
- **Headline:** The Sumatra signal is unusually dark on both sides for a compact light.
- **Numbers rerun:** No. Matches `groups.csv`, `stagecheck.txt`, `cal.csv`, `power`: −14.58%, 885 of 45,829, 3 of 289, 31 of 2619, 12 of 857.
- **Notes:** The thresholds come from the target and are post hoc. The main cohort (median 293 counts) is not target-like (24 counts). Noise alone reproduces the deficit in 12 of 857 injections (1.4%), and 31 of 2619 calibrated peaks (1.2%) are as dark. "None with both sides" holds for raw counts only. The "17:06 row 169, +61 counts" example is not in outputs. The "+0.616 correlation" is labelled covariance. The plan is retrospective. 10 of 65 hashes are not readable. The s_4548 control uses CC BY-NC data, which matters for release.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: WEAKER.
- At the target's own brightness (+24 counts), injections with no side effect still give the deficit in 12/857 accepted and 92/4,096 unconditional (2.2%). Space-view weak peaks give 18/819. dnbside had already shown a scaled-down real light can reproduce the dark flanks. The bold headline leans on the bright-light comparison.

## Release check

Kept for publication, with a note. The s_4548 control's location comes from VIIRS Nightfire MYC25Q4 v1.0 (Zhizhin et al.), which is under CC BY-NC 4.0. None of the Nightfire data is in the staged files: the study cites the source and measures NASA VIIRS radiances at that place. Under RULES.md Amendment 2 the study is not held. The attribution in the README must stay.

## Excluded from staging

- folder .git (1): git history
- *.npz (4): cached arrays / raw grids
- *(none) (3): raw web snapshots / downloads
- *.bin (1): raw binary
- *.html (2): downloaded raw pages
- Source folder used: `src/` (the `fresh/` rerun clone and top-level logs were not staged).

Raw inputs are listed with hashes in the study's SHA256SUMS, so a later rerun can be checked.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
