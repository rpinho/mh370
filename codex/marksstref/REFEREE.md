# Referee report: marksstref

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Can the barnacle isotope/SST evidence be used as a latitude factor for the debris-drift analysis?
- Headline: Use a flat barnacle factor: the 450-day template rests on invented timing/interpolated observations; the real thermal record (late drift) has no demonstrated link to a calibrated March 2014 latitude; scenario south-share (>36°S) ranges 0.5–31%
- Numbers rerun or recomputed: Record-section reproduced from shipped data/Isotope_day2.csv & Isotope_day_interpolate.csv with an independent script: 49 irregular SST, 155 interpolated, min 22.84 °C (day 96), last 23.6, 5 after day 57, max interp difference 0.53 °C, cosine RMS 2.855 °C, S9–S10 age 47.21 d, 25.013 mm for 154 d — all equal result.json/README. Scenario table (mean °S / south share) compared with result.json: 32.50/25.81, 32.27/15.97, 29.34/6.68, 33.20/31.31, 30.80/15.53, 30.87/19.84, replay 30.94/0.53, grid-t3 31.25/6.49 ✓. audit.py/argo.py/tracks.py not run (ensemble_lagrangian, Argo/OISST/GISS npz and USF 1.8 GB archive absent)
- Referee notes: Decision is a modelling recommendation; every scenario row is conditional on one set of 6,200 endpoint-forced paths, covariance choices and day-count assumptions (the 47-day case is a stress test). Matching the replayed JSON "establishes implementation fidelity only" (README). Extended-proxy weights are extremely concentrated (max/min 3.5e5). The USF DTW score check (rank corr 0.0013) is flagged by the author as possibly ID-mapping dependent, not a proven error in the source paper. Data/ also holds .docx ReadMes not read.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: result.json: no_data mean −32.50, south36 = 0.2581 (= 8/31) ✓. USF_154 −29.34 / 6.68% ✓. USF_193 −33.20 / 31.31% ✓. Recomputed the Al-Qattan equation: 19.0 − 4.63(−0.89 − 0.13) = 23.72°C ✓.
- Rigor: Single commit, no plan. Held-out and injection controls are reported. A decision memo, not a pre-registered test.
- Location relevance: WIDENS. Removes the northward thermal pull and keeps latitude uninformative.
- Dropped threads: The USF ID join is unresolved (followed up by shelljoinref, per studies.md). The 47 vs 154 day chronology conflict is still open.

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.docx` ×5, `.gitignore` ×1, `.npz` ×5, `dir:.git` ×1, `dir:.ruff_cache` ×1, `dir:__pycache__` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Result file over 500 KB, left out: `data/DTWscore_fromFeb25.csv` (932,785 bytes), SHA256 `badcb62f8cef43ab317b20d9339f3baa31faa6571e2787edd6ba7064f771d294`.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
