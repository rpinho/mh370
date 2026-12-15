# Referee record: north

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Are three northern points clear of native Phase 2 imagery and later searches, and which should be requested first?
* Headline: Point A first (~2.00 km from the nearest Deep Tow pixel); B 0.97 km; C 2.18 km but only 1.58 km beyond the traced Site 1. Screening only.
* Numbers rerun: Scripts blocked (TIFFs and native npz excluded; shapely). `later.csv` distances and AIS proximities (335 fixes) recomputed exactly. From `extra.npz`, C nearest pixel 2183.26 m matches `replay.log`
* Referee notes: Omits that A, B and C lie inside "left to search in OI's area" (`remaining` < 0). Omits a 2.33 km clearance point inside the GoPhoenix box. The A-vs-C margin (1.58 km) is close to the tracing RMS (~1.2 km), as the report says

## Referee detail

- **Rerun:** `later.py` exited on the missing shapely. Independent recompute: `areas.geojson` and `ais.json` hashes match `replay.py:14`. All `later.csv` distances for A, B, C, W, SE and N1 are exact, as are AIS proximities (A 22.303, B 23.575, C 16.169 km). From `extra.npz`, C's nearest pixel is 2183.26 m, with 0 positive pixels within 2 km.
- **Consistency:** `native.csv` 2001.12 m and 973.74 m; CAPTION distances match `track.csv`.
- **Caveats:**
  - A, B and C all lie inside MH370 Map's "Left to search in OI's area" (`remaining` −2.00, −1.10, −1.58 km). The current contract may cover them, and the report omits this.
  - `replay.log` shows a larger clearance (2.33 km) inside the GoPhoenix box, where blank tiles are ambiguous. It is not mentioned.
  - The "Modeled 2025–26 edge" is an AIS-loitering proxy, not a swath record.
  - Ranking A over C rests on a 1.58 km margin against a ~1.2 km RMS tracing error (acknowledged).

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `__pycache__/`: excluded dir (vendored/cache/git/raw)  
- `0.tif`: type excluded (.tif) 17185369 d854b4cfb5798cadd5a9e0199bb894d71a066828a0b3362763de2b568e4f0f4c
- `1.tif`: type excluded (.tif) 61147409 b00de9db142c1257d474b90d79b5e126a6a42474a5d4834f2b88a84f74505452
- `2.tif`: type excluded (.tif) 9108539 648507251b2136237f7cd07662b0a5e258a6a85648665316671d1671be12c963
- `3.tif`: type excluded (.tif) 13937261 22c3bb0ee5ff88df540066865207746b5efb54af80f48d595a49a94d23c426d8
- `MH370-north.zip`: type excluded (.zip) 448048 625e07e4d5c37fe1922be107a92b10a16184a2596ac7556f4054d4ac1f1b79d1
- `armada.js`: type excluded (.js) 2541 9ec783ded25f22602c1af676e80f373427756e9ba29911b1b5b0d012dc2c9564
- `landing.html`: type excluded (.html) 53877 9ce3f49faf7a024492481eda8ec5a9cc3961b611171b4a529c345538a290cc00
- `native0.npz`: array over limit 24325 76f082d72b054d9def3bee16d0e7dee3ad2c0da9d6e43574929cc774344127b7
- `native1.npz`: array over limit 1229551 070d1d5aa85af91f5eb49283ccd3a39d463ed979173a3518db73b7c266f38b06
- `native2.npz`: array over limit 22885 c37ba9638bbffb17d25465a925f904ac1094e44e6bb5e23b137c0579f9de3ea7
- `native3.npz`: array over limit 17406 266c4124cd8c6da24f6ec6a96b1b299ffab611fe931f070b2cc77b4fd846395b
- `north.png`: type excluded (.png) 447681 8546e23fae0ccbcf964436251c48f8b50f3ebcaff4c3e23965abf8c5c3a6f56c
- `phase1.js`: type excluded (.js) 32928 54efcdc5e6196da3f618d0dc9ac1cef87d7347241d618d9da2f3d8751918d40a
- `phase2.js`: type excluded (.js) 46550 e2dc0a50476bb3a7fcb68132ec3152c4e09a2801ee2cd0dba65a6629200430a5
- `phase3.js`: type excluded (.js) 49852 474a90f05801bc7d06c54168ede7bb2eb1817915daa37e9b384e4fa1910fd4a9
- `sc1.js`: type excluded (.js) 22400 9f31099ff4aa7a3f24b0f856f0cd7caf12098b15803161db592a8e668625fde4
- `sc2.js`: type excluded (.js) 52331 a292b95a9aa9cb7c6dbb94c4f1987ccc05eba228a9215ebed24de4bbfb15b1c9
- `sc3.js`: type excluded (.js) 55878 9f953f670222b5bca755f5fc2a6c6a9d1d9c5e0c762145d4e9c7b64a93ccec04
- `sc4.js`: type excluded (.js) 52649 e3611f100979cd094095e75c9a519a101abefe61314c8e3221a5608e2eb4e233
- `ship.html`: type excluded (.html) 29858 b93b5c40883b5b90bc126b0d005dc9c756f010f9ad8eb541e69a38d8d49a4a4d
- `thumb.png`: type excluded (.png) 119059 f35f96bdf51ef423107f4373e5b2267173237a7a81ebfdbdbb1f848ebe11aad6
- `track.html`: type excluded (.html) 26529 b6cf27a14c200487dfc723a960e690bb33ddca86920ba296fdc87297238174d3
- `parts/1729459444-1750459444`: type excluded (noext) 21000000 f2f88ef383c8c05499c401b4e79e662b6edf9a7fac8da12d646a01b3ab018768
- `parts/1741459444-1762459444`: type excluded (noext) 21000000 a88f55425a9940ae816a3bfe3d26ab5681a166bf650587a20179aba74ea6831a
- `parts/1754459444-1776459444`: type excluded (noext) 22000000 7bfb3baaff60e9c4da99b2da0179e525cfe47bb8cc161c5cebd3105abc6ebd80
- `parts/204000000-222000000`: type excluded (noext) 18000000 6c65c76219ab622f3ef66da097471c18590bf99ab2cc222a1b1e9e3708ae8012
- `parts/216000000-237000000`: type excluded (noext) 21000000 2f7f3bddd2b469e6228ea3343f4a6f98c29f0f1ca2e91bd611a23bb1822f1a92
- `parts/3180000000-3186000000`: type excluded (noext) 6000000 67f763f66d0e5673c90780c08d02bc4461088f48e33a1480362639ea76fe1c9c
- `parts/3181601637-3186601637`: type excluded (noext) 5000000 94238d10999900c7179087e7f890445396ff69b343b1e4cd303d794922a18e57
- `parts/3200407733-3205407733`: type excluded (noext) 5000000 2f9d793414ff3d3f2865cb84d61d0eef372f5052edba4649161039fddb9d6da4
- `parts/3219256752-3224256752`: type excluded (noext) 5000000 071e2db9ffe5716ff8f049c7b6c935493e69088c25c2f305a376e72f1227e84f
- `parts/3238486151-3243486151`: type excluded (noext) 5000000 439c5e538e54a4b6ce6ff81c5ffb3fbdf44392db9adcb46fc4a72a202b44fc73
- `parts/3257627689-3262627689`: type excluded (noext) 5000000 d535f0e3b474b9355fa391cee8a0545b3b8a10a005b6c0b3dff6160c35c2e4d0
- `parts/3276994392-3281994392`: type excluded (noext) 5000000 fe1d013b5dc5d791a6a6bdd69c2677f678ea50ae61cc9615a661d2199bd5c5ea
- `parts/3296181251-3301181251`: type excluded (noext) 5000000 b8b0f569d018c6f27bde9ff6e3283b23b1fd30cf897e8b4f8b384636e6f27577
- `parts/3315732757-3320732757`: type excluded (noext) 5000000 c96d404c35601a75657da9fcf4f3e51f103e9bfbbbc7863cb56a8600a4f87ae0
- `parts/3335143448-3340143448`: type excluded (noext) 5000000 6992c6fbeff31b5a2b3ad58e9a429fa96043eb9b83d4b86ad3b41c835b96abd8
- `parts/3354787292-3359787292`: type excluded (noext) 5000000 5a1b0a8b614845f6ca86fd40f4c8a3cabaf331d926935cc2daf2634940bed7e7
- `parts/3374337529-3379337529`: type excluded (noext) 5000000 3b9423a250385c1c52eadc38c087be66250843438ddad83e555740c2a6bd5545
- `parts/3394389260-3399389260`: type excluded (noext) 5000000 9f91ef83041d4431a5c31ef57b83f4b3b49c312671aaa5acfa4169fea02b5fdb
- `parts/3400000000-3406000000`: type excluded (noext) 6000000 fd3393139f763b5057bc4e737f96f2d37b450094fd547e15490f5da74a6c669a
- `parts/3555000000-3561000000`: type excluded (noext) 6000000 82305bb2cf41648aa32ba9438021543fa2cc7b22eba7fc08fa1ea2ee9fab68bc
- `parts/3559800000-3565800000`: type excluded (noext) 6000000 7b5ac2b49435711726614427a91efd330dd6eb3d452885324c1f72de6a681f08
- `parts/3575000000-3581000000`: type excluded (noext) 6000000 fff9a8b41fe74a8e1ca20291b0c1e1de6975e065615d925261e189aa3073ec89
- `parts/3579800000-3585800000`: type excluded (noext) 6000000 d6b04a525eaf19ccfa3231d5c594adaf1c675301a48e654eaa086ca6b1ea3668
- `parts/428000000-436000000`: type excluded (noext) 8000000 03039669e73b5ad72651b3fb0aa365331b46f1fe0ca14246c2249eb0bee629ed
- `parts/428000000-444000000`: type excluded (noext) 16000000 63be17caefaeb6ae03b26e4c49266a71a5d760f515d75fffd0fc031728850337
- `parts/492000000-500000000`: type excluded (noext) 8000000 b194c5e599ae1a3ee1ec999bfb8eb2e1c90fc8d8f14287ebd4d081e9d6a93bc5
- `parts/4944292468-4964292468`: type excluded (noext) 20000000 d764921ffc1552cbf82f3aa1de7c8f3544eaadf5b4db531858c169e0ed8ced23
- `parts/4955292468-4971292468`: type excluded (noext) 16000000 2f2f4cbd709b14b67944ce4187b447c531421c750788dc282c80f207c1387f70
- `parts/5631699403-5657699403`: type excluded (noext) 26000000 c4dcd1695c202c19ac3232db55259666500a6feabac6584ff30c4bea5baae7b9
- `parts/5651699403-5681699403`: type excluded (noext) 30000000 8b132e75138617f4fef8597f75bf0c8bc385006643ae6ab5bb888d279cad888b
- `parts/5741835430-5741835976`: type excluded (noext) 546 952cf6bdddd8bf11f1e821d28b0eba58f1c7852a6286edc9b80110a323506726
- `parts/5741835976-5741836032`: type excluded (noext) 56 f03ed4f5c5c990fd1255acf9b01a8ce5fd9cffb16eacf59a7d4f94493883c354
- `parts/5741836032-5741836052`: type excluded (noext) 20 358aa89e3dec0e60eb378d253f54c55cb685525c99acfb8bac8d3baf1f36bc78
- `parts/5741836052-5741836074`: type excluded (noext) 22 98517c81479d910d7b85dec4fc12731b96bbfe07bb9dd9e3613906260ca601d7

Line endings: the copy the referee saw had CRLF converted to LF by a staging bug (the referee flagged that this breaks checksums). The files published here keep Codex's original bytes.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
