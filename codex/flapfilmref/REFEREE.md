# Referee record: flapfilmref

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Independent re-extraction of the 8 Feb 2017 CSIRO deployment-12.2 film: how fast and in what direction did the modified flaperon move relative to drogued/undrogued floats, and which vector does a "20° left" apply to?
- **Headline:** Flaperon ~10 cm/s faster than undrogued proxy in each half (scalar), but vector subtraction gives ~12 cm/s; the three angles (vs wave proxy, vs downwind, extra vector) must not be conflated
- **Numbers rerun:** **Reran in stdlib** from manual.csv (pixel centres, 2.0392/−2.0322 m/px, 150 s/frame, report-aligned frames 1.6–9.6, 9.6–17.6): L 21.43 cm/s @208.6° / 23.51 @220.4°; W 11.90 @234.2° / 12.58 @236.1°; scalar increment 9.52 / 10.93; E 11.86 @183.0° / 11.90 @203.8°; L left of W 25.6° / 15.7°; E left of W 51.2° / 32.3° — all identical to the README table. timed.csv/estimates.csv rows agree (e.g. 2–9: 25.57°, 2–9 OLS 26.34°). RESULTS.SHA all OK; RAW.SHA: raw/drift2.pdf and raw/fieldfilm.mp4 absent. check.py/control.py/vectors.py (stress tests, 20,000 pixel perturbations, 5,000 injections) not rerun (numpy absent).
- **Notes:** Pixel centres in manual.csv are hand-identified; the film/PDF are not shipped so the marker identification can't be re-checked. "Independent" refers to a separate extraction of the same animation, not independent data (same film as flapfieldtrial, same 12.2 deployment, one deployment of a different part). Left-of-downwind angles rely on cyan-arrow/plot read-outs with obscured arrowheads (README gives ±2° tolerance) and are not reproduced here. 2-pixel sensitivity ranges (±2° / ±0.6 cm/s) are perturbations, not CIs. Wording is hedged and states no ocean-model validation.

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** estimates.csv OLS halves 2–9 and 9–16: L 21.23/23.83 cm/s, L-left-of-W 26.3°/16.8°, residual 11.80/12.40 cm/s. Consistent with the README report-aligned values (21.43/23.51, 25.6°/15.7°, 11.86/11.90) and with flapfieldtrial and flapleeway.
- **Ledger rigor notes:** Freezes daaecd4 and 77b4da3 come before digitization. bbd320e timing was added later and is labeled. Same single film as flapfieldtrial and flapleeway, so the three are not independent of each other in data, only in extraction.
- **Location relevance:** NONE
- **Dropped threads:** None.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 1 x .mp4, 1 x .pdf.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
