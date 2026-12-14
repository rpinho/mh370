# turnsurvey: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** What do survey records and the December ship track say about the 39 blank 1 km disks?
- **Headline:** All 39 lie inside the Fugro Equator acquisition polygon. Only 31 have Phase 1 backscatter at the center. No 65-hour 4 kt round trip fits any of the 39.
- **Numbers rerun / recomputed:** `survey.txt`/`mbes.txt`/`now.txt`: GA-4421 inside 39/39/39. Backscatter center 31, within 1 km 35, rows 206 and 416 none within 3 km. Controls 11 and 9, all centered. GA-4430 inside 4, ≤1 km 6. NOAA multibeam none; trackline ≥11.8 km. Ship: 1,050 fixes, max observed 22.4 km/h. Min necessary speed 4.3685 kt (README "4.36"; rounds to 4.37, so the README floor is safe); rows 207 / 386 / 417: 4.607 / 4.885 / 4.602. 5 km error: 39 excluded. 72 h min 4.038 kt; 96 h excludes none. Stride 2 / 4 / 8: 39 / 36 / 6 excluded; gaps 27 h and 167 h give none. Row table (−702 / 571 / 108 / 1,917 m etc.) matches `survey.csv` and `mbes.csv`.
- **Notes:** (1) Eight `*.json.gz`/`*.npz` inputs absent; `survey.py`, `evaluate.py`, `now.py` not rerun. (2) "Inside the Fugro Equator polygon" is a weak statement: the polygon is huge (min depth 19 km inside), and it is a compilation of multiple vessels (README). It says nothing about where search sonar passed. (3) The 4 kt / 65 h exclusion is a necessary-speed bound: 3.6 or 4 kt vehicle, 50 km/h ship, 1 km radius, zero work time, exact positions. At 96 h it excludes none, and at 76 h a 3.74 kt vehicle would be needed. Cite the endurance. Compare turnreach's 76 h deficit: the two use different fix windows. (4) Distances to ship tracks in 2018 (≥90 km) and 2025–26 (≥294 km) use hourly fixes with gaps, not AUV positions. (5) Live WFS/NCEI queries may change.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **HOLDS**
- Ledger check: mbes.txt: center 31, within 1 km 35, within 3 km 37 ✓. survey.txt: rows 207 / 386 / 417 sit at −702 / −3,327 / −723 m inside GA-4421 ✓. now.txt: minimum bound 260.983 km; necessary speed 4.3685 kt (README "4.36", rounded down); rows 4.607 / 4.885 / 4.602 kt; 4-hour stride excludes only 6 ✓.
- Rigor notes: Prereg 28523cf and later add-on plans were each committed before their results. Sensitivity to sparse fixes is shown honestly: the exclusion disappears with 27 h or 167 h gaps.
- Location relevance (ledger): NONE
- Dropped threads: Georeferenced towfish and AUV mission logs: never obtained. Unreconciled: the SJ45 product shows colour at 206/416 and blank at 207/386/417, while 30 m backscatter shows the reverse pattern (206/416 have no pixel within 3 km).
- **Added from the ledger (referee did not raise this):** Unreconciled product conflict (not raised by the referee): the SJ45 map product shows colour at rows 206/416 and blank at 207/386/417, while the 30 m Phase 1 backscatter shows the reverse (206/416 have no pixel within 3 km). No later study resolved this.

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 22 files, 154,406 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `back.json.gz`: excluded type (.gz), 373238 bytes, sha256 3af250fe9305ae03750db1ae92b283ff6105217b04456d3a01b29ee0ff01c6a2
- `depth.json.gz`: excluded type (.gz), 160923 bytes, sha256 3fcf498bccbd1995b78860630c02478c1a2afdf7b04d21cda4cb0b036a4c3148
- `dir:./.git`: vcs/env/cache/scratch duplicate dir
- `distances.npz`: excluded type (.npz), 409562 bytes, sha256 6c00d4d088623b97c49585868d8cbd82a0db1ee94da65d8c70f161b4337cd576
- `mbes.npz`: excluded type (.npz), 3488319 bytes, sha256 76afa181c593a420e6ffe1ff6ea39ccae6fe6aee3dd747b2488442f4c4410598
- `ncei.json.gz`: excluded type (.gz), 726 bytes, sha256 c5fa0262d6de43e73913c08e2b1b4347bd5dd96256213d2e36f47f1ca34f753e
- `register.json.gz`: excluded type (.gz), 1934177 bytes, sha256 780ebfe275f70a22f09675f5ffd7e53cfe753ef0fd97ff7817fd851de2a73788
- `trackline.json.gz`: excluded type (.gz), 73349 bytes, sha256 7e803bd797bf918ff4a71c4eb3a67f5c36ca2dca4379718ba876d405bb244ce4
- `tracks.json.gz`: excluded type (.gz), 75549 bytes, sha256 f9e7f2d30c2824e1099352b4814885d396b5a7e0a06dbacfc82631250c60ab07

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
