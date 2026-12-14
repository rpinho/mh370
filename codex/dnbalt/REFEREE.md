# Referee: dnbalt

## Verdict: PASS-WITH-NOTES

Blind referee (clean-room Claude, saw only the staged files):

- **Question:** Do the bright pair and its dark sides survive in raw counts and under another calibration?
- **Headline:** Two positive samples and both dark sides survive. No NOAA 7 Mar SDR was recovered.
- **Numbers rerun:** No. Matches `regression.txt`, `checks.txt`, `compare.txt`, `scores.csv`: 357/383/354 and 358/368/361 counts, ratio 0.375, held-out error 1.79e-7, April transfer numbers.
- **Notes:** "Both dark sides" means the upper-row flanks only. The lower-row right flank is positive (+2 counts). The raw flank score (−1.18) is modest and quantisation-sensitive. The exact-fit held-out result holds by construction (L1B is affine in the L1A counts). The 0.95 correlation check failed (0.930) and passed only after a fixed-channel correction. `PLAN.md` was written after the data were seen. "130 objects / 19 archives" and the timing figures are not in staged outputs. 19 of 71 listed files are missing.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS-WEAK.
- The effect is tiny: flank mean -3.5 counts against a 2.97-count robust scale. 'Both flanks negative' occurs in 10/355 raw and 13/355 C2 peers, and the rank depends on normalisation (0-6 of 355). Open thread: order the 7 Mar 2014 reprocessed SVDNB granule (orbit 12221) from NOAA CLASS. This needs Ricardo (account and terms).

## Excluded from staging

- folder .git (1): git history
- *.xml (16): downloaded raw metadata
- *.html (14): downloaded raw pages
- *.npz (4): cached arrays / raw grids
- *(none) (2): raw web snapshots / downloads
- `VIIRScoll.json` (1.58 MB, over 500 KB). SHA256 `0a245929b3f1cbd023799df8384d2188dfb1f9f6a9efb23620fe374fde971bcc`
- `VNPcoll.json` (0.92 MB, over 500 KB). SHA256 `c1d63e707cdb7d7ac4a6181b972363106a44fcfa10d0a8f4c9e525eafe71fa8c`
- Source folder used: `src/` (the `fresh/` rerun clone and top-level logs were not staged).

Raw inputs are listed with hashes in the study's SHA256SUMS, so a later rerun can be checked.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
