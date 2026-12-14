# turntracks: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Do any georeferenced navigation or coverage records place a survey pass near the simulated southern positions?
- **Headline:** "I found no georeferenced navigation record that establishes a specific ship or sonar pass." The figures support a several-km offset from the plotted bands.
- **Numbers rerun / recomputed:** `fit.csv`/`fit.txt`/`result.txt`: Deep Tow chart 206 / 207 / 386 / 416 / 417 = 8.08 / 6.95 / 4.97 / 8.29 / 7.04 km; AUV 31.46 / 31.39 / 28.50 / 31.63 / 31.37. Overview 9.21 / 8.14 / 6.44 / 9.34 / 8.22 and 33.67 / 31.13 / 30.91 / 33.81 / 31.15. 12 interpolations: loose 7.72–8.35 / 32.51–34.04 km; over five UTM fits 7.72–8.60 / 32.10–34.33; strict 8.85–9.82 / 33.52–35.50. Margins 4.559 and 28.705 km. Strict Deep Tow missed 50 of 4,096; loose 0. Cross-track shifts 392 and 373. ICOADS: 2,329 regional of 10,490,763; 13 ship PT 0–5; nearest 95.968 km (row 417); none within 20 km. Fig. 48 at ≥18.9 px.
- **Notes:** (1) Source JPEGs, NCI/CSW logs, `sj.npz` and `field.npz` absent; replay not possible. (2) The offset is measured on **chart ink** registered by a similarity transform. The held-out 95th-percentile residual is 1.35 and 1.49 km, against pixel sizes of 1.63 and 1.92 km. The README states the offset as "several kilometres". The 4.56 km and 28.7 km margins exceed this residual but not by a wide margin on the Deep Tow figure. The test is weak along track, because perpendicular shifts match often. (3) The ICOADS sample is partial and does not show absence of navigation. AMSA data was not requested. This is a negative result from public sources that are retired or restricted. (4) The 12 interpolations were selected for missing depth and backscatter, so they are dependent.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **HOLDS (null result)**
- Ledger check: fit.txt and result.txt: nominal-UTM ink distances 7.72–8.60 km (Deep Tow) and 32.10–34.33 km (AUV); strict colours give 8.85–9.82 and 33.52–35.50 km; worst-case margins 4.559 and 28.705 km ✓. ICOADS: nearest ship report 95.968 km from row 417 ✓.
- Rigor notes: Five preregs were each committed before their step. Chart pixels are 1.6–1.9 km and held-out residual p95 is about 1.4 km (stated). The 12 interpolations were selected for missing data (stated).
- Location relevance (ledger): NONE. It is consistent with aispriority: the points lie outside the outer edge of the search strip.
- Dropped threads: The SJ45-vs-backscatter inversion above is still open. AMSA monthly positions need terms accepted (Ricardo's call; aispriority later used AMSA data). The NCI point cloud was retired, so it is unrecoverable.
- **Added from the ledger (referee did not raise this):** Same unreconciled SJ45-vs-backscatter conflict at rows 206/207/386/416/417 as in turnsurvey (not raised by the referee).

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 35 files, 287,222 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `catalog.htm`: excluded type (.htm), 3796 bytes, sha256 20db610be19fe6ee8cac35d9b3e8ee4d062a4a82804e54171e2a2f708541a117
- `checkmask.npz`: excluded type (.npz), 145511 bytes, sha256 8defc32a449972af2b9ac31a8e491aa5473fe8355d73e68343e9e0174537914c
- `cloudnew.log.gz`: excluded type (.gz), 143 bytes, sha256 2cb98a60a24e340524484ad0149696d4df5e442082697796b2eed606696658a3
- `cloudold.log.gz`: excluded type (.gz), 147 bytes, sha256 6a01afde162b80f037ce10fda5edffa9c783a1ea54d9ab20b0ca1558a1e22311
- `csw2.gz`: excluded type (.gz), 11154 bytes, sha256 1381ddd81134e2b649c5197ef8a5a67fb285621dfc4a37cd73da823092397cd8
- `dir:./.git`: vcs/env/cache/scratch duplicate dir
- `field.npz`: excluded type (.npz), 218337 bytes, sha256 d7f1d5955f949296009b456fca7debd44c9776a072f84ad074fd356a8f5074f7
- `item923.gz`: excluded type (.gz), 1379 bytes, sha256 3ea8382eef6b7a6cd460a043bae17eea192e2542de09830c781e138846512cc1
- `nci1.gz`: excluded type (.gz), 4796 bytes, sha256 406a045f4fad2055beeeee168033c3cd13229fe62472239ebfd33e6b2a65253f
- `nci2.gz`: excluded type (.gz), 6102 bytes, sha256 340945e80cd34a0dc9661f4c2df138f302e92f0dfc4fc56406e0ffb4ed8f5091
- `optimal.gz`: excluded type (.gz), 7108 bytes, sha256 589cd12d0c735d183a1519bde9ee7fb93362722945fcadb505af562218303a03
- `p217.jpeg`: excluded type (.jpeg), 137639 bytes, sha256 f826e94ec4ef6595b6871b7cc9b55102eed25c203ebe688c928916f34c4c7547
- `p801.jpeg`: excluded type (.jpeg), 24569 bytes, sha256 81cc446bbbeb906b23d2b889cae6eef819f8ce2af0cd80627a2365d96aae54e8
- `p804.jpeg`: excluded type (.jpeg), 27213 bytes, sha256 e03aafb091606a51fe91660e6ff3825ecdd992a7d43a73bdee68d6059c4ada1a
- `phase1source.gz`: excluded type (.gz), 5321 bytes, sha256 a1a861c984824fc31cf9c5815db3545dcaa1e2b2f62128319b40037e4882629c
- `sj.npz`: excluded type (.npz), 53503 bytes, sha256 ef8bd08db004b03b8c5b11b3e5e1335f7ab196dab8c671d07d043014c798ede1

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
