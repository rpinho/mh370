# Referee record: southmask

**Referee verdict: PASS-WITH-NOTES**

- Question: Does public imagery cover the southern timing arc?
- Headline: All 26 sampled points (37.55–37.80°S) have visible Deep Tow imagery. Original 5 m tiles show 101×101 cutouts with zero blank pixels.
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: `checks.csv` (26 rows, blank = 0, 10,201 px), `summary.csv` (core 14,352 / 14,222; control 33,672 / 33,263; 130 absent), `edges.csv` (1,567 blanks = 11 + 2 + 1,554; nearest 10.64 km) agree. The README says "27 original tiles" while `checks.csv` has 26 cutouts. I cannot confirm the 27. Not rerun: needs the sibling bundle and raw tile ranges.
- Notes: The result covers display imagery only. Stress combinations include physically inconsistent ones (the README says so). The README gives no probabilities. A visible AUV pixel at a Deep Tow cell centre does not cover the cell.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: summary.csv recomputed: core 14,222 of 14,352 combinations with imagery, control 33,263 of 33,672. edges.csv 11 + 2 + 1,554 = 1,567 blanks, all AUV-covered, nearest 10.64 km. Matches.
- Rigor notes: Plan came before results. It says plainly that imagery cannot establish inspection quality.
- Location relevance: NARROWS, slightly. That arc segment was imaged, so there is no large unmapped gap there.
- Dropped threads: Its "next test" (DT blanks against AUV) was done by southauv. Navigation, acceptance and shadow records remain open.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)
- `native.npz`: type excluded (.npz, 199243 B)
- `display.npz`: type excluded (.npz, 928891 B)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
