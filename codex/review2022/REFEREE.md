# Referee record: review2022

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Can the public 5 m archive reproduce the footprint and quality markers of GA's 2022 review?
* Headline: Footprint reproduced (4,885 km² vs GA ~4,900). Reliability is not reproducible: all 14 lower-detection-probability points show continuous imagery within 100 m.
* Numbers rerun: Independent recompute from `lattice.npz` (hash OK): radial areas 269.16 / 1052.81 / 2813.63 / 4884.86 km²; holes 9275 / 9.7525 km². Both match `radial.csv`, `holes.csv` and REPORT exactly. `replay.py` blocked (shapely, masks excluded)
* Referee notes: Marker positions are digitised from figures at ~91–205 m per pixel, so "within 100 m" is close to the registration scale. Caveated in the report

## Referee detail

- **Rerun:** independent recompute from `lattice.npz`, all matching `radial.csv`, `holes.csv` and the REPORT tables exactly:
  - Disk areas at 5/10/20/40 NM: 269.37 / 1077.54 / 4310.15 / 17240.36 km².
  - All four displays: 269.16 / 1052.81 / 2813.63 / 4884.86 km² (99.92 / 97.71 / 65.28 / 28.33%).
  - Holes: 9275 holes, 9.7525 km²; two-product proxy 39.13 / 31.98 km².
  - Blank area within 10 NM: 24.72 km², of which 23.19 km² in the SE quadrant.
- **Checked from CSVs, consistent:** `fine.csv`, `shifts.csv` (worst 100 m shift 98.88%; pink marks 53.2% unshifted vs 96.5% at a 1 km shift, reported as "97%"), `prior.csv`, `separation.csv` (10.49 NM), `alignment.csv`, and the Table 3 arithmetic.
- **Caveats:**
  - "Continuous imagery" means a positive display, not good imaging of the bottom (the report says this).
  - Marker registration is digitised from figures at ~91–205 m per pixel.
  - The GA_03/GA_04 discrepancy rests on digitised positions only.
  - `replay.py` itself is blocked by the missing shapely and the excluded masks and views.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `MH370-review2022.zip`: type excluded (.zip) 5960777 68107723635d179fa5684be4bb8f367595573fa061f6bdd50df1725cd3aad635
- `a4.png`: type excluded (.png) 588145 4798b710c489d4f70312d7d4e01695d218a7064f2eb61860dc2a7870898b0e11
- `a6.png`: type excluded (.png) 599949 034f3bd0f879f40a19d2892a2937570473e7edb5ea01c50187cbd32b48e61f9f
- `a7.png`: type excluded (.png) 1223 4625e3ad3441d532a0fc2e6050581edaa0a350697adb633da8f5700c3d7d9d27
- `a8.png`: type excluded (.png) 739996 6b0388759d17d68823e1045aa540fc31e88edb7300989ae06bfca229c9a6e5b9
- `bottom.png`: type excluded (.png) 61009 b3453df4b673798e1efde91f6b80b9d28753562c20681e479b0572604be0a291
- `green.png`: type excluded (.png) 462957 29f2c1da6157ffcc7aabac3968d8bf56bc311476df9e2c7fe385b6ffd0b4ce2b
- `ids.png`: type excluded (.png) 524285 964888736793fd65a383a2e446b54c5beecbb48e457f99e0bead0805815f5c5e
- `im4.png`: type excluded (.png) 2040933 928dd81ee22c6cee0b7c34d66fa28005d37cd0c5cfd41c56002105fa9f1af6d2
- `im6.png`: type excluded (.png) 2057637 4e8cbffd1595d6f586b0cd4b3a711c8d9587b25f747a7abc4fdb2f16a6e138bb
- `im7.png`: type excluded (.png) 1386 c23a97f2f7ab78c7c87d76d3e094f0d9723dd1851df8ccf7666bba48841586ee
- `im8.png`: type excluded (.png) 2490313 7c2f49f388cb6cb3a5e7f52934334b511654cb2a5decfe881f07a0a7a197df75
- `left.png`: type excluded (.png) 48273 211277be05fd485d66c6e34cc2a9499f74e854c2cabb525a2d47c5749acc4ab7
- `look.png`: type excluded (.png) 688124 4c0ab8cbdf50d3f773dd589a10bf6e786338e32fdb6996212c50a5a83e69ba5c
- `mirror.pdf`: type excluded (.pdf) 2452033 491f60c42cc304790f3beb4f82653376aa9292bce5fed1e094b8ce814496bbf2
- `side.png`: type excluded (.png) 14409 1b9a7f3eaa72e8c7ea899b5aee274836c5df9368c97e900b0965e6900bdef860
- `small.png`: type excluded (.png) 160666 f8ea11a115c2c583494de76cd82ed99e139fe5457d2ddb05684bad7aae37b194
- `top.png`: type excluded (.png) 27418 944dc829a3f0bc325ba902b67672f31c63c66131a04effe25176d81c21b3de5e
- `analysis/calibration.png`: type excluded (.png) 202835 560917dfc50699702930688402040af9b3e10d57011a5974d52ea5f0f758758b
- `analysis/local.npz`: array over limit 36043 7850b5b17f49bd957c2a34d31f15e4535d8e5c890495354ecbab7e20f7728d70
- `analysis/data/mask0.npz`: array over limit 141980 c064d291ae6fb9d97db3a15e10e42a7ca168fbd859195f514a4f6ff1bdd57998
- `analysis/data/mask1.npz`: array over limit 151344 5215cfa6085f48b40c270e9381d7615df5dfd757ba50413cc8822a7ab5d1f2f8
- `analysis/data/mask2.npz`: array over limit 50694 9aa85e0d18916a8d840a96c3fb945426472e0f93005f9fabb2701b18a76574fd
- `analysis/data/mask3.npz`: array over limit 930113 ea1e595edd271d467de0fdcf1e3cda1f987cab307eddef431850dbb848334ebd
- `analysis/data/tiles.csv`: over 500 KB 633077 8caf7f198e7d3a383052b03d5ebd2a1bd2dee792589e4adfa495b4a1694bd701
- `analysis/data/view0.npz`: array over limit 262776 6058604b2c7857471c5eefa4d3aaeab8f8d89e662b892595a5a1c9716136e99f
- `analysis/data/view1.npz`: array over limit 250995 e69e91655459794e457b8f2b857597bf9214b28fb83c5f4f3e4fb86b11f8fae1
- `analysis/data/view2.npz`: array over limit 81464 fd64816a38adc79036f2dfe83d1305520ee067cf02abac52fbd204874f9dbd66
- `analysis/data/view3.npz`: array over limit 3622105 ffb6f7894d85e3060029d9e0699e0fbb12d556874da9fda77d54936bd40ad234
- `test/analysis/calibration.png`: type excluded (.png) 202835 560917dfc50699702930688402040af9b3e10d57011a5974d52ea5f0f758758b
- `test/analysis/lattice.npz`: array over limit 376791 8a6f6174acb409b936f8a0af83ba665dc00d93b06d9615ffedfc95d777cd27bc
- `test/analysis/local.npz`: array over limit 36043 7850b5b17f49bd957c2a34d31f15e4535d8e5c890495354ecbab7e20f7728d70
- `test/analysis/data/mask0.npz`: array over limit 141980 c064d291ae6fb9d97db3a15e10e42a7ca168fbd859195f514a4f6ff1bdd57998
- `test/analysis/data/mask1.npz`: array over limit 151344 5215cfa6085f48b40c270e9381d7615df5dfd757ba50413cc8822a7ab5d1f2f8
- `test/analysis/data/mask2.npz`: array over limit 50694 9aa85e0d18916a8d840a96c3fb945426472e0f93005f9fabb2701b18a76574fd
- `test/analysis/data/mask3.npz`: array over limit 930113 ea1e595edd271d467de0fdcf1e3cda1f987cab307eddef431850dbb848334ebd
- `test/analysis/data/tiles.csv`: over 500 KB 633077 8caf7f198e7d3a383052b03d5ebd2a1bd2dee792589e4adfa495b4a1694bd701
- `test/analysis/data/view0.npz`: array over limit 262776 6058604b2c7857471c5eefa4d3aaeab8f8d89e662b892595a5a1c9716136e99f
- `test/analysis/data/view1.npz`: array over limit 250995 e69e91655459794e457b8f2b857597bf9214b28fb83c5f4f3e4fb86b11f8fae1
- `test/analysis/data/view2.npz`: array over limit 81464 fd64816a38adc79036f2dfe83d1305520ee067cf02abac52fbd204874f9dbd66
- `test/analysis/data/view3.npz`: array over limit 3622105 ffb6f7894d85e3060029d9e0699e0fbb12d556874da9fda77d54936bd40ad234
- `deliver/analysis/calibration.png`: type excluded (.png) 202835 560917dfc50699702930688402040af9b3e10d57011a5974d52ea5f0f758758b
- `deliver/analysis/lattice.npz`: array over limit 376791 8a6f6174acb409b936f8a0af83ba665dc00d93b06d9615ffedfc95d777cd27bc
- `deliver/analysis/local.npz`: array over limit 36043 7850b5b17f49bd957c2a34d31f15e4535d8e5c890495354ecbab7e20f7728d70
- `deliver/analysis/data/mask0.npz`: array over limit 141980 c064d291ae6fb9d97db3a15e10e42a7ca168fbd859195f514a4f6ff1bdd57998
- `deliver/analysis/data/mask1.npz`: array over limit 151344 5215cfa6085f48b40c270e9381d7615df5dfd757ba50413cc8822a7ab5d1f2f8
- `deliver/analysis/data/mask2.npz`: array over limit 50694 9aa85e0d18916a8d840a96c3fb945426472e0f93005f9fabb2701b18a76574fd
- `deliver/analysis/data/mask3.npz`: array over limit 930113 ea1e595edd271d467de0fdcf1e3cda1f987cab307eddef431850dbb848334ebd
- `deliver/analysis/data/tiles.csv`: over 500 KB 633077 8caf7f198e7d3a383052b03d5ebd2a1bd2dee792589e4adfa495b4a1694bd701
- `deliver/analysis/data/view0.npz`: array over limit 262776 6058604b2c7857471c5eefa4d3aaeab8f8d89e662b892595a5a1c9716136e99f
- `deliver/analysis/data/view1.npz`: array over limit 250995 e69e91655459794e457b8f2b857597bf9214b28fb83c5f4f3e4fb86b11f8fae1
- `deliver/analysis/data/view2.npz`: array over limit 81464 fd64816a38adc79036f2dfe83d1305520ee067cf02abac52fbd204874f9dbd66
- `deliver/analysis/data/view3.npz`: array over limit 3622105 ffb6f7894d85e3060029d9e0699e0fbb12d556874da9fda77d54936bd40ad234
- `parts/169000000-192000000`: type excluded (noext) 23000000 ee594fb19d7553dd6cd7701ca9463cb1c313937791a66e95b4abdc1f2fc8f492
- `parts/1690000000-1714000000`: type excluded (noext) 24000000 eec81a344a81b091ab7c93add75854c246cd248e23e4625b5f97850534d8d742
- `parts/5246000000-5283000000`: type excluded (noext) 37000000 5056477034aded9a31a6b64bf74a476c5a31f27199c6365aaa55e9f8c2b0f578
- `parts/5282000000-5319000000`: type excluded (noext) 37000000 2e3e1c5b45ffafd651321be7725287d70bc1943fa9a53472046b391c47f78230
- `parts/5318000000-5355000000`: type excluded (noext) 37000000 5b99820ea02683e1e7ce9a039206f4cf7fc46e4d49a9540f7119c7fc2069d462
- `parts/5354000000-5391000000`: type excluded (noext) 37000000 ff3ae677c528ca344e39f82cc5b55ef1b85aef338ae323d52e746627fd14ff4c
- `parts/5390000000-5417000000`: type excluded (noext) 27000000 84a3f6e97a187c5e549c079b55ba225034ea8692a0bd2d0dbacdea4a494e23ae
- `parts/5432000000-5446000000`: type excluded (noext) 14000000 66739777fc5fed95f6aa62ded78081d814c9f13149a4914a03f175707a01e48f
- `parts/5449000000-5464000000`: type excluded (noext) 15000000 3aad041754856ac51150237c69b0a281510cbf201d628a57ffac5a0c8f3830cb

`SHA256SUMS`: 24 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Line endings: the copy the referee saw had CRLF converted to LF by a staging bug (the referee flagged that this breaks checksums). The files published here keep Codex's original bytes.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
