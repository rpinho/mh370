# Referee record: pleiades

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Transcribe and reconcile GA's 70 Pléiades observations and estimate the four scene outlines.
* Headline: 70/70 accounted for. 12 are grade 5, 9 of them in the NE scene, and 4 of those 9 lie within 252 m of each other. None is identified as MH370.
* Numbers rerun: `build.py` → `objects.csv` exact. `frames.py` (shapely shim) → `footprints.csv` and `controls.csv` exact. Grouping → `blocks.csv` exact (251.29 m). Extent areas 1,728 km²
* Referee notes: "All 70 inside the polygons" is largely circular: 58 of the 70 are the fit's own control points, so only 12 PHR4 points are a real test. Transcription accepted from `verification.log` (`GA.pdf` excluded)

## Referee detail

- **Reruns, all exact:**
  - `build.py` → `objects.csv`, grade counts [2, 12, 17, 27, 12].
  - `frames.py` (with a shapely stand-in) → `footprints.csv` and `controls.csv`.
  - Grouping → `blocks.csv`: points 2–5 span 251.29 m, points 3–5 span 67.05 m.
  - Extent areas 456.96 / 436.62 / 413.29 / 420.85 km².
  - PHR2_12 held-out residual 37.71 m (report "38 m").
- **Caveats:**
  - "All 70 inside the four polygons" is largely circular: 58 of the 70 are fit control points, so only the 12 non-control PHR4 points test it.
  - Absolute geolocation is unknown (stated).
  - The transcription check relies on `verification.log` (`GA.pdf` excluded).

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `__pycache__/`: excluded dir (vendored/cache/git/raw)  
- `1.png`: type excluded (.png) 1507169 339d4d842231238e5dc8726f5a0d9299e37bce0fc4bc3e822e057e260ec59b72
- `2.png`: type excluded (.png) 1351489 0f5294eab00127586bba2058a9462a227b516154287dc1f90d2674b823d32d7e
- `3.png`: type excluded (.png) 1455739 bfa829a38c171c537c2777f6bbf9de7d3525e1defd09a1ea7f3a954ba941ea8f
- `4.png`: type excluded (.png) 1388384 803ebe6c2a814a829667026f1b560d005426884664f3512b0c3299428174f785
- `GA.pdf`: type excluded (.pdf) 17973396 1812498a5735463293cc125a3b7d964d823d2d581100af337d8650e1254220bd
- `MH370-pleiades.zip`: type excluded (.zip) 162952 4310ca256418d7bff322c3bf7fa96e9033b9c0c4b137920d2cfecb65dcc5010b
- `near.png`: type excluded (.png) 1901777 3b89b7f6bc5b436623f140ff6d455715d1364ea61245f7d4bb33bd823c13cce3
- `overview.png`: type excluded (.png) 560513 2b233b7b5de1c73435a3b126d2d995effb733cc3a76caeec7802992376ad7eb2
- `p11.png`: type excluded (.png) 386987 e467a7291ee03f17e21dc490ecd967cb9391583829fccbdc8dc9945e8bd9bca2
- `p12.png`: type excluded (.png) 395715 72bb4a78f570cc45472282a81db198b218dc774299f6d4704504c209a920b67c
- `p13.png`: type excluded (.png) 45099 14a9624a0b5716efe513d0aa5a47cf1076b09cf9ac0602cbc33e2f2ddbf55cf5
- `p14.png`: type excluded (.png) 373015 c7e4d4e2f4cdd9632e19646e78b2788195482138490267df66b2346a598a7138
- `p16.png`: type excluded (.png) 37929 84278c7dbaa2cbda2cc7166955d08e12479b3bd881d3690eb7d7e30f6e5dcc01
- `p17.png`: type excluded (.png) 375012 5160beb27187c10cbebd3796d51796282a81d032f173c65ee78924088e6c3732
- `scenes.png`: type excluded (.png) 154229 c58f11c250239bca2dd02ef85d43e0c41b5756753d6e48cbfe25c4ed4433a9fb
- `thumb.png`: type excluded (.png) 122004 d02782774ca5cefaceaa6b163688cf43dadc1db5129b9523b9de962e83363e26

Line endings: the copy the referee saw had CRLF converted to LF by a staging bug (the referee flagged that this breaks checksums). The files published here keep Codex's original bytes.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
