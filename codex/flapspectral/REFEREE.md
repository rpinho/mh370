# Referee record: flapspectral

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** Is the late-March 2014 MODIS Rrs spectrum (89–94E, 37–39S) unusual (blue low, red/long bands high) relative to other years?
- **Headline:** All four blue bands lower and all six longer bands higher in 2014 than each of the six surrounding years; same sign pattern in 2010 vs long-run median, reverse in 2006; magnitude unusual but rank missed the predeclared stability test
- **Numbers rerun or rechecked:** From spectra.csv, polarity.csv, counts.csv, dominance.csv, coverage.csv (stdlib): six-peer table reproduced to the printed digits (412 nm 6.4375 vs 8.0953, −20.5%; … 645 nm +38.5%; 678 nm +26.9%); strict sign matches only 2006, 2010 (2/20 vs common median); LOO 3/20, trend 5/20, relaxed 4/20 ✓; H = −2.886, abs-rank 1/21, runner-up 2018 +2.798 ✓; near-score −8.839 ✓; pixel-median rank 2 (counts.csv) ✓; 13/20 all-ten-direction wins and 6-for-6 only 2014 among 11 centres ✓; 1716/38760 = 4.43% ✓; only 2020 fails gate (22.88%, 16 tiles) ✓. SHA256SUMS: 13 present files OK, 440 raw files absent. Scripts not rerun (need raw/*.dods).
- **Notes:** The headline first sentence is an exact statement about the six chosen neighbour years (2011–13, 2015–17); against the common 21-year median the percentages are different (e.g. 412 nm −22.3%, 678 nm +8.4%). The extreme-rank criterion fails when any one band is dropped (README says so) and the 6-for-6 test was added post hoc. No selection correction for region/date/bands. Pairwise blue correlations 0.95–0.98 mean the "four blue bands" are not four independent observations. Cannot verify decoding of raw files.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** Recomputed robust contrast H from spectra.csv (tile, all, 21 eligible years): 2014 H = −2.886, runner-up 2018 +2.798. Matches. polarity.csv strict sign pattern in 2006, 2010, 2014 only.
- **Rigor notes:** Frozen plan c9372d7 before measurement. It honestly reports that its own primary extreme criterion failed (dropping any of 5 bands moves 2014 to second). The six-for-six check is flagged as post hoc.
- **Location relevance:** NONE.
- **Open threads:** The README proposes a separate ocean-colour instrument (e.g. VIIRS Rrs) over identical cells. flapviirs did VIIRS Kd/POC, not the spectral test, so this is only partly done.

## What was excluded and why

- Codex source: `work/flapspectral/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- excluded type (.das): 220
- excluded type (.dods): 220
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
