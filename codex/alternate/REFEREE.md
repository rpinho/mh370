# Referee record: alternate

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Does the 754 m HYCOM drift match from FD0078 to PHR4 object 19 hold up when other current fields are used?
* Headline: No. BRAN2020 and BRAN2023 miss by 264 km and 151 km, so the coincidence is not a robust reason to prioritize FD0078.
* Numbers rerun: Consistency check only. No script can run because velocity.npz, the .dods files and the .ascii files are excluded. Every table value matches comparison.csv, sensitivity.csv, nearby.csv, drifter*.csv, buoys.csv and departure.csv.
* Referee notes: BRAN2020 and BRAN2023 are related versions, not two independent votes (the report says so). The target pair was chosen after seeing HYCOM's result. HYCOM's buoy skill is the worst of the three, and this agrees with flapdepth. `check/` is an identical duplicate.

## Referee detail

- **Claim vs files.** Every table value matches comparison.csv: HYCOM R1 21.81/0.75/37.72 and R2 6.67; BRAN2020 264.56/263.59/237.30 and 258.14; BRAN2023 160.42/150.76/141.90 and 147.95. The frame hits (HYCOM: FD0078 in frame 4, +7.37 km; BRAN2020: FE0150 in frame 1) match. The closest grade-5 approaches of 0.754, 11.307 and 53.961 km match validate.log. Nearby-disk counts (976 frames, 4 within 754 m; BRAN 0 and 0, closest 37.81 and 66.02 km) match nearby.csv. The clock/leeway minima (237.3 and 141.9 km, so both above 141) and the 5.21 km daily-mean HYCOM figure match sensitivity.csv. All 12 buoy-table cells match drifter.csv, drifter15.csv and buoys.csv. "Only BRAN2023 at 15 m beats stationary on both buoys" is correct (153.17 < 181.75 and 113.87 < 151.77; BRAN2020 fails at 157.87 > 151.77). Launch meridional currents of +0.061 m/s (HYCOM) and −0.039 m/s (BRAN2020) match departure.csv.
- **Cross-study consistency.** The 15 m BRAN2023 and HYCOM 10-day errors for these two buoys reproduce flapdepth's "previous" medians (133.52 and 307.93 km). BRAN2023's 1.2% endpoint equals flapfront's BRAN path endpoint.
- **Caveats.**
  - BRAN2020 and BRAN2023 share a lineage; "two reanalyses" is not two independent tests.
  - HYCOM is sampled at 0 m and BRAN at 2.5 m, with different time resolution.
  - The test pair was picked after seeing the HYCOM hit.
  - The buoy checks are two buoys over 98°E, hundreds of km from the site.
  - The conclusion "removes the coincidence as a robust reason" is supported. It is not evidence against FD0078, and the report says so.
- **Rerun.** Not possible: velocity.npz, the BRAN .dods and the .ascii files are excluded. `check/` is identical apart from SHA256SUMS, run.log and mpl/. The staged files pass their hashes.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `__pycache__/`: excluded dir (vendored/cache/git/raw)  
- `2020_u.ascii`: type excluded (.ascii) 602 f8aeeef56fbc120c48998338fc7a04a528f80840f9278eea935431c1e8bd0407
- `2020_u.dods`: type excluded (.dods) 1027817 e3b756c3446dbfd725405671178da783527f45332df96bc975f87fc6676289f6
- `2020_u_15.dods`: type excluded (.dods) 631637 664a72cfcdf5ba5355fac1c4bfb9c711532f13a38d2b2265000f972cea2cf9c2
- `2020_v.ascii`: type excluded (.ascii) 613 fa25c72f74adeacf75d3a740104eff75261e51e36929e672a156c2f8d588d7db
- `2020_v.dods`: type excluded (.dods) 1027817 e7abae311bfb8dfa49d961d11b27b64cc9e2346452d3db3877bca6b9701fc979
- `2020_v_15.dods`: type excluded (.dods) 631637 f2cbb65516754e7b5a83c10eaa3232b46667cf4231362774cab3a06e109f94d2
- `2023_u.ascii`: type excluded (.ascii) 613 f231302ce4124dbeb37814efbf9eba468dadab1332b205af100abe1dc102d9b6
- `2023_u.dods`: type excluded (.dods) 1027817 fa1f152d633e2a955142c1ec5d03551404b032208048887198a0786328ef7711
- `2023_u_15.dods`: type excluded (.dods) 631637 83b6f0dcf5545ef3d5186f9b022f64018b3f41d5c1d893c85a6a8410fee82475
- `2023_v.ascii`: type excluded (.ascii) 603 be01edad60e8d8027c0e0ec409b1af9174a2669d8101ae03fc87e71c2b1af376
- `2023_v.dods`: type excluded (.dods) 1027817 c9410b140439770cc5fe8622936683f337b901f628547dbb451220671f550008
- `2023_v_15.dods`: type excluded (.dods) 631637 e9a74d40412c3426b758fa8729efb7bb9c0a2f055b16816abd83f7393ad81b98
- `MH370-alternate.zip`: type excluded (.zip) 10907709 58f487e6e9dc0a53f9167b1d3e1dea570988357882e16fd584114c98578d671e
- `axes`: type excluded (noext) 1898 8e4dc3bcff42139d0c1bf4c106df4a82dab936c90c075dc76912b06f2234ea3a
- `b23.axes`: type excluded (.axes) 1898 7c5bd225b68c785cf64e8d4f2337a7052ec820f6bd62eeb835ff5f5cf32d6fef
- `b23.das`: type excluded (.das) 6086 998a69a684126094a91a8d6ef227c0e5aa59adf536053134f3f7823a8f234472
- `b23.dds`: type excluded (.dds) 816 da2abb1eeba80b8d9658a5cb8d5dd6f039798cc92e25bbdf495fa4bfe9aaf036
- `b23v.das`: type excluded (.das) 6086 d1a1bc810e4968cb06392cc38b0962290ecaf882826b4b102b5c250135fd0bd5
- `cat`: type excluded (noext) 4167 54fe420021b7bb4c04ccbafc1d15041e7c3315dba6b75060adf101e147aeb823
- `cat20`: type excluded (noext) 2363 b8d7a2864eb3043e9fb9ad5a3ab61958a8e3d4994946c746f90db02ba86af800
- `comparison.png`: type excluded (.png) 159241 d56db20d6b069f787c9b46da65277c91311299e342a983037454c75589054fe2
- `gb6`: type excluded (noext) 857 dce84129b2996f89946d92b178da393d29f556a4dc9383c34ced582311cbd127
- `thumb.png`: type excluded (.png) 125654 a923b7954c75e46260e9d04bd4c4bf0d3391e5da7ec059187c72b0402fdecd30
- `u.das`: type excluded (.das) 4249 d46bc94c602e1e051824d8a86ab3718dd7d33d1d769ce79cfd6d50c0e74afa38
- `u.dds`: type excluded (.dds) 820 3404c77f7c0b98b40c8d1c8720c115cf27a73a53651e8e880d9b5acb3bceec43
- `v.das`: type excluded (.das) 4249 253ec1e30c3d9ae63fb57e6e7bbde4a249c311753bb3c16e806620be2848c79f
- `v.dds`: type excluded (.dds) 820 13340e999e7986687f9964a739a128645571db2293c998b4b1055c2782a958f6
- `velocity.npz`: array over limit 7567776 7ee2995446dd586958aed75349429ab4f7791b8b8126493295eb165f73d8872a
- `check/2020_u.ascii`: type excluded (.ascii) 602 f8aeeef56fbc120c48998338fc7a04a528f80840f9278eea935431c1e8bd0407
- `check/2020_u.dods`: type excluded (.dods) 1027817 e3b756c3446dbfd725405671178da783527f45332df96bc975f87fc6676289f6
- `check/2020_u_15.dods`: type excluded (.dods) 631637 664a72cfcdf5ba5355fac1c4bfb9c711532f13a38d2b2265000f972cea2cf9c2
- `check/2020_v.ascii`: type excluded (.ascii) 613 fa25c72f74adeacf75d3a740104eff75261e51e36929e672a156c2f8d588d7db
- `check/2020_v.dods`: type excluded (.dods) 1027817 e7abae311bfb8dfa49d961d11b27b64cc9e2346452d3db3877bca6b9701fc979
- `check/2020_v_15.dods`: type excluded (.dods) 631637 f2cbb65516754e7b5a83c10eaa3232b46667cf4231362774cab3a06e109f94d2
- `check/2023_u.ascii`: type excluded (.ascii) 613 f231302ce4124dbeb37814efbf9eba468dadab1332b205af100abe1dc102d9b6
- `check/2023_u.dods`: type excluded (.dods) 1027817 fa1f152d633e2a955142c1ec5d03551404b032208048887198a0786328ef7711
- `check/2023_u_15.dods`: type excluded (.dods) 631637 83b6f0dcf5545ef3d5186f9b022f64018b3f41d5c1d893c85a6a8410fee82475
- `check/2023_v.ascii`: type excluded (.ascii) 603 be01edad60e8d8027c0e0ec409b1af9174a2669d8101ae03fc87e71c2b1af376
- `check/2023_v.dods`: type excluded (.dods) 1027817 c9410b140439770cc5fe8622936683f337b901f628547dbb451220671f550008
- `check/2023_v_15.dods`: type excluded (.dods) 631637 e9a74d40412c3426b758fa8729efb7bb9c0a2f055b16816abd83f7393ad81b98
- `check/axes`: type excluded (noext) 1898 8e4dc3bcff42139d0c1bf4c106df4a82dab936c90c075dc76912b06f2234ea3a
- `check/b23.axes`: type excluded (.axes) 1898 7c5bd225b68c785cf64e8d4f2337a7052ec820f6bd62eeb835ff5f5cf32d6fef
- `check/b23.das`: type excluded (.das) 6086 998a69a684126094a91a8d6ef227c0e5aa59adf536053134f3f7823a8f234472
- `check/b23v.das`: type excluded (.das) 6086 d1a1bc810e4968cb06392cc38b0962290ecaf882826b4b102b5c250135fd0bd5
- `check/comparison.png`: type excluded (.png) 159241 d56db20d6b069f787c9b46da65277c91311299e342a983037454c75589054fe2
- `check/u.das`: type excluded (.das) 4249 d46bc94c602e1e051824d8a86ab3718dd7d33d1d769ce79cfd6d50c0e74afa38
- `check/v.das`: type excluded (.das) 4249 253ec1e30c3d9ae63fb57e6e7bbde4a249c311753bb3c16e806620be2848c79f
- `check/velocity.npz`: array over limit 7567776 7ee2995446dd586958aed75349429ab4f7791b8b8126493295eb165f73d8872a

`SHA256SUMS`: 20 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
