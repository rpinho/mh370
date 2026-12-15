# Referee record: img1855

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: At native VIIRS I4/I5 resolution, is there a thermal anomaly at the bright DNB pixel (18:55 UTC, 7 March 2014, off Sumatra)?
* Headline: No unusual heat or cross-band excess. The nearest sample was 0.033/0.039 K below the local median.
* Numbers rerun: Script rerun, partial: the referee.py view-ray geometry (8 lines) reproduces exactly, and the script then stops for lack of 2014-03-07.npz. Independent recompute of all "other nights as extreme" counts from observations.csv matches. The 228 permutation hits match the expected value of about 231.
* Referee notes: probe.py cannot run because the target-night array is excluded. The 4,096 local-comparison counts cannot be checked. The only positive control is a strong 10 K signal, so there is no detection limit (the study says so). This test is not independent of the M-band test.

## Referee detail

- **Rerun.** `referee.py` in a copy: the 8-line view-ray geometry reproduces exactly. The script then stops because 2014-03-07.npz is excluded.
- **Claim vs files.**
  - result.txt matches the README: 73.27 m and 147.14 m; −0.033/−0.039 K and +0.013/+0.164 K; 500 m peaks of 0.122 and 0.009 K with 1,952 and 3,324 of 4,096; 1 km I4−I5 of 0.545 K with 193 of 4,096 and 7 of 15 nights.
  - My recompute of the other-night counts from observations.csv matches all four target/radius blocks.
  - The spherical check shifts results by ≤0.0015 K.
  - The 228 permutation hits fit the expected count of about 231, i.e. 4,096 × P(4 drawn of 140 include one of the 2 planted values).
- **Caveats.**
  - The only positive control is 10 K. No detection limit is established for a sub-footprint source (stated).
  - It shares scanner, scene and controls with the M-band test, so it is not an independent replication (stated).
  - The planned viewing-angle stratification is not reported.
  - The 4,096 local comparison counts cannot be checked here.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `2014-02-27.npz`: array over limit 1846963 9f377e68f45710bb1bc9bee5ecdc8556e85e7532965d446e03673da34a69baad
- `2014-02-28.npz`: array over limit 2250439 ef5324688f65fb343aa7741d8b8d7ec9fdbe7aa389ca01d27894001860d3e130
- `2014-03-01.npz`: array over limit 2139800 f9f725f6c1f546609304dd499695d9ab17280af352f39249901e7eb8ca7fca95
- `2014-03-02.npz`: array over limit 2358799 d97d86dd1c62ace06b4262ae3762093a81dfdeebc40b0a7f9db52665560a9549
- `2014-03-03.npz`: array over limit 2281877 edf848dbdba838f04582630856053ee782e7bde90ed568a5963c7b20674533b2
- `2014-03-05.npz`: array over limit 2329453 3ecce86dcb0bdc07618dc8f6f1ee586682796ee1faee37c5fb9c237980097182
- `2014-03-06.npz`: array over limit 2167287 e9fa9fc878037eda46a645aeb6ccd63f0be04c8abb1311b5d7465339b5cad495
- `2014-03-07.npz`: array over limit 2057165 08c3feef6ab3d12f7798fad5ccca227ed90a667259c171a269e366130a7cff84
- `2014-03-10.npz`: array over limit 1888098 11cb5e539dc329ac2895ba524da7c2ce1eeb2bb2af3ca0c3d03743e6f52b4da8
- `2014-03-11.npz`: array over limit 1998408 e2f94cf86c284bfc9b501dbba7340638ac1ce830a13a3c952f92e308507c399d
- `2014-03-12.npz`: array over limit 2229981 040873de11ca392d631ac859ea6ecea567ed71a3ddb6ccd32c9ab2b3b05903ac
- `2014-03-13.npz`: array over limit 1953017 346a0f8c4c8cd9535d2beda900a8c3cc2e3093b34e244180c22249f5596c5b15
- `2014-03-15.npz`: array over limit 2242171 ea6c24bcf899514db83e37656294ea6bb38b1573ce2c666ee44131ddab2c6bdf
- `2014-03-16.npz`: array over limit 2292346 32d394a0519daf00750b7dbef1826943097730f826eeb9599909cec3d3e83626
- `2014-03-17.npz`: array over limit 2488748 d2655b503692b3c06e55d893948b99e32d2d71a5ce7a1357efc76defb15d0484
- `2014-03-18.npz`: array over limit 2290464 8d61ef383235034e68b7446b6a671f91852e000f6e5e262be4ddd303ed9a6252
- `2014-03-19.npz`: array over limit 2077313 c703da4a35307f68c768696d2d9a38d7bd99ee2b65a398d325d7180048d6af94

`SHA256SUMS`: 17 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
