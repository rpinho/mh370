# Referee report: markdriftscale

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** Can a late (day-510) drifter endpoint scored by empirical transition model A tell apart two starts 125 km apart along the seventh arc?

**Headline.** No: true start scored 46.15 % (52 of 196 undrogued buoys; resampled interval 36.22-54.85 %); predeclared criterion failed. Also 38.0 % of 125 km pairs share a 2 deg grid cell.

**Numbers rerun or checked.** Not rerunnable (INPUTS: 5 sibling caches absent; traces.csv absent, so performance.csv cannot be recomputed). OUTPUTS: 8 shipped CSVs hash OK; 6 listed logs/traces missing. Checked performance.csv/placebo.csv/actual.csv vs README: 46.15 %, interval 0.3622-0.5485, mean log margin -0.00127, 3 win-both / 6 lose-both / 9 split / 34 tie, missing-endpoint bounds 12.24-85.71 %, table rows for 30/90/180/360/510 d incl. shuffled means. All match.

**Referee notes.** A null-ish result on 52 buoys: interval spans 50 %, so "not reliably distinguish" is the right strength; it does not show the starts are indistinguishable by any model (README separates grid-cell tie from ocean physics). 144/196 buoys have no endpoint at day 510 (survivorship). Day-30/90 125 km secondary signal is explicitly not persistent. The two-actual-starts follow-up has only 6 disjoint pairs, none within 30 days, and is labelled uninformative. The grid-share counts (764/2009) were not independently recomputed.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: performance.csv base/510/125/all: choice 0.4615, low 0.3622, high 0.5485, 52 endpoints. Recomputed (31+34/2)/104 = 46.15% and 764/2009 = 38.03% shared 2-degree cells.
- Ledger rigor notes: Best-designed in the batch. Held-ID folds, PLAN 74799e2, FOLLOWUP shuffle frozen before scores, PAIRS.md frozen after. Missing-endpoint bounds 12.24-85.71% are disclosed.
- Location relevance: WIDENS. Drift evidence at this grid cannot separate arc positions about 125 km apart, so it cannot narrow the location at that scale.
- Dropped threads: A concurrent-release drifter experiment and a subcell-start drift model, both proposed and not done. A dated, geolocated early debris observation test was also not done.
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.

## What was staged and excluded

Staged from the study's `src/` folder: 23 files, 244,547 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `.git/`: excluded dir (vcs/cache/replay clone)
- `.replay/`: excluded dir (vcs/cache/replay clone)
- `validate.log`: type not published (.log), 229 bytes
- `audit.log`: type not published (.log), 671 bytes
- `cohort.log`: type not published (.log), 614 bytes
- `.gitignore`: type not published (no ext), 14 bytes
- `fit.log`: type not published (.log), 887 bytes
- `placebo.log`: type not published (.log), 46 bytes
- `traces.csv`: over 500 KB, 1,201,222 bytes, SHA256 912796f860433372aaebe27c6ddffa8d6fbd0995030c28f25e586a78448144d1
- `tmp/train.npz`: type not published (.npz), 26,365,573 bytes
- `tmp/cohort.npz`: type not published (.npz), 38,154 bytes

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
