# Referee record: flapfig

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** What do the published CSIRO Part I WA-destination panels (Fig 3.2.1 monthly, 3.3.3a spatial) show for release latitudes near 35.5°S?
- **Headline:** Monthly panel dips at 35–36°S (~21% vs 35% and 33% flanks, 18% at 37–39°S); spatial cell at 35.555°S 92.25°E reads ~37% with 51% west / 12% east; the monthly and spatial tables can't be equated by a weighted average
- **Numbers rerun:** Stdlib recompute from monthly.csv, late.csv, spatial.csv, audit.txt, spatial.txt: 1,056 monthly cells (1 top-censored) and 188 spatial cells ✓; equal-bin late means 35.3/21.4/33.4/18.0 ✓; narrowest contrast 3.226 pp ✓; 3×3 table (51/32/13, 51/37/12, 41/27/15) and 36.7% [35.7–37.5] ✓; row 35.5 monthly Nov-2014 26.1%, late proxy 19.7/21.1% ✓; spatial range 11.7–50.8 ✓; 39.833°S spatial min 37.30 vs monthly upper 33.08 ✓. SHA256SUMS: all OK except ../../flapwest/raw/part1e.pdf (source PDF not shipped). digit.py/spatial.py (PyMuPDF + numpy) not rerun.
- **Notes:** All values are colour-bar read-outs from a published figure; the PDF is absent here, so the pixel→percent decode (and the 100,000/10,000-injection controls) can't be reproduced, only the downstream summaries. Percent values carry ±~1.5 pp legend envelopes (up to ±3 pp interval width) and a censored cell. The "dip" is a 3.2–12 pp difference among latitude bins of one model's non-flaperon WA proxy; README correctly says it is not a source probability, a recovery chance or a precise minimum, and that "21%" is a day-weighted piecewise approximation of a late-2014 window. The spatial-vs-monthly 'falsifier' only shows the aggregation assumptions differ.

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** Recomputed equal-bin means from late.csv: 33–35S 35.3%, 35–36S 21.4%, 36–37S 33.4%, 37–39S 18.0%.
- **Ledger rigor notes:** PLAN 7020111 comes before results. Decoder controls only. The README states this is a transcription of one model, not odds.
- **Location relevance:** NONE. Explicitly no source preference.
- **Dropped threads:** The monthly-vs-spatial panel inconsistency (39.8S spatial >37% vs monthly upper 33.1%) is left unexplained. The README says source and time assumptions "should be tested separately when comparing a drift simulation". No sibling did this.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
