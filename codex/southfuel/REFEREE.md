# Referee record: southfuel

**Referee verdict: PASS-WITH-NOTES**

- Question: Can the 37.75°S crossing meet the fuel budget?
- Headline: Every tested route is short of the assumed 00:17:29 power loss, even with 3% lower burn. A 6% reduction lets seven of eight routes reach it.
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: `scores.csv` / `alternative.csv` reproduce every table entry (shortfalls 1,671–2,116 / 553–984 / 1,879–2,333 kg smooth; 1,762–2,368 / 606–1,190 / 1,979–2,588 kg local). At 6% reduction I count **8 of 8** (smooth fit) and 7 of 8 (local) routes ≥0 at 19049 s, so "seven of eight in both calculations" understates the smooth fit by one. Not rerun: needs `MH_ROOT` sibling bundle.
- Notes: The 6% case was added after the planned 3% test to expose a counterexample (stated). The two methods share one Boeing table, so agreement is not independent. The earlier cut-off truncates cruise without a descent.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: scores.csv/alternative.csv (2 s step, end 19049.416): smooth 1670.8–2115.6 kg, local 1762.4–2367.7 kg, −3% 553.0–983.8 / 606.4–1190.3 kg. −6% reach: local 7/8, smooth 8/8, so 7 in both. Matches.
- Rigor notes: Freeze commit came first. 6% is labelled post hoc. The two methods share one Boeing table, which is admitted.
- Location relevance: NARROWS, weakly. Under these fuel models the lightcall/37.75°S route needs about a 5–7% fuel or burn correction. That disfavours this route without excluding it.
- Dropped threads: Unpowered final motion and altitude changes were not computed. Pointed to pressureheight (outside this batch).

Ledger reads "seven of eight in both calculations" as satisfied (local 7/8, smooth 8/8); the referee reads it as understating the smooth fit (8/8). Both views kept.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
