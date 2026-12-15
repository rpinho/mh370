# Referee record: seabed

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Which apparent gaps inside arniXIII's model core survive GA, WFS and OI coverage checks?
* Headline: The western gap (35.70°S 91.24°E) has the most clearance (6.68 km); the SE gap is more robust to widening the OI boundary. Neither is evidence of the aircraft.
* Numbers rerun: No script rerunnable (TIFFs, `dist*.npz` and `../mh370/*.geojson` absent). DHJ/GoPhoenix WFS distances for all 14 `extra.csv` points recomputed: match to 4 dp. Stress and compare tables consistent
* Referee notes: **Cross-study conflict not in the report:** north/`later.csv` puts W and SE 7.8 and 4.6 km *inside* the traced 2018 Site 1, against 6.7 and 44.5 km *outside* here. The SE robustness claim holds only under the arniXIII reconstruction

## Referee detail

- **Rerun:** none possible. The TIFF hashes in `_STAGING.txt` equal those hard-coded at `replay.py:15`. WFS distances for all 14 points recomputed from `dh.geojson` and `ph.geojson` match `extra.csv` to 4 dp.
- **Consistency:**
  - `compare.csv` and the global and area stress tables match: 6.68 / 5.88 / 5.68 / 5.68 km; +5 km tie 5.676 vs 5.673.
  - 508,464 samples = 321 × 36 × 44.
  - SE envelope distance 44.49 km.
  - Vessel-track figures match.
- **Caveats:**
  - **Cross-study conflict:** north's traced Site 1 (`north/later.csv`) puts W and SE *inside* the 2018 outline by 7.83 and 4.58 km. This report puts them *outside* the reconstructed envelope by 6.69 and 44.49 km. The SE "less sensitive to widening" claim holds only under the arniXIII reconstruction, and the 0–10 km stress test does not span this ~49 km disagreement. The report must state this.
  - The core area (5,237 km²) and the "top in ≥12/16 runs" assertion (`globalcheck.py:12`) are unverifiable here.
  - `inputs.py`, `atsb.py` and `captions.py` are unused third-party files (`captions.py` fetches from an unpinned `main`).
  - Point E has DHJ = 0 at the point itself (disclosed).

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `__pycache__/`: excluded dir (vendored/cache/git/raw)  
- `0.tif`: type excluded (.tif) 17185369 d854b4cfb5798cadd5a9e0199bb894d71a066828a0b3362763de2b568e4f0f4c
- `1.tif`: type excluded (.tif) 61147409 b00de9db142c1257d474b90d79b5e126a6a42474a5d4834f2b88a84f74505452
- `2.tif`: type excluded (.tif) 9108539 648507251b2136237f7cd07662b0a5e258a6a85648665316671d1671be12c963
- `3.tif`: type excluded (.tif) 13937261 22c3bb0ee5ff88df540066865207746b5efb54af80f48d595a49a94d23c426d8
- `MH370-survey.zip`: type excluded (.zip) 115091 db30f63dc98b21e8b83e423789fb48cc602f4d7ad2c4b0b46983fa156c6b7408
- `acquisition.js`: type excluded (.js) 1958 4c3f4c8e68b38ce29c6eae590a3045f56949f75e857eb59b3553e96f39205ea2
- `areas3.js`: type excluded (.js) 37814 cc0f09f3c4b62f4d2916c18de39351fab27d2399a45f4792ae278ec6a96c0bf2
- `capabilities.xml`: type excluded (.xml) 1694408 0654cb4cf7d9547f3ba3569f4e98f1d73517da469e238aac0eb9a5ea752990f4
- `center_au_1440.png`: type excluded (.png) 460 c258b75d535afd97f487fb35fd8d4175eb4a3c66be2d94175f74eb14e52f1b80
- `center_dh_1440.png`: type excluded (.png) 431 f5824499807fb36932d7ae62f582f6a6c1e53b21989d8ba2dd0257b267ed9683
- `center_dt_1440.png`: type excluded (.png) 439 1d5561b58723c2d180026fbb879d8895c873701660c2b6b50d99265cc5e7ab2c
- `center_ph_1440.png`: type excluded (.png) 437 06a25b15c1cb23c7b80bdf92c04a348b02a671436355c18e723d132d2166698d
- `coverage.png`: type excluded (.png) 98342 800de29a62b29fb963b1334bc25f4b01e4374986edcc310c914a9af2ff478069
- `dist.npz`: array over limit 28475430 056dbebe3b14d4a77951b72348ecc159821e2aba1429d868dc3a60320c37093c
- `dist_wfs.npz`: array over limit 28475430 5eabd47001cdcd6961d5efc02dcef376026df83b2fc45fab03632badfc13fab2
- `dt.geojson`: over 500 KB 6600246 3d850cc9a7843963d2e27cc7c71f2f0e0b1837c9f6d840480e4ef15a766bfe73
- `east_au_1440.png`: type excluded (.png) 460 c258b75d535afd97f487fb35fd8d4175eb4a3c66be2d94175f74eb14e52f1b80
- `east_dh_1440.png`: type excluded (.png) 431 f5824499807fb36932d7ae62f582f6a6c1e53b21989d8ba2dd0257b267ed9683
- `east_dt_1440.png`: type excluded (.png) 439 1d5561b58723c2d180026fbb879d8895c873701660c2b6b50d99265cc5e7ab2c
- `east_ph_1440.png`: type excluded (.png) 437 06a25b15c1cb23c7b80bdf92c04a348b02a671436355c18e723d132d2166698d
- `ga2`: type excluded (noext) 10017 e9a1993ba550b601694d06463719c596bfea27ab5cd3bbb8470f49c045c611ec
- `ga3`: type excluded (noext) 9831 204314acc982c2aac18a9b590b039be6fd3f40c1ca85c3c23dc77391cb466499
- `phase1.js`: type excluded (.js) 32928 54efcdc5e6196da3f618d0dc9ac1cef87d7347241d618d9da2f3d8751918d40a
- `phase2.js`: type excluded (.js) 46550 e2dc0a50476bb3a7fcb68132ec3152c4e09a2801ee2cd0dba65a6629200430a5
- `phase3.js`: type excluded (.js) 49852 474a90f05801bc7d06c54168ede7bb2eb1817915daa37e9b384e4fa1910fd4a9
- `sc1.js`: type excluded (.js) 22400 9f31099ff4aa7a3f24b0f856f0cd7caf12098b15803161db592a8e668625fde4
- `sc2.js`: type excluded (.js) 52331 a292b95a9aa9cb7c6dbb94c4f1987ccc05eba228a9215ebed24de4bbfb15b1c9
- `sc3.js`: type excluded (.js) 55878 9f953f670222b5bca755f5fc2a6c6a9d1d9c5e0c762145d4e9c7b64a93ccec04
- `sc4.js`: type excluded (.js) 52649 e3611f100979cd094095e75c9a519a101abefe61314c8e3221a5608e2eb4e233
- `scoped.xml`: type excluded (.xml) 1687524 dac0c6ac2f5e34b50004b3dc34344004887b4cbc3ac966e6689e9ff6a5868482
- `thumb.png`: type excluded (.png) 109523 e581aecbb18c51b4e52616ad740b393ac0f47d4de83ad45e974e81dfa34a5f68
- `viewer.html`: type excluded (.html) 10017 e9a1993ba550b601694d06463719c596bfea27ab5cd3bbb8470f49c045c611ec
- `west_au_1440.png`: type excluded (.png) 460 c258b75d535afd97f487fb35fd8d4175eb4a3c66be2d94175f74eb14e52f1b80
- `west_dh_1440.png`: type excluded (.png) 431 f5824499807fb36932d7ae62f582f6a6c1e53b21989d8ba2dd0257b267ed9683
- `west_dt_1440.png`: type excluded (.png) 439 1d5561b58723c2d180026fbb879d8895c873701660c2b6b50d99265cc5e7ab2c
- `west_ph_1440.png`: type excluded (.png) 437 06a25b15c1cb23c7b80bdf92c04a348b02a671436355c18e723d132d2166698d
- `parts/0-30`: type excluded (noext) 30 92ea6ca9b5d5318b2857560e2291b1c6a90595174355a7090768e147b99259cc
- `parts/30-92`: type excluded (noext) 62 c99eddf43875132be2e558e4df06b6a4176d6754eb59d07eae1a04582634505d
- `parts/4911292289-4911292446`: type excluded (noext) 157 4292a76bee78be6f04f852557391848d61476c8256704fd346409ac022785074
- `parts/4911292426-4911292446`: type excluded (noext) 20 7a9a891c50f78a544854c3d77f72447325626846e11eb00258d65b80993522f3
- `parts/4911292446-4911292468`: type excluded (noext) 22 7d68bf9ab6829a0fd0998330bf482e8ab62e47468e8a282a16a699adf675ae6f
- `parts/4911292468-4911292498`: type excluded (noext) 30 d149b44b364ffe69149ff4df3691984ae88e4635c4adc06cb9a0fb0bb01137ea
- `parts/4911292498-4911292538`: type excluded (noext) 40 5f72403932abbc072bfc2a38ffd6522ea1a35e187915054ce3fc4ecef2159dab
- `parts/4911292538-4913389690`: type excluded (noext) 2097152 3b5207f73f304c5c331fa274879dc45bf2cc67f7fa9be68147f459cf412b547e
- `parts/4911292538-4917583994`: type excluded (noext) 6291456 5edbe171ee6d6e6b0e264ef402f321e4ad2c7d2056719793ae6599fe8e547c02
- `parts/5073699403-5073699433`: type excluded (noext) 30 68e79dd6e92917d1adb56866671638e147a954644acb8df4aa8b0f679703b720
- `parts/5073699433-5073699484`: type excluded (noext) 51 4daf774f77537c07cb03598ddf05e004edd21db7aac387534f9be05315d7ff93
- `parts/5073699484-5075796636`: type excluded (noext) 2097152 8417d144d65606389a9ae23e1dbff7efe361c7857bcd8fc0cbf01017ee1f6508
- `parts/5073699484-5087330972`: type excluded (noext) 13631488 22a45446d6ebdaee08f08cfe206f5ca61ec899d8701348dfa854330ec4696976
- `parts/5741835430-5741835976`: type excluded (noext) 546 952cf6bdddd8bf11f1e821d28b0eba58f1c7852a6286edc9b80110a323506726
- `parts/5741835976-5741836032`: type excluded (noext) 56 f03ed4f5c5c990fd1255acf9b01a8ce5fd9cffb16eacf59a7d4f94493883c354
- `parts/5741836032-5741836052`: type excluded (noext) 20 358aa89e3dec0e60eb378d253f54c55cb685525c99acfb8bac8d3baf1f36bc78
- `parts/5741836052-5741836074`: type excluded (noext) 22 98517c81479d910d7b85dec4fc12731b96bbfe07bb9dd9e3613906260ca601d7
- `parts/714459444-714459474`: type excluded (noext) 30 e504d1fe3480b6abe002f4a968e8243de79e0820eba22f93d8728f98d57ce838
- `parts/714459474-714459515`: type excluded (noext) 41 52d9407dd77d9ec35379befce9a475773bf6d9d8d0c58be3086c31d8ee4bc6ad
- `parts/714459535-716556687`: type excluded (noext) 2097152 a8d251d04f352a5a126650e4107dd67427d7a4b2a0ca6bc23b075f570715a10f
- `parts/714459535-773179791`: type excluded (noext) 58720256 3c064613ff27df4e032c56a586fceec05009efaa9c10c0e7fb7a088f861bfb23
- `parts/92-14680156`: type excluded (noext) 14680064 0a55fd1f259396defbe5a48ad5b6f6e83f2fc2ec467411e5cb74cb4e9d0fd1a2
- `parts/92-2097244`: type excluded (noext) 2097152 f355dd9a812bafd4ab00cdcaa4f8f4cad87998eada8a24b79cb18abefc862419

Line endings: the copy the referee saw had CRLF converted to LF by a staging bug (the referee flagged that this breaks checksums). The files published here keep Codex's original bytes.

On 2026-12-15 a third party's commit-author email in `caption.json` (a saved GitHub API response) was replaced with `<email>`; `STAGING_CHANGES.tsv` lists both hashes.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
