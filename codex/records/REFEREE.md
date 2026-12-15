# Referee record: records

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Is the northern gap a terrain hole or a survey/product edge, and do public records show later coverage?
* Headline: It looks like a swath edge on gentle ground (no slope >10° within 1 km of A or B); it connects to the map edges; no later swath record found.
* Numbers rerun: `fine.py:analyze` reimplemented on `fine_A.npz`: all 18 A/B/C rows of `connectivity.csv` exact. TN364 distances and GoPhoenix numbers exact. Other scripts blocked (`window_*.npz` excluded)
* Referee notes: "Swath edge" and "diagonal strips" are interpretation drawn from the excluded `terrain.png`. The data support "connects to the map edges", not swath geometry as such

## Referee detail

- **Rerun:** `fine.py:analyze` reimplemented on `fine_A.npz` (hash OK) reproduces the 18 A/B/C rows of `connectivity.csv`. GoPhoenix (17,310.1 m; WFS 2,000.0 m) and TN364 distances (A 30.593 … SE 139.716 km) are exact.
- **Consistency:** the terrain table matches `terrain.csv` (maximum slope 7.11° at A and 8.97° at B; SE p95 27.58°). `deliver/REPORT.md` is identical to `REPORT.md`.
- **Caveats:**
  - "Edge of a swath" and "diagonal strips" are interpretation based on the excluded `terrain.png`. The numbers support only "connects to the map edges, gentle slopes".
  - The `meta.xml` link is broken in the package.
  - The `test.py` → `plot.py` replay cannot run from what is staged.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `__pycache__/`: excluded dir (vendored/cache/git/raw)  
- `GA.zip`: type excluded (.zip) 202911079 17b310edaf77859159947b8791bacd39e547246a5b3db2e7398d6f53b3b7480c
- `fine_SE.npz`: array over limit 30368 f66eb05001ce8ede22ffdd0746abd5ae5800810463259ceba4fb1e26bcc71c43
- `fine_W.npz`: array over limit 16739 9e4330454a8c5fe052b416f190806f0e80d8211601c1d9ef9c39873c73178a4d
- `grid.tif`: type excluded (.tif) 207058753 247f4be9f1044eb1ca9305369fc117be9ab9f375632f2772c3af788c1794094e
- `listing`: type excluded (noext) 141 71b4dd1b4c1e7bd8dd559205e6c8792bd2ad1999e9af5db2f94ab73fe2b1d3b0
- `meta.xml`: type excluded (.xml) 65874 65bcbcfa2a294052a8a5e7329006faab9eda782dea27e9cffa4e9be3378975ca
- `preview.png`: type excluded (.png) 661568 0292a510742864b8d1feed21425f70f2de32c8ca7fa30b384bc5af57ee3ff78c
- `probe.tif`: type excluded (.tif) 1048576 e54fbd27b6a1a86300b0173a45b1e61c6193352ee602b58a04052452058b0854
- `results`: type excluded (noext) 5215 3fc54a198b3ee0c09ab410f786f0926fe348ea327e6a27494f7e03cff42c997a
- `terrain.png`: type excluded (.png) 605301 4e97ddc11623ca609e01ef0b8cb8fe377d0d43d5fec57fa1dfc3eba228aadfd9
- `wcs.xml`: type excluded (.xml) 637449 12bcd0628a37393ea0a23dae47e0a3664691a5fdc90eb108154ae0af63c2899b
- `window_A.npz`: array over limit 1065544 daac1b95d9f07bf88be0029a4cc951960663e5391179c1b884e597f816f84726
- `window_SE.npz`: array over limit 1048057 b74c86b1c13de7342c8833fe9cf1678b6e57bdd4397471351d57c5b93b301fa8
- `window_W.npz`: array over limit 969387 ec905dfcfe7e2e6b06a38a75d68925c1024ac63f90341845145bb903931e1923
- `deliver/__pycache__/`: excluded dir (vendored/cache/git/raw)  
- `deliver/fine_A.npz`: array over limit 42269 c9083568e3e9cff9425f0d3938f81c06213abcf4f0459622025bd42509baf3ab
- `deliver/fine_SE.npz`: array over limit 30368 f66eb05001ce8ede22ffdd0746abd5ae5800810463259ceba4fb1e26bcc71c43
- `deliver/fine_W.npz`: array over limit 16739 9e4330454a8c5fe052b416f190806f0e80d8211601c1d9ef9c39873c73178a4d
- `deliver/meta.xml`: type excluded (.xml) 65874 65bcbcfa2a294052a8a5e7329006faab9eda782dea27e9cffa4e9be3378975ca
- `deliver/terrain.png`: type excluded (.png) 605301 4e97ddc11623ca609e01ef0b8cb8fe377d0d43d5fec57fa1dfc3eba228aadfd9
- `deliver/window_A.npz`: array over limit 1065544 daac1b95d9f07bf88be0029a4cc951960663e5391179c1b884e597f816f84726
- `deliver/window_SE.npz`: array over limit 1048057 b74c86b1c13de7342c8833fe9cf1678b6e57bdd4397471351d57c5b93b301fa8
- `deliver/window_W.npz`: array over limit 969387 ec905dfcfe7e2e6b06a38a75d68925c1024ac63f90341845145bb903931e1923
- `parts/0-30`: type excluded (noext) 30 2d3326765746bcb296d8a3517363e5de5fa71045f5f7d6990216a75d1f423e67
- `parts/202910785-202910815`: type excluded (noext) 30 c350479db0110b597a28a26e8f942cc4e057ea3d0f0fc5a75b7e05f12aba4f34
- `parts/202910815-202910827`: type excluded (noext) 12 b1585833ac222cb47963e9b149971b827ebcdfe74d296b4767e96edc9c8a5550
- `parts/202910827-202910875`: type excluded (noext) 48 275c92f09c56b6a9a6ff5788473864600b8c44f340eb59068f5deb6a2a542019
- `parts/202910891-202911057`: type excluded (noext) 166 7c6ceaf5db2bafa4b314d36ce71d578a414ef84062007795a1dce2af7b99ba73
- `parts/202911037-202911057`: type excluded (noext) 20 5dbd0cdce8d14ac8fa4e72637c8639b35b00c200fb45c084d125c6d760cb1268
- `parts/202911057-202911079`: type excluded (noext) 22 769cf581f17cc5c1b0dd28d51672953428d06598e70999b6a0b9d670128e4eb6
- `parts/30-92`: type excluded (noext) 62 bb502e091beed44013b4a15b6d3f462a89151e8009d77cd250b1c1347ddd570c
- `parts/92-1048668`: type excluded (noext) 1048576 ca4d448ba7b8a41a3c3cd74300bdf3e17410aa5c3f8631630c0734b05201df39

`SHA256SUMS`: 8 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Line endings: the copy the referee saw had CRLF converted to LF by a staging bug (the referee flagged that this breaks checksums). The files published here keep Codex's original bytes.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
