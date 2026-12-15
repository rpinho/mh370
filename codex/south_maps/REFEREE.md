# Referee record: south_maps

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Do 10 modelled southern impact points and their first-burst positions fall inside displayed Deep Tow coverage?
* Headline: Yes, all 10. 99,070/99,070 pixels within 200 m of all 20 positions are positive; the nearest holes are single zero pixels.
* Numbers rerun: `tables.main()` rerun: `pairs.csv` byte-identical (SHA matches `expected.json`; internal asserts pass). `reproduce.py` blocked (npz excluded; shapely). `native200`, fusion, masks and terrain CSVs match REPORT
* Referee notes: "Within the imagery" means a positive rendered display, not detection quality (caveated). The trajectory model behind `southern_starts.csv` is not included, so 82.45 km is an input

## Referee detail

- **Rerun:** `tables.main()` regenerates `pairs.csv` byte for byte (SHA matches `expected.json`), with all 66 + 120 internal asserts passing. deliver and check SHA256SUMS: 25 OK, 16 CRLF-only, 11 excluded.
- **Consistency:**
  - `native200.csv` 99,070/99,070 positive.
  - Separation 82.451–82.457 km.
  - 38.1°S table exact.
  - Inside the Deep Tow boundary by 1.909–23.49 km.
  - Deep Tow alone gives 0.868 and 0.760 at the 38.4°S and 38.7°S bursts.
  - Hole tests: single zero pixels.
  - December AIS nearest 78.8 km.
- **Caveats:**
  - "Within the search imagery" means a positive rendered display, not accepted coverage or detection quality (repeatedly caveated, but the bold headline needs that qualifier).
  - The pixel and hole results depend on excluded npz files.
  - The trajectory model behind `southern_starts.csv` is absent, so its `x`/`y` columns are unexplained. They are unused.
  - `adjacent.py` stores one neighbour per point; this is correct here only by circumstance.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `MH370-south-maps.zip`: type excluded (.zip) 13849043 d1ffdfac106bf12863827f5a7b867b555e09ec10817b21c4f8852b3c085095e5
- `context.npz`: array over limit 6392482 028cff72d4a1b7fd33baa5cc4d0d83b6548c8ff657e2e5a372331743e7581dcc
- `hole_tiles.npz`: array over limit 386869 9314d7d531bfb11d7ddee1d49715378a6a95215ab32eb1c68402e641564137d4
- `native.npz`: array over limit 4119076 e1f4587f119feefc16c054aee9363d9d1bc7a03bf8d0d6da51d972cc733a21ac
- `pairs.png`: type excluded (.png) 127770 82cc7a671eb8f67196e073d45830ab9d9740c73e635c152644be37005ffd5859
- `sonar.png`: type excluded (.png) 356993 b0b4ddd0e67149a93c07643398deb3e7276832d038cb705bcb91295b908861ae
- `terrain.npz`: array over limit 663205 b5f2fee95483e65eedb12c69f2ee492d2c6aa7e5e9b284f3b237ed921a4cd122
- `deliver/north/0.tif`: type excluded (.tif) 1736488 eb4fd03aa469b7b248a2789c7c458bc843e1ac40f9503ff3617cd1cf9dc14739
- `deliver/north/1.tif`: type excluded (.tif) 1874140 7cac34953f6c1869875a5aa46d6da40ed93d8cf9817b4b0274f82d47ede03235
- `deliver/north/2.tif`: type excluded (.tif) 823948 ba16288b2faa00e7f39c5bae0dc5089c9b13e52b4b554437e82ee62835ce8b7b
- `deliver/north/3.tif`: type excluded (.tif) 206920 32861cd845dcdf9aa979a14611a53a8683f0babc78b22da72b02f636cab09e37
- `deliver/south_maps/adjacent.npz`: array over limit 630125 c91cf42014bbe39fa34cd42646c5bd5384746cd4451cf9d0cec981077070e182
- `deliver/south_maps/context.npz`: array over limit 6392482 028cff72d4a1b7fd33baa5cc4d0d83b6548c8ff657e2e5a372331743e7581dcc
- `deliver/south_maps/hole_tiles.npz`: array over limit 386869 9314d7d531bfb11d7ddee1d49715378a6a95215ab32eb1c68402e641564137d4
- `deliver/south_maps/native.npz`: array over limit 4119076 e1f4587f119feefc16c054aee9363d9d1bc7a03bf8d0d6da51d972cc733a21ac
- `deliver/south_maps/pairs.png`: type excluded (.png) 127770 82cc7a671eb8f67196e073d45830ab9d9740c73e635c152644be37005ffd5859
- `deliver/south_maps/sonar.png`: type excluded (.png) 356993 b0b4ddd0e67149a93c07643398deb3e7276832d038cb705bcb91295b908861ae
- `deliver/south_maps/terrain.npz`: array over limit 663205 b5f2fee95483e65eedb12c69f2ee492d2c6aa7e5e9b284f3b237ed921a4cd122
- `parts/2176944755-2179344755`: type excluded (noext) 2400000 9c1731cb508a0d205e55f1e7169b2a5f33e8a97496a3cf4904189ab47d31a190
- `parts/2340206659-2342606659`: type excluded (noext) 2400000 45a56de80f3bb18af93f0727ee0c7bd538769b4d5be4cdf95ec14bb6eef4b8eb
- `parts/2350519179-2352919179`: type excluded (noext) 2400000 1ee86c61146d17136377b38065452d7b0864c246117f7d40dc151b651681aec2
- `parts/2505229465-2507629465`: type excluded (noext) 2400000 e5c8438bff2d099db2c1d9ee4d78d454610c5d32ea72ce13ec6791f45722acfd
- `parts/2521163790-2523563790`: type excluded (noext) 2400000 84502aeaea77c8c77051660ad17aede3d018590ee4b740cf16f13aa3f7252b36
- `parts/2534802495-2537202495`: type excluded (noext) 2400000 adca7be99ddf26671ac3b7f1d570f52d1212356d4baf9ad9b5b7f57750ddfbd0
- `parts/2715407954-2717807954`: type excluded (noext) 2400000 fed7bd56476ea80cc493f9d00865fa529981c52a7704ac63fda5d7ba3c2645c3
- `parts/2729600230-2732000230`: type excluded (noext) 2400000 502ffcb5cbfa6128e73650ee3f0c52233db575e728e5b883ef5e73dbf83d0372
- `parts/2932816460-2935216460`: type excluded (noext) 2400000 1ba4655dc7493015dbfed5ccb95e2225a5f44bb20a6e6d34d3c0c47621a88c85
- `parts/2947534488-2949934488`: type excluded (noext) 2400000 a1a8c5c2a417605a0aadccec3868d95edeac987a241acfaf16fe874b5591a641
- `parts/3144581388-3146981388`: type excluded (noext) 2400000 30ca8d57e76369720ff1abbff8ae4ae190dfa9458ab312f474fce6e349c4a99a
- `parts/3161155195-3163555195`: type excluded (noext) 2400000 9a6b8baa8efd180969b3b9534cd2889c8bd865f5e9b6b29ba0f95d0031b9f316
- `parts/3394746044-3397146044`: type excluded (noext) 2400000 bd79b94880d730a43a160fbc9fc38cf8d6b21bcab26b146e511b946a28aa7eaf
- `parts/3412359940-3414759940`: type excluded (noext) 2400000 cda939b86e8d0f48837830b0286eab72f1098d7aaed44af9535d1c10ab7c52f1
- `parts/3614576872-3616976872`: type excluded (noext) 2400000 1823e4844972037550142d9deb98476fe774b8033260e9d3524278c0240d961b
- `parts/3634406354-3636806354`: type excluded (noext) 2400000 9ed0680b2f3bc7bd897b6d6556b8a0c1db2e3dd14e8805784143c9266131f8e3
- `parts/3654939680-3657339680`: type excluded (noext) 2400000 adaa323d6f7062610e2447497adca4b6b907f97639f623ad6080d517656df6d6
- `parts/3673370833-3675770833`: type excluded (noext) 2400000 eff8801d90eb979655cc213ca1040af59ce7e08b2ad797cb8bea3be0f55340a5
- `parts/3897332476-3899732476`: type excluded (noext) 2400000 8bea3e64d5b2fa08d33371b6f815c8fcbdb9910084dc2bf214164d702b99a654
- `parts/3898944135-3901344135`: type excluded (noext) 2400000 1d79218a34010978e1306ba230a5a105539ec8a3c2163d971d9811623605e239
- `parts/3917365960-3919765960`: type excluded (noext) 2400000 6b762352ee79ef33dd17462791f3614e5b0f1ffea8b308442aebbb6abf6fb5c1
- `parts/4147175394-4149575394`: type excluded (noext) 2400000 42cc8954b16c911a2395b00a889e1afb5c8a0c37ce02152944db8c2f8b5e88b9
- `parts/4164682109-4167082109`: type excluded (noext) 2400000 e6551d2db200f06bc641aea4aad0f92bc13a34035b0912e6a7088ee9232d5eaa
- `parts/4402423888-4404823888`: type excluded (noext) 2400000 6e742158070e95daad30c85928cf1c269b7180d0a046082f786be73e311484b5
- `check/north/0.tif`: type excluded (.tif) 1736488 eb4fd03aa469b7b248a2789c7c458bc843e1ac40f9503ff3617cd1cf9dc14739
- `check/north/1.tif`: type excluded (.tif) 1874140 7cac34953f6c1869875a5aa46d6da40ed93d8cf9817b4b0274f82d47ede03235
- `check/north/2.tif`: type excluded (.tif) 823948 ba16288b2faa00e7f39c5bae0dc5089c9b13e52b4b554437e82ee62835ce8b7b
- `check/north/3.tif`: type excluded (.tif) 206920 32861cd845dcdf9aa979a14611a53a8683f0babc78b22da72b02f636cab09e37
- `check/south_maps/adjacent.npz`: array over limit 630125 c91cf42014bbe39fa34cd42646c5bd5384746cd4451cf9d0cec981077070e182
- `check/south_maps/context.npz`: array over limit 6392482 028cff72d4a1b7fd33baa5cc4d0d83b6548c8ff657e2e5a372331743e7581dcc
- `check/south_maps/hole_tiles.npz`: array over limit 386869 9314d7d531bfb11d7ddee1d49715378a6a95215ab32eb1c68402e641564137d4
- `check/south_maps/native.npz`: array over limit 4119076 e1f4587f119feefc16c054aee9363d9d1bc7a03bf8d0d6da51d972cc733a21ac
- `check/south_maps/pairs.png`: type excluded (.png) 127770 82cc7a671eb8f67196e073d45830ab9d9740c73e635c152644be37005ffd5859
- `check/south_maps/sonar.png`: type excluded (.png) 356993 b0b4ddd0e67149a93c07643398deb3e7276832d038cb705bcb91295b908861ae
- `check/south_maps/terrain.npz`: array over limit 663205 b5f2fee95483e65eedb12c69f2ee492d2c6aa7e5e9b284f3b237ed921a4cd122

`SHA256SUMS`: 22 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Line endings: the copy the referee saw had CRLF converted to LF by a staging bug (the referee flagged that this breaks checksums). The files published here keep Codex's original bytes.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
