# Referee record: flapdepth

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: At 15 m, does BRAN2023 or HYCOM better predict 12 held-out GDP drifters over 15 days from 8 March 2014?
* Headline: BRAN2023 beat HYCOM for all 12 buoys at day 15. Median errors were 97.5 vs 183.3 km.
* Numbers rerun: Independent recompute of summary.csv: medians, wins, beats-stationary counts, leave-one-out range, the sign-flip count of 64/4096, the reset results, the stress.csv day-14/day-15/mean/shift wins and the surface.csv medians and wins. Everything matches.
* Referee notes: The scripts cannot run because acquire.py needs the excluded `hycom_axes` at import. The 12 buoys form only 4–8 spatial clusters. HYCOM is no better than a stationary point at day 15. The result does not carry over to undrogued (surface) buoys (2/6 and 3/6). The buoys are far from the site. The "previous" pair agrees with alternate's buoy table.

## Referee detail

- **Claim vs files.** My recompute from bran.csv, hycom.csv, bran6.csv, hycom6.csv, stress.csv and surface.csv reproduces:
  - Day 15: 12/12 wins, medians 97.509, 183.304 and 181.600 km, median advantage 79.864 km, leave-one-out 77.59–82.14 km, margins 10.90–266.54 km.
  - Stationary beats BRAN 2 times and HYCOM 6 times.
  - Day 10 8/12, day 3 7/12. Reset: 10/12, median 0.409 km.
  - Sign-flip extreme count 64/4096.
  - Day 14 12, endpoint−1 fix 12, daily mean 11, half-day shifts 11 and 12. regions.csv shows 8→4 groups, all favoring BRAN.
  - Surface: lost-drogue BRAN wins 2/6, 3/6 and 2/6, with medians at 1.2% of 165.26 vs 124.48 km.
- **Caveats.**
  - This is a test of 15 m drogued drifters, not floating debris (stated).
  - The effective sample size is the number of clusters (4–8), not 12.
  - HYCOM's median is no better than standing still at day 15. Part of the "BRAN wins" result is HYCOM doing badly.
  - The BRAN predictions existed before; only HYCOM was held back (stated).
  - Possible shared assimilation.
- **Rerun.** Not possible: `hycom_axes` is excluded and is read at import by acquire.py, and the BRAN .dods and HYCOM tiles are missing.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `hycom_axes`: type excluded (noext) 171896 c6649e62629a74a65811a89352064e14bef4aed1e060ed21bc81ad287b0b6477

`SHA256SUMS`: 1 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
