# Referee record: drift

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Can NOAA drifter history single out the northern survey gap (A/B/C) against the W and SE alternatives?
* Headline: No. Drifters show routes toward Réunion from several areas, and no stable site ranking survives the choices.
* Numbers rerun: Independent recompute of every assertion in verify.py, plus the retention, Réunion and WA counts, the overlaps and the counterexample times, all from summary.csv, passes.csv, overlap.csv and examples.csv. Everything matches.
* Referee notes: test.py, examples.py and verify.py cannot run because near.csv, the tracks*.csv files and observations.tar.xz are excluded. The "no 2014 position in the box between 7 Feb and 22 Apr" claim cannot be checked here. Statements about the CSIRO reports were not checked (no network). `deliver/` and `checked/` are identical copies.

## Referee detail

- **Claim vs files.** I reproduced every assertion in verify.py from the staged outputs:
  - All five west-after-30-days rows.
  - 212 IDs.
  - No overlap between the historical and later 50 km groups.
  - 1 seasonal undrogued later buoy at 50 km (300234063782860, which visits A and SE) and 8 at 125 km.
  - 522.25 and 495.75 days, and 164.01 km.

  Also reproduced: A/B share 50 of 51 IDs, A/W 29, A/SE 27; the controls (15/38 and 3/33 historical, 8/22 and 8/20 later); the 500-day retention of 23/51, 17/48 and 19/41; within 300 km of Réunion 1/0/1; the WA box 0/1/2. Both example buoys were undrogued and moving east at 30 days (passes.csv). 508 days from 8 March 2014 to 29 July 2015 is correct.
- **Caveats.**
  - "Show a route toward Réunion" rests on about 1 buoy per area within 500 days, and none reached Réunion.
  - The March 2014 data-gap statement and the 8 March nearest-buoy distances can be checked only against march_summary.csv. The raw near.csv is excluded.
  - Statements about CSIRO Part I and Part II content are outside what can be checked here.
  - Site samples share most IDs and are not independent (stated).
- **Rerun.** Not possible: the raw NOAA tables are excluded.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `__pycache__/`: excluded dir (vendored/cache/git/raw)  
- `collections-22476`: type excluded (noext) 3329 7769efcd1f4ea2cf2a966f93df077d4c00bd0e69bcfc1ce7959a7ab79821edf5
- `collections-22476-files`: type excluded (noext) 148 319cebfb6b5f17050786ba277864101ff5d69e51101c5f415cdecbfe9d386b45
- `collections-csiro:22476`: type excluded (noext) 3329 7769efcd1f4ea2cf2a966f93df077d4c00bd0e69bcfc1ce7959a7ab79821edf5
- `collections-csiro:22476-files`: type excluded (noext) 154 5eb0d747cbcc477472c30b16f8c2253e6fcf2e55881be9a4f752d7186198cdbb
- `landing.html`: type excluded (.html) 4293 f9e82d13ac1b5be680e1bdc1a4ac16a8330c5a494cd34054957290eff99f2e94
- `near.csv`: over 500 KB 11140507 3f7cc45ebc071fd801431020da67cd626a9bbb217292d85a236c7646d176d60f
- `observations.tar.xz`: type excluded (.xz) 7413416 cd3903457fb04c82802426d8daa40ecaf4b62c7f7451834265dd5ad0803c3626
- `preview.png`: type excluded (.png) 163317 b9792a6a3017fb6655f6bbd92b182ac60d67d1e35a1c42358f6b845509aaf334
- `tracks.png`: type excluded (.png) 235645 58826a0e52a7014e0bef995114bdec42fec105e23249e0991e5d318d362ff1c6
- `tracks0.csv`: over 500 KB 21954642 a7ff8a89be9096b9536dd5c520d9a2714b14b5b715342c7baaa1e781402de254
- `tracks160.csv`: over 500 KB 16071157 9cd1e2bf661f9cd49e84e5fb5867796cb04f121cac02eccda384c09c49459570
- `tracks80.csv`: over 500 KB 21935877 74a0add4aaccae4abaece7d96958ce5ccd95c39c2e6054edb7b112edbca5d09b
- `deliver/observations.tar.xz`: type excluded (.xz) 7413416 cd3903457fb04c82802426d8daa40ecaf4b62c7f7451834265dd5ad0803c3626
- `deliver/tracks.png`: type excluded (.png) 235645 58826a0e52a7014e0bef995114bdec42fec105e23249e0991e5d318d362ff1c6
- `checked/__pycache__/`: excluded dir (vendored/cache/git/raw)  
- `checked/near.csv`: over 500 KB 11140507 3f7cc45ebc071fd801431020da67cd626a9bbb217292d85a236c7646d176d60f
- `checked/observations.tar.xz`: type excluded (.xz) 7413416 cd3903457fb04c82802426d8daa40ecaf4b62c7f7451834265dd5ad0803c3626
- `checked/tracks.png`: type excluded (.png) 235645 58826a0e52a7014e0bef995114bdec42fec105e23249e0991e5d318d362ff1c6
- `checked/tracks0.csv`: over 500 KB 21954642 a7ff8a89be9096b9536dd5c520d9a2714b14b5b715342c7baaa1e781402de254
- `checked/tracks160.csv`: over 500 KB 16071157 9cd1e2bf661f9cd49e84e5fb5867796cb04f121cac02eccda384c09c49459570
- `checked/tracks80.csv`: over 500 KB 21935877 74a0add4aaccae4abaece7d96958ce5ccd95c39c2e6054edb7b112edbca5d09b

`SHA256SUMS`: 8 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
