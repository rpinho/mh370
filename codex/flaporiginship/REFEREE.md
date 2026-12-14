# Referee record: flaporiginship

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Which cruise/vessel produced the 1,418 FNCM underway-ADCP positions (1–3 Dec 2014) and can independent navigation records corroborate the timed track?
- **Headline:** The only 2014 Atalante cruise whose catalogue box covers all positions is PAMELA-MOZ02 (31 Oct–4 Dec 2014, Maputo→Saint-Denis); ICOADS reports 4069 and BATFR53 follow the timed track at their reporting precision (identity by proximity only); no velocity/heading calibration follows
- **Numbers rerun:** **Reran in stdlib** (own re-implementation, outputs in-memory; verify.py itself needs numpy/netCDF4): DataCite 201 publications, 12 Atalante, only 10.17600/14001100 covers all 1,418 positions at 0.1°; 37 positions exceed −20.9 (max −20.8719) ✓; ICOADS match table identical to result.txt for all 12 IDs (4069: n=42, 0.116/0.502/0.682 km; BATFR53: n=42, 0.667/3.999/7.225 km; others 12.7–855 km) ✓; first/last UTC 4069 11:45:00–05:41:24 and BATFR53 12:00:00–10:00:00 ✓; my own 2,000 time-shuffles per ship gave 0 passes at the 1 km/8 km thresholds ✓. `shasum -c hashes`: 4 of 11 listed files OK (archive.txt, box.txt, datacite_2014.json, fncm.csv); 7 absent (14001100.html, three DM_FNCM_*.nc, codas.html, fresh.html, total.html).
- **Notes:** Claims resting on absent sources can't be checked here: the cruise page text (restricted-access file list, nav filename counts 33/28/11, 31 Oct–4 Dec dates), JASADCP 6 date overlaps, CODAS no-match, FRESH time ranges. Proximity-based identification: BATFR53 deviates up to 7.2 km (median 4.0 km) from the interpolated FNCM track, which is looser than "follow at reporting precision" unless that precision is ~0.1° (README's retrospective 8 km threshold); 4069 (≤0.68 km) is tighter. Both could be the same GPS source (stated). Does not establish ADCP calibration (stated). Thresholds retrospective; shuffles are regression checks.

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** shasum -c hashes all OK. verify/result.txt is identical to result.txt. Recomputed ICOADS-to-interpolated-track great-circle distances from source/box.txt: 4069 n=42 min/med/max 0.116/0.502/0.682 km, BATFR53 0.667/3.999/7.225 km. Exact.
- **Ledger rigor notes:** No PLAN (provenance check). The README says thresholds are retrospective and identity is by proximity only.
- **Location relevance:** NONE
- **Dropped threads:** Controlled navigation (OS38WT, .nvi) is restricted, and the README stops there. Getting it needs a data request.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.cache`, `.git`, `.venv`, `verify/.git`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 2 x .gitignore, 2 x .gz, 8 x .html, 6 x .nc.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
