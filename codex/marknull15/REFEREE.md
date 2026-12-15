# Referee record: marknull15

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Is the 132 Hz necessary BFO difference for case 4 robust to coordinate transport and derivative choices?
- Headline: The gap survives all coordinate choices (spread ≤ 0.0119 Hz; best 128.4–129.1 Hz vs 132). It need not survive vertical-derivative uncertainty: sub-half-foot height changes on 8 rows reverse it at three anchors.
- Numbers rerun / recomputed: Not rerunnable (`boeing.zip`, `extract.pdf` absent). Recomputed from `comparison.csv` and `witnesses.csv`: all table values (S1 128.394 / 128.373 / 127.770 / 129.102; PCHIP 129.145 / 129.123 / 128.517 / 129.858); max spread 0.011888; witness ranges 132.086–132.234, 132.063–132.212, 131.444–131.592, 132.836–132.970; S1 ≤ 131.124.
- Referee notes: The 132 Hz threshold rests on an assumed 0–6 Hz extra first-burst term and a ±46 Hz error budget. At anchor 1357 the integer-rounded witness does not cross 132 (only the smooth example does); the README is accurate on this. The witnesses are adversarial, with no evidence they are physical. The smooth example needs up to 4.26 m/s² and is stated as not shown to be attainable. The conclusion is two-sided, hence honest.

## Referee FATAL-list items and release flags

- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: comparison.csv spreads 0.0113–0.0119 Hz. 671 PCHIP linear mirror 129.145 Hz (README 129.145). Gap 132 − 129.858 = 2.142 at nominal.
- Ledger rigor notes: Freeze 848c8ea. Adversarial witnesses are explicit and labeled as such.
- Location relevance (ledger): NONE.
- Dropped threads: Followed by markheight15, which agrees: rounding admits both sites.


## Excluded from this staged copy

- Directories: `__pycache__/`, `.git/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: .pdf (1), (noext) (3), .zip (1) (raw or cached data, images, PDFs, logs, raw web responses).
- Notable excluded data files (SHA256, size in bytes):
  - `extract.pdf` bc6cecd6c822dd3b9b514e3b264d8d345dba9475d00f4ce019bcacca9cb8edf7 (168,294)
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
