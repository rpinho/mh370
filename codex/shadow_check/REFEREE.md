# Referee record: shadow_check

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Are the five dark patches at FE0086 consistent with sonar shadows from one look direction?
* Headline: Contrast reverses between displays (each dark peak ≤6.1 m from a bright one). The shadow test is inconclusive, and the shipwreck positive control also failed.
* Numbers rerun: Nothing regenerable (all `DT_*.npz` and `Web_*.png` excluded). Correspondence, peaks, overlap, bands, recovery, sites and wreck CSVs are consistent with REPORT (max 6.02 m)
* Referee notes: Unreported: reference site HH0023 reaches 3 pairs in the direction scan, which bears on the 3-pair bar. Two description controls are the same tile (identical hash)

## Referee detail

- **Rerun:** no rerun possible; only `AUV_FS0056.npz` is staged (hash OK). Lock hashes for PLAN, ADDENDUM, WRECK and PROFILE are OK.
- **Consistency:** all REPORT numbers match the stored CSVs:
  - Correspondence distances 2.28 / 1.32 / 2.83 / 6.02 / 5.77 m.
  - Overlap correlations −0.76 … −0.91, and Deep Tow FS0056 −0.12.
  - FE0086 best = 0 pairs; the equal2p5 and relaxed variants each give 1 pair, on opposite sides.
  - Recovery 0 in unchanged controls.
  - Wreck sign flip at scale 0.651.
- **Caveats:**
  - The numbers can only be checked for consistency; they cannot be regenerated.
  - HH0023 (reference) reaches 3 pairs (`sites.csv` best = 3, axes3 = 19). This is not mentioned, but it matters for treating "three in one direction" as a bar.
  - "Distinct bright peaks" is not verifiable, because `correspondence.csv` carries no peak IDs.
  - `Web_FD0146.png` and `Web_FE0152.png` are the same tile, so the description controls are not fully independent.
  - The headline wording ("no basis for identifying debris or excluding real objects") is appropriately limited.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `FE0152_sidescan.png`: type excluded (.png) 525725 7589737a52ecffd8b492abebc1189291c96ff157c48b15e1aa675688670cb2e1
- `MH370-shadow-check.zip`: type excluded (.zip) 3922429 8a4d92bfd561eb4e342103c0e3fb02eeb5976efbbcee46fd0c2044ca9cc53572
- `SHIPWRECK4_SSS.png`: type excluded (.png) 689046 44b44ab8cd2ff44b9a724d1de19c234d6efc11f2c769f17525da72a86bf7f1af
- `check.png`: type excluded (.png) 70101 11813a8ec29f23127b3116ff292b3696d62417b0b921309b593c8c5728ccc8f9
- `compare.png`: type excluded (.png) 375627 da087f4fd495c272c2d328e690881fdcc391831b75f56f9482f38d2d0cb82a97
- `references.png`: type excluded (.png) 265967 342041a0ebf7a540ff8f318fa3d70ce7432ece5203e3be2cee6c28cd37abe85a
- `analysis/compare.png`: type excluded (.png) 311423 b40e53c5a3c1922989fdfec38e30b697287d46ef2db1efc17e228935e9b15044
- `analysis/references.png`: type excluded (.png) 207919 d91611894e7c02f2dc7daa7ca4f0561389cfef25ebe0050bb5d26d955ad0138e
- `analysis/data/DT_FD0078.npz`: array over limit 206065 5c86f6aa85fcf006b4601e0a88f71d9a96a8e3d1a255dccb1fec3fec3929d9d1
- `analysis/data/DT_FE0086.npz`: array over limit 230408 b2dfa784569c23113df6726efbbec0f654a144ce3b0f4a483caaf728ffb82f09
- `analysis/data/DT_FE0116.npz`: array over limit 231658 50b050788a85d82b8d2788a3425538a7fe122c38162b2bff78b22a582e805e24
- `analysis/data/DT_FE0150.npz`: array over limit 217651 49f943fc18249e6b87c39d42220da14a88aad350e633769924166c2c2403d2e8
- `analysis/data/DT_FE0152.npz`: array over limit 216839 fd7dc4b2f7b413af1ee8609c9978943eb8689ccc93632016e290b1108ed0304c
- `analysis/data/DT_FS0056.npz`: array over limit 223330 4c9ea2681ef72c8472855795b114b44f1b691ed871f591b6f08f9336fcae11da
- `analysis/data/FE0152_sidescan.jpg`: type excluded (.jpg) 629903 45e81ef1a22783ccedf7739a80f3c5439b7d9598bd856b7c202cc8c6827716a8
- `analysis/data/Web_FD0003.png`: type excluded (.png) 37734 1cc89e04579931253cbb929e91da1e45325a4d05be8e83ebdf2ae6cfe1b31f23
- `analysis/data/Web_FD0006.png`: type excluded (.png) 32196 2d8c81c032e6853eddfa7a9e87001c760a8f7ca1f9fac41bb08bccde572d1b0f
- `analysis/data/Web_FD0146.png`: type excluded (.png) 34522 650c721ac8c2ce6ce60baa7e4aec07e4d6e50a675c393555be787d1d840434dd
- `analysis/data/Web_FD0151.png`: type excluded (.png) 37069 521e7578dedc015c86b1aaa216e3917a5150b92615cc513c78a801c946809e54
- `analysis/data/Web_FD0215.png`: type excluded (.png) 39818 4e9da964ec9e9cb25306accd38944fe9ae0ce04d8cb3aadf8da0aa0ceef0548c
- `analysis/data/Web_FD0268.png`: type excluded (.png) 31622 165f683116b96f6a467ee55764833dbea02d99b25079d2171cf66ecfd3b712c9
- `analysis/data/Web_FD0289.png`: type excluded (.png) 45158 e007a01f07bc62defc58144ef6cc9dd5715e433a315b137b5a354abf526ae9b8
- `analysis/data/Web_FD0292.png`: type excluded (.png) 32829 3135719a57d9f4e36b377bcc32a13762cc72e5381a8e0b27be9ed3943211d4e0
- `analysis/data/Web_FD0302.png`: type excluded (.png) 34694 7139fb82d3042429f3a8f413576e7c347680c4ef769e9b298a9020dea7e555f0
- `analysis/data/Web_FD0309.png`: type excluded (.png) 32541 6ae96af0e3d857840f7c377d650a962dfb20cc6d369ed02ff1bd96f14db4fa63
- `analysis/data/Web_FD0310.png`: type excluded (.png) 32124 08828358e26c2a55cf3a20c710180e238cef4499f92b6d3ce7e1560f31659bb9
- `analysis/data/Web_FE0002.png`: type excluded (.png) 37098 8e063e972209a6121add6f9baed0e7705dbc600937fdbe5ee4ead078f9c88a65
- `analysis/data/Web_FE0005.png`: type excluded (.png) 31907 01cb3ffb4edfbec261754769d59b8776898eddd68fcec9c0bbd189bd74f2e61c
- `analysis/data/Web_FE0013.png`: type excluded (.png) 34828 0588078b93b7784d97c78d7d94c4be0c98bf67c46a40e1361b15b0b865f42e6f
- `analysis/data/Web_FE0019.png`: type excluded (.png) 35085 24c61d9d80ec0d94510909d545ec13db2e6e93d82e623d5ae6b827b0bfd176f1
- `analysis/data/Web_FE0072.png`: type excluded (.png) 40536 29b2c7525c91004e2b16fa04c938f8ca6bbcae9d9b6205248b7d167e4c22d41e
- `analysis/data/Web_FE0086.png`: type excluded (.png) 36036 959169eb79833c13e046907928e355fe5e4ab75de47db7b4011caa4eea7c03b5
- `analysis/data/Web_FE0090.png`: type excluded (.png) 33290 bd86bb0fb817b407a7364d32f47f377954caee141d9e63b4d5ccc1f1c3ca12b9
- `analysis/data/Web_FE0104.png`: type excluded (.png) 43548 db008db528c01a1ac9a3805527ae917642d33794d0f3d03fe63d9b99d7374d3b
- `analysis/data/Web_FE0115.png`: type excluded (.png) 37806 6ae99283cc0a4e6d47a6f43ed1dbfb59e431e684da966e53fa50311dd0112e26
- `analysis/data/Web_FE0130.png`: type excluded (.png) 39582 69279c6e3849e39a1f87019e43c72cb1aa7097009cdf05f60a5bb7575a633eda
- `analysis/data/Web_FE0133.png`: type excluded (.png) 37232 50a80ee35901851abb89ac7918e6fa3ba90f5330d790fffe51ac52d823b06f8e
- `analysis/data/Web_FE0150.png`: type excluded (.png) 34884 ef0d5cdf372810cb6fcc30cdbd2c1808a9e37c8736a91aa8b577edf062bb2ba2
- `analysis/data/Web_FE0152.png`: type excluded (.png) 34522 650c721ac8c2ce6ce60baa7e4aec07e4d6e50a675c393555be787d1d840434dd
- `analysis/data/Web_FE0154.png`: type excluded (.png) 38965 c75246589604eafd088154c5f0cc96a3a516f09432388ee8514065adf2cd69d3
- `analysis/data/Web_FE0194.png`: type excluded (.png) 190 d552c30f8749456358134eaf67f0b14a189c476a18787082c3299b945d2562a6
- `analysis/data/Web_FE0196.png`: type excluded (.png) 103040 e921fb8a712c5bf19cadadec383f2bfe09db1b8af3371dc21c1fc5f918f193ef
- `analysis/data/Web_FS0056.png`: type excluded (.png) 40006 701c67dbb3a70a0655d42680106bbc47fc78bc988740b38acfa12616c642ec4f
- `analysis/data/Web_HH0009.png`: type excluded (.png) 35984 5bcce0c61da887cfcaa7cefe7b350a50598ef492caeebe913fc9457803d912ab
- `analysis/data/Web_HH0023.png`: type excluded (.png) 39852 4ead0726a4b88980a9b279b89bcc6637887833ae7c4605cae488827c670acac0
- `analysis/data/Web_HH0024.png`: type excluded (.png) 38934 9e14f72938f14340a475703dd33e3a74463918414f85956faebcb9852e98cff7
- `analysis/data/Web_RMSFD002.png`: type excluded (.png) 34468 78d961ef793fd82341abc742582039df0f2b539cc58b4b73baae5c0bd298f1f0
- `deliver/analysis/compare.png`: type excluded (.png) 311423 b40e53c5a3c1922989fdfec38e30b697287d46ef2db1efc17e228935e9b15044
- `deliver/analysis/references.png`: type excluded (.png) 207919 d91611894e7c02f2dc7daa7ca4f0561389cfef25ebe0050bb5d26d955ad0138e
- `deliver/analysis/data/AUV_FS0056.npz`: array over limit 207224 92d5b3abe48d932723821ef33cc817e45c3ceea5fd842f81491a1ae00a769c4a
- `deliver/analysis/data/DT_FD0078.npz`: array over limit 206065 5c86f6aa85fcf006b4601e0a88f71d9a96a8e3d1a255dccb1fec3fec3929d9d1
- `deliver/analysis/data/DT_FE0086.npz`: array over limit 230408 b2dfa784569c23113df6726efbbec0f654a144ce3b0f4a483caaf728ffb82f09
- `deliver/analysis/data/DT_FE0116.npz`: array over limit 231658 50b050788a85d82b8d2788a3425538a7fe122c38162b2bff78b22a582e805e24
- `deliver/analysis/data/DT_FE0150.npz`: array over limit 217651 49f943fc18249e6b87c39d42220da14a88aad350e633769924166c2c2403d2e8
- `deliver/analysis/data/DT_FE0152.npz`: array over limit 216839 fd7dc4b2f7b413af1ee8609c9978943eb8689ccc93632016e290b1108ed0304c
- `deliver/analysis/data/DT_FS0056.npz`: array over limit 223330 4c9ea2681ef72c8472855795b114b44f1b691ed871f591b6f08f9336fcae11da
- `deliver/analysis/data/FE0152_sidescan.jpg`: type excluded (.jpg) 629903 45e81ef1a22783ccedf7739a80f3c5439b7d9598bd856b7c202cc8c6827716a8
- `deliver/analysis/data/Web_FD0003.png`: type excluded (.png) 37734 1cc89e04579931253cbb929e91da1e45325a4d05be8e83ebdf2ae6cfe1b31f23
- `deliver/analysis/data/Web_FD0006.png`: type excluded (.png) 32196 2d8c81c032e6853eddfa7a9e87001c760a8f7ca1f9fac41bb08bccde572d1b0f
- `deliver/analysis/data/Web_FD0146.png`: type excluded (.png) 34522 650c721ac8c2ce6ce60baa7e4aec07e4d6e50a675c393555be787d1d840434dd
- `deliver/analysis/data/Web_FD0151.png`: type excluded (.png) 37069 521e7578dedc015c86b1aaa216e3917a5150b92615cc513c78a801c946809e54
- `deliver/analysis/data/Web_FD0215.png`: type excluded (.png) 39818 4e9da964ec9e9cb25306accd38944fe9ae0ce04d8cb3aadf8da0aa0ceef0548c
- `deliver/analysis/data/Web_FD0268.png`: type excluded (.png) 31622 165f683116b96f6a467ee55764833dbea02d99b25079d2171cf66ecfd3b712c9
- `deliver/analysis/data/Web_FD0289.png`: type excluded (.png) 45158 e007a01f07bc62defc58144ef6cc9dd5715e433a315b137b5a354abf526ae9b8
- `deliver/analysis/data/Web_FD0292.png`: type excluded (.png) 32829 3135719a57d9f4e36b377bcc32a13762cc72e5381a8e0b27be9ed3943211d4e0
- `deliver/analysis/data/Web_FD0302.png`: type excluded (.png) 34694 7139fb82d3042429f3a8f413576e7c347680c4ef769e9b298a9020dea7e555f0
- `deliver/analysis/data/Web_FD0309.png`: type excluded (.png) 32541 6ae96af0e3d857840f7c377d650a962dfb20cc6d369ed02ff1bd96f14db4fa63
- `deliver/analysis/data/Web_FD0310.png`: type excluded (.png) 32124 08828358e26c2a55cf3a20c710180e238cef4499f92b6d3ce7e1560f31659bb9
- `deliver/analysis/data/Web_FE0002.png`: type excluded (.png) 37098 8e063e972209a6121add6f9baed0e7705dbc600937fdbe5ee4ead078f9c88a65
- `deliver/analysis/data/Web_FE0005.png`: type excluded (.png) 31907 01cb3ffb4edfbec261754769d59b8776898eddd68fcec9c0bbd189bd74f2e61c
- `deliver/analysis/data/Web_FE0013.png`: type excluded (.png) 34828 0588078b93b7784d97c78d7d94c4be0c98bf67c46a40e1361b15b0b865f42e6f
- `deliver/analysis/data/Web_FE0019.png`: type excluded (.png) 35085 24c61d9d80ec0d94510909d545ec13db2e6e93d82e623d5ae6b827b0bfd176f1
- `deliver/analysis/data/Web_FE0072.png`: type excluded (.png) 40536 29b2c7525c91004e2b16fa04c938f8ca6bbcae9d9b6205248b7d167e4c22d41e
- `deliver/analysis/data/Web_FE0086.png`: type excluded (.png) 36036 959169eb79833c13e046907928e355fe5e4ab75de47db7b4011caa4eea7c03b5
- `deliver/analysis/data/Web_FE0090.png`: type excluded (.png) 33290 bd86bb0fb817b407a7364d32f47f377954caee141d9e63b4d5ccc1f1c3ca12b9
- `deliver/analysis/data/Web_FE0104.png`: type excluded (.png) 43548 db008db528c01a1ac9a3805527ae917642d33794d0f3d03fe63d9b99d7374d3b
- `deliver/analysis/data/Web_FE0115.png`: type excluded (.png) 37806 6ae99283cc0a4e6d47a6f43ed1dbfb59e431e684da966e53fa50311dd0112e26
- `deliver/analysis/data/Web_FE0130.png`: type excluded (.png) 39582 69279c6e3849e39a1f87019e43c72cb1aa7097009cdf05f60a5bb7575a633eda
- `deliver/analysis/data/Web_FE0133.png`: type excluded (.png) 37232 50a80ee35901851abb89ac7918e6fa3ba90f5330d790fffe51ac52d823b06f8e
- `deliver/analysis/data/Web_FE0150.png`: type excluded (.png) 34884 ef0d5cdf372810cb6fcc30cdbd2c1808a9e37c8736a91aa8b577edf062bb2ba2
- `deliver/analysis/data/Web_FE0152.png`: type excluded (.png) 34522 650c721ac8c2ce6ce60baa7e4aec07e4d6e50a675c393555be787d1d840434dd
- `deliver/analysis/data/Web_FE0154.png`: type excluded (.png) 38965 c75246589604eafd088154c5f0cc96a3a516f09432388ee8514065adf2cd69d3
- `deliver/analysis/data/Web_FE0194.png`: type excluded (.png) 190 d552c30f8749456358134eaf67f0b14a189c476a18787082c3299b945d2562a6
- `deliver/analysis/data/Web_FE0196.png`: type excluded (.png) 103040 e921fb8a712c5bf19cadadec383f2bfe09db1b8af3371dc21c1fc5f918f193ef
- `deliver/analysis/data/Web_FS0056.png`: type excluded (.png) 40006 701c67dbb3a70a0655d42680106bbc47fc78bc988740b38acfa12616c642ec4f
- `deliver/analysis/data/Web_HH0009.png`: type excluded (.png) 35984 5bcce0c61da887cfcaa7cefe7b350a50598ef492caeebe913fc9457803d912ab
- `deliver/analysis/data/Web_HH0023.png`: type excluded (.png) 39852 4ead0726a4b88980a9b279b89bcc6637887833ae7c4605cae488827c670acac0
- `deliver/analysis/data/Web_HH0024.png`: type excluded (.png) 38934 9e14f72938f14340a475703dd33e3a74463918414f85956faebcb9852e98cff7
- `deliver/analysis/data/Web_RMSFD002.png`: type excluded (.png) 34468 78d961ef793fd82341abc742582039df0f2b539cc58b4b73baae5c0bd298f1f0
- `check/analysis/compare.png`: type excluded (.png) 311423 b40e53c5a3c1922989fdfec38e30b697287d46ef2db1efc17e228935e9b15044
- `check/analysis/references.png`: type excluded (.png) 207919 d91611894e7c02f2dc7daa7ca4f0561389cfef25ebe0050bb5d26d955ad0138e
- `check/analysis/data/AUV_FS0056.npz`: array over limit 207224 92d5b3abe48d932723821ef33cc817e45c3ceea5fd842f81491a1ae00a769c4a
- `check/analysis/data/DT_FD0078.npz`: array over limit 206065 5c86f6aa85fcf006b4601e0a88f71d9a96a8e3d1a255dccb1fec3fec3929d9d1
- `check/analysis/data/DT_FE0086.npz`: array over limit 230408 b2dfa784569c23113df6726efbbec0f654a144ce3b0f4a483caaf728ffb82f09
- `check/analysis/data/DT_FE0116.npz`: array over limit 231658 50b050788a85d82b8d2788a3425538a7fe122c38162b2bff78b22a582e805e24
- `check/analysis/data/DT_FE0150.npz`: array over limit 217651 49f943fc18249e6b87c39d42220da14a88aad350e633769924166c2c2403d2e8
- `check/analysis/data/DT_FE0152.npz`: array over limit 216839 fd7dc4b2f7b413af1ee8609c9978943eb8689ccc93632016e290b1108ed0304c
- `check/analysis/data/DT_FS0056.npz`: array over limit 223330 4c9ea2681ef72c8472855795b114b44f1b691ed871f591b6f08f9336fcae11da
- `check/analysis/data/FE0152_sidescan.jpg`: type excluded (.jpg) 629903 45e81ef1a22783ccedf7739a80f3c5439b7d9598bd856b7c202cc8c6827716a8
- `check/analysis/data/Web_FD0003.png`: type excluded (.png) 37734 1cc89e04579931253cbb929e91da1e45325a4d05be8e83ebdf2ae6cfe1b31f23
- `check/analysis/data/Web_FD0006.png`: type excluded (.png) 32196 2d8c81c032e6853eddfa7a9e87001c760a8f7ca1f9fac41bb08bccde572d1b0f
- `check/analysis/data/Web_FD0146.png`: type excluded (.png) 34522 650c721ac8c2ce6ce60baa7e4aec07e4d6e50a675c393555be787d1d840434dd
- `check/analysis/data/Web_FD0151.png`: type excluded (.png) 37069 521e7578dedc015c86b1aaa216e3917a5150b92615cc513c78a801c946809e54
- `check/analysis/data/Web_FD0215.png`: type excluded (.png) 39818 4e9da964ec9e9cb25306accd38944fe9ae0ce04d8cb3aadf8da0aa0ceef0548c
- `check/analysis/data/Web_FD0268.png`: type excluded (.png) 31622 165f683116b96f6a467ee55764833dbea02d99b25079d2171cf66ecfd3b712c9
- `check/analysis/data/Web_FD0289.png`: type excluded (.png) 45158 e007a01f07bc62defc58144ef6cc9dd5715e433a315b137b5a354abf526ae9b8
- `check/analysis/data/Web_FD0292.png`: type excluded (.png) 32829 3135719a57d9f4e36b377bcc32a13762cc72e5381a8e0b27be9ed3943211d4e0
- `check/analysis/data/Web_FD0302.png`: type excluded (.png) 34694 7139fb82d3042429f3a8f413576e7c347680c4ef769e9b298a9020dea7e555f0
- `check/analysis/data/Web_FD0309.png`: type excluded (.png) 32541 6ae96af0e3d857840f7c377d650a962dfb20cc6d369ed02ff1bd96f14db4fa63
- `check/analysis/data/Web_FD0310.png`: type excluded (.png) 32124 08828358e26c2a55cf3a20c710180e238cef4499f92b6d3ce7e1560f31659bb9
- `check/analysis/data/Web_FE0002.png`: type excluded (.png) 37098 8e063e972209a6121add6f9baed0e7705dbc600937fdbe5ee4ead078f9c88a65
- `check/analysis/data/Web_FE0005.png`: type excluded (.png) 31907 01cb3ffb4edfbec261754769d59b8776898eddd68fcec9c0bbd189bd74f2e61c
- `check/analysis/data/Web_FE0013.png`: type excluded (.png) 34828 0588078b93b7784d97c78d7d94c4be0c98bf67c46a40e1361b15b0b865f42e6f
- `check/analysis/data/Web_FE0019.png`: type excluded (.png) 35085 24c61d9d80ec0d94510909d545ec13db2e6e93d82e623d5ae6b827b0bfd176f1
- `check/analysis/data/Web_FE0072.png`: type excluded (.png) 40536 29b2c7525c91004e2b16fa04c938f8ca6bbcae9d9b6205248b7d167e4c22d41e
- `check/analysis/data/Web_FE0086.png`: type excluded (.png) 36036 959169eb79833c13e046907928e355fe5e4ab75de47db7b4011caa4eea7c03b5
- `check/analysis/data/Web_FE0090.png`: type excluded (.png) 33290 bd86bb0fb817b407a7364d32f47f377954caee141d9e63b4d5ccc1f1c3ca12b9
- `check/analysis/data/Web_FE0104.png`: type excluded (.png) 43548 db008db528c01a1ac9a3805527ae917642d33794d0f3d03fe63d9b99d7374d3b
- `check/analysis/data/Web_FE0115.png`: type excluded (.png) 37806 6ae99283cc0a4e6d47a6f43ed1dbfb59e431e684da966e53fa50311dd0112e26
- `check/analysis/data/Web_FE0130.png`: type excluded (.png) 39582 69279c6e3849e39a1f87019e43c72cb1aa7097009cdf05f60a5bb7575a633eda
- `check/analysis/data/Web_FE0133.png`: type excluded (.png) 37232 50a80ee35901851abb89ac7918e6fa3ba90f5330d790fffe51ac52d823b06f8e
- `check/analysis/data/Web_FE0150.png`: type excluded (.png) 34884 ef0d5cdf372810cb6fcc30cdbd2c1808a9e37c8736a91aa8b577edf062bb2ba2
- `check/analysis/data/Web_FE0152.png`: type excluded (.png) 34522 650c721ac8c2ce6ce60baa7e4aec07e4d6e50a675c393555be787d1d840434dd
- `check/analysis/data/Web_FE0154.png`: type excluded (.png) 38965 c75246589604eafd088154c5f0cc96a3a516f09432388ee8514065adf2cd69d3
- `check/analysis/data/Web_FE0194.png`: type excluded (.png) 190 d552c30f8749456358134eaf67f0b14a189c476a18787082c3299b945d2562a6
- `check/analysis/data/Web_FE0196.png`: type excluded (.png) 103040 e921fb8a712c5bf19cadadec383f2bfe09db1b8af3371dc21c1fc5f918f193ef
- `check/analysis/data/Web_FS0056.png`: type excluded (.png) 40006 701c67dbb3a70a0655d42680106bbc47fc78bc988740b38acfa12616c642ec4f
- `check/analysis/data/Web_HH0009.png`: type excluded (.png) 35984 5bcce0c61da887cfcaa7cefe7b350a50598ef492caeebe913fc9457803d912ab
- `check/analysis/data/Web_HH0023.png`: type excluded (.png) 39852 4ead0726a4b88980a9b279b89bcc6637887833ae7c4605cae488827c670acac0
- `check/analysis/data/Web_HH0024.png`: type excluded (.png) 38934 9e14f72938f14340a475703dd33e3a74463918414f85956faebcb9852e98cff7
- `check/analysis/data/Web_RMSFD002.png`: type excluded (.png) 34468 78d961ef793fd82341abc742582039df0f2b539cc58b4b73baae5c0bd298f1f0

`SHA256SUMS`: 84 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Line endings: the copy the referee saw had CRLF converted to LF by a staging bug (the referee flagged that this breaks checksums). The files published here keep Codex's original bytes.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
