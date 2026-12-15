# Referee record: thermal1855

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Does the GIBS VIIRS I5 night display show thermal contrast at the reported light (5.36855°N, 94.12915°E) on 7 March 2014?
* Headline: No. The pixel and the fitted point sit in the same palette bin as the background (296.0–296.7 K), a 0 K difference. No cloud-top height within 4 km.
* Numbers rerun: Independent recompute from scores.csv: 0 K for both points, offsets 76/80 at least as cool and 71/80 at least as warm, 14 comparison dates, valid4 = 0. Everything matches.
* Referee notes: test.py cannot run (the tiles/ PNGs and XML are excluded). The test resolves only palette bins of about 0.6 K. 67 of 80 shifts also give exactly 0, so "all shifts had at least as much contrast" is true for any target at 0 and carries no information. There is no thermal positive control, only geometry checks.

## Referee detail

- **Claim vs files.** In scores.csv, 2014-03-07 shows pixel and fit in the 296.0–296.7 bin, background 296.35, point_diff = disk_diff = 0 and valid1 = valid4 = 0. Offsets: 76/80 are ≤0 and 71/80 are ≥0, matching the README. There are 14 other dates.
- **Caveats.**
  - The measurement is the palette-decoded display product, quantized at about 0.6 K, not radiances. "No distinct contrast" means "within one display bin."
  - 67 of 80 shifts are also exactly 0. "All shifts and dates had at least as much absolute contrast" is automatically true when the target is 0, so it says nothing.
  - The 4,096-point checks test only coordinate indexing. There is no planted thermal signal, so the sensitivity is unknown.
  - Missing cloud-top height is handled correctly as "unknown."
  - img1855 runs the same question at native resolution, and these two studies are not independent.
- **Rerun.** Not possible: the tiles/ PNGs and XML are excluded.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `tiles/h.xml`: type excluded (.xml) 29036 9f41891fc5fe2eecbbf21c0eea28d4378f674aca60a3d55340e40966c36d12c8
- `tiles/h2014-02-28.png`: type excluded (.png) 30894 e036fd620f7981c554d86909b3fa98454d1dada9b090eb2cffce67ce7d3f79c6
- `tiles/h2014-03-01.png`: type excluded (.png) 25609 6aa054c8b167005703b075c22f8348b75544b973aa695090d01d03c777856d4b
- `tiles/h2014-03-02.png`: type excluded (.png) 100108 63b0cf6bdbce9580e868958bfed974b5f73b8440a36579aa7466662cb3de12c0
- `tiles/h2014-03-03.png`: type excluded (.png) 136532 a85217d7997de519c5ead054cc844c70a786d85d1353890003538d67448e4e99
- `tiles/h2014-03-04.png`: type excluded (.png) 65133 f4c03789b0b7eb6b149ef62784fb830acc05cc3d2d804b62d22c38a496a1db82
- `tiles/h2014-03-05.png`: type excluded (.png) 27976 f7e911a65deb7750e0bf6a2767e728b980f207565f851bd190cb5df7dd7b7dd2
- `tiles/h2014-03-06.png`: type excluded (.png) 35066 b05162b7359329c05b7fcafce1be19ef362b3b5e19ff2bd0cfeb9edc0cbe7404
- `tiles/h2014-03-07.png`: type excluded (.png) 61298 1d40daaa22cb30b8211f1a3978408034ecee6b91dc2d108f472eef08ab7b197f
- `tiles/h2014-03-08.png`: type excluded (.png) 77236 89d7610a49f0a64995e58e5d3c9c876a2e2a9961f59bcbec3cfa6c0050814b55
- `tiles/h2014-03-09.png`: type excluded (.png) 47292 a551a1fd970d49651bfe1cf414e50c5a687526fbc893e340cdbeb704b4770a3a
- `tiles/h2014-03-10.png`: type excluded (.png) 21632 52252a18d943071f4906f2e0a1c9d988175e7d612c39eeb21e5c6a7a9338cf04
- `tiles/h2014-03-11.png`: type excluded (.png) 18179 8b512ce4d519a9cf9bf16450973dfc1abc3dbb84f705c1d56a60580278e9b2b3
- `tiles/h2014-03-12.png`: type excluded (.png) 31767 df0f074b8a4352f2f2b5d491f5937a4f61af30dc77d5eeeef4b29c5efa6e4501
- `tiles/h2014-03-13.png`: type excluded (.png) 48944 e9806dba972a764741fa47304647b46baa4d5bc9c042813af880e573459d14f9
- `tiles/h2014-03-14.png`: type excluded (.png) 36980 08e7f7155e2e70e767f39a1801e4920e374d0a7c02df109d9403b86b10af2d6e
- `tiles/i.xml`: type excluded (.xml) 49968 0b81d4e1d3d063be145a8a304b85ea4ff5c51bb910428dae4c50a71826715072
- `tiles/i2014-02-28.png`: type excluded (.png) 38968 87bca52ac64abf81590a978eb8319b0f9daf3a3d85842db76bf093e91d3cda1c
- `tiles/i2014-03-01.png`: type excluded (.png) 24526 1f3d661e96b05183e30b1d7e1f7d3be91e5a11078d2588ac1e9d6d2947a446d2
- `tiles/i2014-03-02.png`: type excluded (.png) 103785 efeb40ce3b71a98453c272133fd392960af85d9ab54c7b2f702f18ef0c307cc3
- `tiles/i2014-03-03.png`: type excluded (.png) 102325 ec090667fd16e6a6fc820910cc759677d65f357ef6a8a1c00de12a4baa1ce4e2
- `tiles/i2014-03-04.png`: type excluded (.png) 50630 bcd6908e472b56448fa53beb6bfec779da9d7c90f8ab78cbcdd9a2ae8711dfe8
- `tiles/i2014-03-05.png`: type excluded (.png) 61633 c217c9a79ffed41a51c09bc715ee7f24b2320ad505c15f88c19179935332e504
- `tiles/i2014-03-06.png`: type excluded (.png) 18021 e3757bc13f6fdc61c16537bb831bf7e89ceb579302507c66d2eab8c2563b1e98
- `tiles/i2014-03-07.png`: type excluded (.png) 24364 dd18a06524063da86caa621cd224c07e4ce9833cfcd1b130cc08c69495233c74
- `tiles/i2014-03-08.png`: type excluded (.png) 41046 998451f1098b292bc2657350741293d9849d7c99243330554fe5c06c960801d7
- `tiles/i2014-03-09.png`: type excluded (.png) 27222 cdf14bcdc738d873a3ad35875167c8805fbca7216a8948c7def2f12df05e2df0
- `tiles/i2014-03-10.png`: type excluded (.png) 20852 1df3b0d87dc6965c10375ee58f1a9914a58eca7fce6c7534fc0cbc9ffb925793
- `tiles/i2014-03-11.png`: type excluded (.png) 15483 9b43afaea220fa6c3ff720c15d425ea0c55931327781c8ecd5d96a1633bb6e39
- `tiles/i2014-03-12.png`: type excluded (.png) 40840 81701187e79ac1e55e5ea9d2ae3b139b12ed8dea9b8153e6a4cc64f2562360b4
- `tiles/i2014-03-13.png`: type excluded (.png) 21965 895e1161ab96be78026e9637e53a984529dbab369ff2c548658359be1d18dfdb
- `tiles/i2014-03-14.png`: type excluded (.png) 32013 6719288bd38e04065124e3ae11d5cb4cf5eb62a49cec4d746b0f71ed9179a3ff

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
