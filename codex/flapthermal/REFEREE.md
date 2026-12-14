# Referee record: flapthermal

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** Do AMSR2/GMI L3U microwave SST show a gradient and a trackable 3-day displacement near 35.6S 92.25E, 7–24 Mar 2014?
- **Headline:** Both instruments put warmer water NW (median slope −0.45 E, +0.62 N °C/100 km, 32/32 slots same signs); no three-day translation survives in the 150 km disk
- **Numbers rerun or rechecked:** From slope.csv, pairs.csv, summary.txt, controls.txt, audit.txt, diagnostics.txt: 4032/2259 and 3808/1780 usable samples ✓; 18 and 14 qualifying slots; medians −0.447/+0.621/RMS 0.294/err 0.37 (AMSR2) and −0.439/+0.629/0.426/0.68 (GMI) ✓; centre 18.57→18.87 and 18.71→18.61 ✓; 3-day failure counts AMSR2 22 overlap/6 small/1 edge/1 alias of 30, GMI 19/5/2 of 26 ✓; no 3-day passes at 200 km, clear, q4 or smooth ✓; 75/100 km AMSR2 passes 2 and 1, none reciprocal ✓; date scramble 57.1% ✓; synthetic recovery 2,519/4,096 (61.5%), raw 3,707, stationary false 8, scramble 0 ✓; false-front ≈ 22.9/24.3 km ✓. SHA256SUMS: 22 present OK, 44 raw files absent. Scripts not rerun (need netCDF4/h5py and raw L3U).
- **Notes:** The "no three-day translation survives" result is mainly a coverage null (22 of 30 AMSR2 and 19 of 26 GMI pairs fail the overlap requirement; usable area ≈56%/47%) and the matching gate itself failed its own power requirement (61.5% recovery vs 90% required), so the null cannot be read as evidence of no motion – README says this ("cannot … establish that water was stationary"), but the section heading "Falsification of tracking" overstates it. Gradient direction rests on daily fits with 0.3–0.4 °C residuals comparable to sensor error. Raw data absent, so the extraction is unverified.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS (negative)
- **Ledger check:** Recomputed from slope.csv (150 km, q5): AMSR2 18 slots, median E −0.447 / N +0.621. GMI 14 slots, −0.439 / +0.629. All 32 slots have the same signs. summary.txt failure counts match the README (A: 22 overlap, 6 small, 1 edge, 1 alias. G: 19/5/2).
- **Rigor notes:** Plan and gates frozen before scoring. Controls show the tracker recovers only 61.5% of known shifts under realistic noise (below its own 90% bar), so a null here has low power.
- **Location relevance:** NONE.
- **Open threads:** None. Minor omission: at 75 km, all lags, AMSR2 had 12 "pass" pairs (summary.txt). The README discusses only 3-day 75 km passes, though its date-scramble control (57% ≥2 matches) shows 75 km is noise-prone.

## What was excluded and why

- Codex source: `work/flapthermal/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- excluded type (noext): 1
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
