# Referee record: simstrip

**Referee verdict: PASS-WITH-NOTES**

- Question: What is between the paired display gaps?
- Headline: Each of three Go Phoenix pairs flanks a textured central strip; the centre resembles the same-line strip, not the outer windows.
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: `central.csv`, `confirm.txt`, `check.txt` agree with the table (C5 120.75/118.63/88.78; sd 5.06/4.83; levels 25; C7 77.59/76.96/134.17; C8 160.72/159.91/130.07). Not rerun: `blocks.npz` absent.
- Notes: The pairs were selected after seeing them (README says so). C5 has lower horizontal correlation than all ten controls (0.094 vs 0.146–0.648). C8's end-step anomaly reaches 10.61 levels, and the cyclic test gives 1,328 and 2,376 of 4,096. C7 has 41 zero samples in its corridor. "Cannot explain" is limited to a constant blank or repeated-row fill.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: central.csv C5 mean 120.75 / line median 118.63 / side 88.78. Detrended SD 5.06 / 4.83. 25 levels. independent.txt presence 0.992. All match.
- Rigor notes: Plan came before the texture numbers but after the pairs were seen, which is disclosed. A coding error (half-width) was fixed before reporting. Cyclic shifts are not treated as independent.
- Location relevance: NONE.
- Dropped threads: A validated channel mask across each pair. Still open.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)
- `blocks.npz`: type excluded (.npz, 3240895 B)
- `dense.csv`: over 500 KB (565053 B) sha256=c5640df0d7b18c2bb11cc3eeb14dcda449271d16e9bf9f9922606fa7c8a8aa54
- `tiles.npz`: type excluded (.npz, 8159182 B)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
