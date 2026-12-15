# Referee record: edgepair

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Are four survey "leads" really two pairs, and how stable are they?
* Headline: Holds of 93–98 s give contacts with no Phase 1 or Phase 2 data within 1 km; 90/100 s do not
* Numbers rerun: Backscatter flags recomputed for all 324 rows (0 mismatches); whole result.txt summary recomputed from cells.csv: identical
* Referee notes: depth.npz and ../warmturn absent: depth flags and the 4-anchor check not reproducible

## Referee detail

- **Can't run:** depth.npz not staged. jobs.py needs `../warmturn` and `../hotwater`; test.py needs depth.npz and `../warmturn/mapped.csv`.
- **Rerun:** the backscatter part of test.py on back.npz. The `back` and `back1km` flags match cells.csv for all 324 rows.
- **Recomputed from cells.csv,** identical to result.txt:
  - 90 s: 84 / 10 / 0 / 28 / 16. 100 s: 75 / 3 / 0 / 26 / 13.
  - All-empty holds 93–98 s for both states.
  - Pair separations 294.803 / 304.955 m; 1-s moves 1,498.6–1,543.3 m.
- **Caveats:**
  - Depth flags and the four anchor assertions cannot be reproduced.
  - The pairs are one template under two speed models, not independent leads.
  - The 93–98 s window was searched on a 1-s grid for only two chosen states.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `depth.npz`: array over limit 3454 af9a9da294318eb7ae82d4eaefbd4ad22787a6c3da9a2ec300880c685cdc905e

`SHA256SUMS`: 1 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
