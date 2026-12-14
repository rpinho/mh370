# Referee report: driftpairs

## Referee verdict: PASS-WITH-NOTES

**Question (referee's reading):** Does the lack of Australian debris reports, with its modeled Western Australia stranding fractions, favour some candidate gaps, and does a field check of drifters support the stopping rule?

**Headline:** The registered contrast failed. The results cannot rank the four gaps, infer sonar coverage or identify the aircraft.

**Numbers rerun or recomputed:** Not rerun: `run.py`, `score.py`, `actual.py` and `check.py` need `ocean.npz`, `wave.npz`, `points.npz`, `gate104/110.csv` (all unstaged) and numpy. Recomputed from `outputs.csv`, `pairs.csv`, `observed.csv`, `exposure.csv` and `reports.csv`: every cell of the 8-site README table matches (gate counts 1,239/1,291/172/1,220/1,117/1,024/1,335/3,091; dry cells 33/44/6/56/28/7/46/691; second seed 45/50/11/51/26/16/54/698; wind 480/464/62/653/59/32/155/1,031; Réunion 100 km at 20°/10°). C5 minus C6 is −11 (MC SE 5.74) and flips to +16 under wind. 7 vs 5 at 0.6% wind. Réunion second-seed 223/262/287. Field check: 22 of 115 (+31 unknown, 53 upper), 99 southern entrants with 22 hits, 8/42 in 2018–24, 4/31 Sep–Oct, 11/120 others, 10/168 for the shifted box. The detection threshold (2,357 fragments at 10%) and the ratio of about 1.01 recompute exactly. The "registered contrast failed" claim follows from `PLAN.md`'s rule, because C7 has 6 dry stops vs 46 for SE.

**Referee notes:** The raw NOAA gate CSVs and `.npz` inputs are unstaged, so the SQL cross-check, the 177,425-record total and the paired Monte Carlo cannot be re-run here. `tests.txt` and `old_validation.txt` are consistent with the README. The "fail" is against a pre-registered rule, which is fair. The transfer of observed fractions to simulated entries (182/231/665 stops) is explicitly labelled as post hoc.

## Ledger notes (independent re-review, read after the blind verdict)

Ledger verdict: HOLDS. Location relevance: NONE.

C4 (691 dry stops) is higher than every C5–C8, so the registered contrast fails. Zero-report threshold recomputed as N=2,356.4 at q=0.1. Dropped threads: the 2014–15 hindcast against undrogued WA buoys needed at least 10 IDs and had 1; per-part drift laws and shoreline calibration are still open.

## What was excluded and why

Staged from the study's `src` folder. Only write-ups, code and small result files (<500 KB) were copied.

### Not staged

- `wave.npz` (57756841 bytes): type not published (data/binary/other)
- `points.npz` (23507400 bytes): type not published (data/binary/other)
- `gate110.csv` (6951592 bytes): over 500 KB
- `gate104.csv` (15192169 bytes): over 500 KB
- `ocean.npz` (31900680 bytes): type not published (data/binary/other)

### Scrubbed

Absolute local paths were replaced with relative paths or `<local>` in: none. SHA256SUMS lines for these files will not match the staged copies.

## Credit

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
