# Referee record: flapprior

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** Is the March-2014 Aqua MODIS POC peak in Tetrick Table 4 (92.8 vs 90.8) reproducible, and is it distinct from baseline/other years?
- **Headline:** Table value 92.8 not reproduced (81.45 for 14–21 Mar, 90.84 for 22–29 Mar); 2014 day-81 level and its rise over day 73 rank 1st of 22 years; later peak not a pre-existing baseline
- **Numbers rerun or rechecked:** Recomputed from scores.csv/full.csv/source.csv: 81.4498, 1847 cells, 90.8353/5743 cells, +9.39/+7.10 (1842 paired), 190 all-five cells; ranks 1/22 on d65–d89 level, difference and pair_delta (d97 1/21); 4 of 21 complete years central max (2004, 2012, 2014, 2020); Feb composites 80.50/80.99/80.49; 90%-coverage filter leaves 19 dates, 22 Mar first. All match README. Scripts not rerun (need ../history .dods, ../raw PDF, pymupdf – absent).
- **Notes:** Raw .dods and PDF absent, so extraction from NASA grids is unchecked; only the derived CSVs were audited. The 14–21 Mar value rests on 32% coverage (1847/5760) and the whole of 2014 sits ~15–25 mg/m³ above all other years (80 vs ≤76 at every date), so the "peak" is on an unusually high 2014 background; README states the ranks are descriptive (no multiple-comparison correction) and the cause of the 92.8 discrepancy is unknown – keep that wording.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** Recomputed from full.csv: Mar 14 81.45 (cov 0.321), Mar 22 90.84 (cov 0.997), Feb 10/18/26 80.50/80.99/80.49, and Mar 22 is the top of all 92 composites. scores.csv: d81 2014 = 90.84 vs runner-up 2022 = 76.28, and the d81−d73 rise +9.39 is first of 22. Central-maximum years = 4, as stated.
- **Rigor notes:** Source checks were frozen 10 min before results. Region and dates were chosen retrospectively by the paper, and the README says so. The 8,192-null control (19.92% central maxima) is a sanity check, not a p-value. Ranks are honestly called descriptive.
- **Location relevance:** NONE. It is an ocean-colour proxy with no source. The high pre-March-8 baseline weakens using this box as a crash marker.
- **Open threads:** (1) Why Tetrick printed 92.8 for Mar 14–21 is unexplained (81.45 here on 32% coverage). Nobody re-fetched an earlier MODIS reprocessing (e.g. R2018) or asked the author. (2) The README says an earlier processing version could not be retrieved, and no sibling did it.

## What was excluded and why

- Codex source: `work/flapprior/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- log: 1
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
