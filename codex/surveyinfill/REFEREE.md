# surveyinfill: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Is coordinate (93.2025°E, 34.5613°S) covered by 2018 Site 1 maps or by later ship activity?
- **Headline:** "2018 maps favor the covered side of a boundary. No source examined establishes valid high-resolution sonar at this exact coordinate."
- **Numbers rerun / recomputed:** From `results/*.txt` plus a stdlib haversine on the shipped GeoJSON: nearest ship events 7.39 / 11.61 / 194.8 km (spherical) against 7.396 / 11.619 / 194.94 km in `layers.txt`. The `layers.txt` and `audit.txt` polygon distances (2.001 and 3.118 km inside; 40.847 and 1.013 km; 6.822 km outside the slow-track buffer) match the LEAD. `report.txt` and `motion.txt` match the LEAD table: 6.44 / 5.38; 5.15 / 1.19; 70.75 / 70.34; 71.60; 25.47 / 25.46; slow columns 10.53 / 9.07, 85.00 / 82.94, 72.20, 56.89 / 55.08; speeds 10.082 / 10.184 / 10.642 kt; 20-kt floors 52.46 / 53.38 / 16.48 km. `rawmap.txt`: target pixels, held-out RMS 0.69 and 0.65 km, jitter 2,907 and 3,651 of 4,096, and blue distances 4.67 and 4.56 km all match.
- **Notes:** (1) **Map evidence not reproducible here.** The Update 10/18 PDFs, CAPTION JS/KML/HTML and ZIPs are absent. The pixel-on-fill claim, registration and jitter counts are checked only against shipped text output. (2) The LEAD concedes the coordinate lands within one pixel of dark edge ink, that one-pixel erosion removes both hits, and that at tolerance 20 the May pixel fails. "Favor" is the right strength and nothing stronger is supported. (3) "1.013 km inside the 2018 band" is the distance to the subtracted ATSB envelope edge, after subtracting the orange envelope. The first pass gave 40.85 km. (4) The 11 kt cap fails in some intervals, so exclusion statements are conditional on exact fixes and a 20 kt cap. The 79 h gap and 87 rejected intervals in 2018 mean no inference across gaps. (5) The AP item (6 Dec 2026) and the Malaysian March 2026 update are cited, not verifiable here.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **HOLDS**
- Ledger check: I recomputed the 24 Feb 2025 crossing-hour speeds on a sphere: 10.06 kt direct and 10.16 kt via the site, vs 10.082 / 10.184 reported on WGS84 (0.2% ellipsoid difference ✓). audit.txt: Q 1.013 km inside the 2018 band, C7 14.19 km inside ATSB ✓.
- Rigor notes: Prereg 6521a1d came first, and the four-site set was frozen before processing. The first pass used the outer outline only (40.85 km inside); this was corrected openly to 1.013 km. One-pixel erosion flips the result, and the report flags this. Ship-proximity bounds are conditional on exact fixes and a speed cap (stated).
- Location relevance (ledger): NONE: coverage at Q stays unresolved, and C7 is an equipment gap.
- Dropped threads: Still open: 2018 Site 1 swaths or holiday masks; Feb 23–28 2025 AUV navigation and QC masks; the 25 Feb 2018 06–07 UTC vehicle logs for C5/C6 (a slow ship within 1–1.8 km). No later study got these (marksiteone and markrivals work at chart level only).
- **Added from the ledger (referee did not raise this):** Open thread not raised by the referee: a slow 2018 Seabed Constructor segment came within 1.0-1.8 km of C5/C6 on 25 Feb 2018 06-07 UTC; the vehicle logs for that hour were never pursued.

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 30 files, 377,839 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `data/areas3.js`: excluded type (.js), 37814 bytes, sha256 cc0f09f3c4b62f4d2916c18de39351fab27d2399a45f4792ae278ec6a96c0bf2
- `data/armada.html`: excluded type (.html), 85707 bytes, sha256 02aabe5fb2bd10fa3ba705423e98e8fbaf6618319b89aa088afd3a9cc29c24e4
- `data/phase1.js`: excluded type (.js), 32928 bytes, sha256 54efcdc5e6196da3f618d0dc9ac1cef87d7347241d618d9da2f3d8751918d40a
- `data/phase1.zip`: excluded type (.zip), 15242 bytes, sha256 3bbff3012bfd158318747d5437495bdad2ed9653e48a5109e0b7ac380d3ae2d6
- `data/phase2.js`: excluded type (.js), 46550 bytes, sha256 e2dc0a50476bb3a7fcb68132ec3152c4e09a2801ee2cd0dba65a6629200430a5
- `data/phase2.zip`: excluded type (.zip), 18311 bytes, sha256 368eddd3c4be73a2d69c6b5406543cb480ded3cf8a9d5f8e9aac43a301b79fa8
- `data/phase3.js`: excluded type (.js), 49852 bytes, sha256 474a90f05801bc7d06c54168ede7bb2eb1817915daa37e9b384e4fa1910fd4a9
- `data/phase3.zip`: excluded type (.zip), 23855 bytes, sha256 d56421671fca553786319af76fc1aecd77d7399956ec3ea85b947bb3f9a7df62
- `data/phase4.zip`: excluded type (.zip), 1383 bytes, sha256 9e367b134a6ab69755ec303c41ad2d2e48d6130fd53d339bab528f748f58b8af
- `data/review.pdf`: excluded type (.pdf), 2092239 bytes, sha256 c4f097e5ada4c63497c78bd55245f571c702d5002e7e10699edd5c074ad856ac
- `data/sc1.js`: excluded type (.js), 22400 bytes, sha256 9f31099ff4aa7a3f24b0f856f0cd7caf12098b15803161db592a8e668625fde4
- `data/sc2.js`: excluded type (.js), 52331 bytes, sha256 a292b95a9aa9cb7c6dbb94c4f1987ccc05eba228a9215ebed24de4bbfb15b1c9
- `data/sc3.js`: excluded type (.js), 55878 bytes, sha256 9f953f670222b5bca755f5fc2a6c6a9d1d9c5e0c762145d4e9c7b64a93ccec04
- `data/sc4.js`: excluded type (.js), 52649 bytes, sha256 e3611f100979cd094095e75c9a519a101abefe61314c8e3221a5608e2eb4e233
- `data/tracking.js`: excluded type (.js), 62528 bytes, sha256 70bd89e87a122e8f2430e3537830b4a243be7e198116feaaeac63937df82d4a3
- `data/tracking_MH370-CAPTION.net.kml`: excluded type (.kml), 244546 bytes, sha256 b4ba53bce91d6ddd9ce366b53ca2dd976466a019d526e0a1dcca8b753a488d9d
- `data/u10.pdf`: excluded type (.pdf), 667719 bytes, sha256 c5ec6e4c39215db3b9041095f0cab686806ab5a1787ee9a5c80b58cde7e7d7c8
- `data/u18.pdf`: excluded type (.pdf), 868371 bytes, sha256 48421a60fad43a7bb5d5bc7cc3d3d03c454af9d151de7fcb69f013011b5f99ac
- `dir:./.git`: vcs/env/cache/scratch duplicate dir

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
