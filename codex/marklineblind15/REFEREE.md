# Referee record: marklineblind15

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Does the exterior GP texture show a periodic pattern whose phase the 18 pair centres follow?
- Headline: Centres sit at the low phase of a ~400 m contrast pattern (the "strongest reproducible observation").
- Numbers rerun / recomputed: Rerun: `controls.py` (4 s) is byte-identical to `controls.txt` (4096 trials, phase error 0.0112, 165/165, 32 directional). Recomputed from `ranks.csv` and `summary.txt`: R .693 / rank .0101; half-pitch .791 / .00073; thinned .0248 / .00513; 4th-harmonic tallies.
- Referee notes: The raster and `markgeo15` are absent, so the main analysis is not rerunnable. The 400 m band, the R of .899/.944 and the harmonic tests were chosen after seeing the data. The README says the 64-test ranks are not corrected for the band selection. Coherent ±200 m shifts flip the mean phase sign (−.677 to +.882/+.661). Thinned member rank is .074, brightness phase is opposite, and pair spacing was input-selected near 800 m. "Strongest reproducible" overstates what one raster, post-hoc extensions and no selection correction support. Fine as "an observation in this raster".

## Referee FATAL-list items and release flags

- Wording the referee judged stronger than the numbers: "strongest reproducible observation" (post-hoc band, no selection correction).
- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: WEAKER
- Ledger check: ranks.csv: contrast single mid R 0.693, family_rank 0.0101; thinned 0.0248; trimmed 0.00891 (all match). The 400 m band fit (R 0.899, 17/18 within 0.1 cycle) comes from EXPLORATORY.md/HARMONIC.md, written after seeing peaks.
- Ledger rigor notes: Freeze f8ea15e and 5021e2b before measurement, but the 400 m band and harmonic tests came after. Coherent ±200 m translation flips the mean phase projection (−0.677 to +0.882), and ±200 m group jitter drops R to median 0.25. Pairs were pre-selected at ~800 m spacing on the 45° axis.
- Location relevance (ledger): NONE. Raster texture only.
- Dropped threads: The README's own "discriminating test": compare native ping/beam footprints before compositing with two independently rendered grids. Not done (no raw pings recovered; markdhjnav also found none). Weaker claim: pre-registered contrast-phase concentration is modest (family rank ~0.01, thinned 0.025, members thinned 0.074). The 400 m sharpening is post hoc.


Ledger points added where the blind referee did not flag them:

- Ledger rates the claim WEAKER than worded; the referee reached the same caveat.

## Excluded from this staged copy

- Directories: `__pycache__/`, `.git/`, `tmp/`, `.replay/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: (noext) (1) (raw or cached data, images, PDFs, logs, raw web responses).
- Notable excluded data files (SHA256, size in bytes):
  - `profiles.csv` 46856ff4bfaa45bfecfbe4bf69053676bbdc870f74e279ddd191ceb548671981 (824,385)
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
