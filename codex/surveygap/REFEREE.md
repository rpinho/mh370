# surveygap: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Does the supplied coordinate C7 coincide with a zero-valued gap in the public 5 m Go Phoenix sonar image, and does the map explain it?
- **Headline:** C7 is 149 m inside a bounded 5,187-cell zero area. The 2022 review Figure 3 marks it as an equipment-failure holiday.
- **Numbers rerun / recomputed:** From `summary.txt`, `independent.txt`, `regional.txt`, `centroids.csv`: id 5 has 5,187 cells (4-way and 8-way), area 13.061 ha, signed clearance 149.2 m, C7→native centroid 38.0 m. id 4 has 5,238 cells and 51.1 m. Ten-mark totals: 0.766 km² native zeros vs 2.397 km² ink. Random-displacement hits 790 and 2,657 of 40,960. Eight of ten clearances are positive; the two misses are 5.0 and 47.3 m. Centroid separations 11.8–81.1 m. IoU range 0.23–0.28 matches. Two extra GP blanks (658 and 405 cells) have Deep Tow nonzero in all cells. All consistent with the README.
- **Notes:** (1) **Not reproducible here.** `gp.blocks`, `tiles*.blocks`, `regional.z` and `review.pdf` are absent, so no script can run. I verified README against shipped outputs only. (2) **Table inconsistency.** The "map centroid → native centroid" 13 m for mark 5 is not in any shipped file. `summary.txt`'s `distance_to_native_centroid_m` for id 5 is 38.0 m, and `study.py` sets `actual = C7` for idx 5. So the "centroid separations 12–81 m" for "ten chart centroids" uses C7 itself for mark 5. Neither measure is wrong, but they should not be presented as the same quantity. (3) **Circularity, as the README admits.** C7 may derive from the same data, and the four layers are not independent. (4) **Title overreaches.** "C7 is a mapped equipment gap. The map supplies its cause." is stronger than the body: zero is not a declared NoData, "some samples could be valid dark data", and the label is a chart mark registered at 58 m RMS. Registration was frozen before pairing. The ≥300-cell filter was chosen after inspection. The scorecard disclaims statistical significance. Read the title as "consistent with". (5) The 149 m figure is measured from the UTM46S registration. A geographic bilinear fit lands 0/10 and was rejected by an earlier centre check.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **HOLDS**
- Ledger check: summary.txt id 5: 5,187 cells, 13.061 ha, clearance 149.2 m ✓. I recomputed C7 to native centroid as 38.0 m (report says 38 m). Ten-mark sums are 0.766 km² native vs 2.397 km² ink ✓. Other layers are all zero (DHJ = 256) at C7 ✓.
- Rigor notes: PREREG 941111e (16:28) was committed before pairing results (16:35). The ≥300-cell size filter was chosen post hoc (admitted). C7 may itself come from the same GA map, which makes the match partly circular (admitted). Controls passed.
- Location relevance (ledger): NONE: this identifies C7 as a known equipment gap, not a target. Whether it was infilled later is unknown.
- Dropped threads: GA's holiday polygons / original returns, and any later QC swath over C7, were never obtained. markdhjnav and marklineobs recovered no nav or QA records.
- **Added from the ledger (referee did not raise this):** Open thread: whether any later mission filled the C7 holiday is unknown; GA holiday polygons and any later QC swath over C7 were never obtained.

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 35 files, 93,014 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `data/gp.blocks`: excluded type (.blocks), 8065882 bytes, sha256 ada9754a3e53caa68c42c9c86eea00f1422ef80f8daebe63f04a2815f285ff4d
- `data/regional.z`: excluded type (.z), 107588 bytes, sha256 80f60f86dd30108721dc38b62e552c1ffa5e6f1409123e4045bee0b45aa34742
- `data/review.pdf`: excluded type (.pdf), 2092239 bytes, sha256 c4f097e5ada4c63497c78bd55245f571c702d5002e7e10699edd5c074ad856ac
- `data/tiles0.blocks`: excluded type (.blocks), 184532 bytes, sha256 61430d8909e930994dc7e3b59049a2d7ab1eda2598fda85fb1936cc3f27dc2ad
- `data/tiles1.blocks`: excluded type (.blocks), 1677513 bytes, sha256 65a1533a4395cdccb816acd545f0ce26836889252a3d9bc073ed48dd3d0bf68f
- `data/tiles2.blocks`: excluded type (.blocks), 376455 bytes, sha256 bdd8f2bbbe1e98d87413c3eb48d7aa9db7da30076b22d7e094b6e0afe765c58c
- `dir:./.git`: vcs/env/cache/scratch duplicate dir

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
