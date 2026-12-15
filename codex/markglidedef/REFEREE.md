# Referee report: markglidedef

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** What does the grid's fixed 25 % glide (branch B) share actually measure, and does the 66.69 % B posterior imply the probability someone flew the aircraft?

**Headline.** No: the 25 % is a frozen scenario weight with no calibration found in the generator, models or ATSB reports; 66.69 % is what the imposed weights become after failed searches, not P(piloted).

**Numbers rerun or checked.** audit.py (stdlib) fails at start: raw/master_grid_2x2nm.npz and raw/viable_endpoints.npz are not shipped (SHA256SUMS 13/15 OK, 2 missing). Recomputed by hand from the rounded rates in README/result.json: a=0.1067, b=0.6409 -> miss ratio 6.007, B share 40.03 % at q=10 % and 66.69 % at q=25 %, majority threshold q=a/(a+b)=14.27 %; duplicating the full-glide class moves its share 48.19 % -> 65.04 % (2x/(1+x)). All match result.json.

**Referee notes.** A methods/provenance review, the claims are mostly 'I found no ...' statements about code lines in evidence/ (copied upstream files, so I did not re-verify line numbers). The sensitivity uses rounded detection rates, so the 14.27 % threshold is approximate (README says so). The statement that the engine imposes 75/25 on normalized grids was checked only through the documented engine lines. Does not show the 25 % is wrong, only that it is unsupported.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: Recomputed qb/((1-q)a+qb) with a = 0.1067 and b = 0.6409: q = 0.25 gives 0.6669, q = 0.10 gives 0.4003, break-even 0.1427. All match result.json.
- Ledger rigor notes: **No PLAN.** It is a methods audit (single commit 181d5f5) citing file:line evidence copies. The audit.py replay checks hashes and 5000 synthetic cases. Claims are scoped properly.
- Location relevance: WIDENS. The model's glide-branch dominance after missed detection is prior-driven.
- Dropped threads: Physical calibration of the glide share. Unresolved anywhere. marktails shows the RAT tails are underweighted by the Gaussian (0.326% vs 104/450).
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.
- Ledger: no PLAN; a methods audit in a single commit.

## What was staged and excluded

Staged from the study's `src/` folder: 17 files, 187,191 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `.git/`: excluded dir (vcs/cache/replay clone)
- `raw/viable_endpoints.npz`: type not published (.npz), 668,214 bytes
- `raw/master_grid_2x2nm.npz`: type not published (.npz), 846,495 bytes

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Codex's internal embargo note was reworded on 2026-12-15 to "no social-media posts about MH370 until the owner's go-ahead" (JSON key `social_embargo` renamed `embargo`); `STAGING_CHANGES.tsv` lists the files with both hashes.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
