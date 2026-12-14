# Referee record: flapwindqc

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** Are the NCEP R1 10 m wind reference timestamps (NOAA PSL files and the cached ocean.npz winds) valid at reference+6 h, and what are the consequences for time interpolation?
- **Headline:** Yes: use day_valid = wndt + 0.25 d (add once); 4,144/4,144 GRIB messages (Mar 2014–Jul 2015) have P1=6 h, range 10; ASCAT/WindSat RMS drops (4.606→3.127, 4.416→3.326, 4.916→3.455, 4.839→4.015 m/s) and improves on all 31/31 and 28/28 dates; 114/2,072 frames differ between NOAA and NCAR archives
- **Numbers rerun or rechecked:** From valid.csv, offset.csv, results.csv, months.csv, frames.csv, exceptions.txt, native.txt, boundaries.txt (stdlib): all four README table rows reproduce exactly; monthly collocated RMS 0.850/0.935 corrected vs 1.341/1.414 raw ✓; hourly scan minimum at −5 h = 3.091 vs 3.127 at −6 h ✓; frames.csv 4,144 rows, all lead_h = 6 ✓; U/V each 114 of 2,072 labels (16+2+12+84) ✓; differing-frame vector RMS 0.453, P99 1.304, max 4.005 ✓; 12-h interpolation RMS 1.485/1.692 ✓; boundary index table ✓. SHA256SUMS: 36 present files OK, 140 absent (npz caches, raw GRIB/NetCDF, satellite files). Scripts not rerun (need GRIB/NetCDF, eccodes, h5py, satellite products).
- **Notes:** Original GRIB/NetCDF and satellite passes absent so decoding and collocation can't be regenerated; the +6 h conclusion is audited from stored tables and is well supported by two independent lines (GRIB header and satellite RMS). Caveats: the opening line ("Correction required") applies only if consumer code has not already added the lead – no consumer code was examined, so it does not say any trajectory result is wrong; the satellite test is May 2014 only (the other 16 months rest on GRIB headers alone, stated); ASCAT/WindSat comparisons share model-dependent processing and correlated samples; NOAA vs NCAR value differences in 114 frames are unexplained.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** allcodes.txt: U and V each 2,072 messages, all ('kwbc',180,'regular_gg','6',10,...). exceptions.txt: 114/2,072 differing labels in the four stated ranges (16+2+12+84). Vector RMS on differing frames 0.45294, P99 1.30384, max 4.005, as stated.
- **Rigor notes:** Freeze commits precede each stage. The +6 h lead comes from GRIB metadata, and the satellite fit is corroboration only (honest about the t−5 h exploratory minimum).
- **Location relevance:** NONE directly, but it affects every drift run that used the 12-hourly NCEP cache.
- **Open threads:** (1) The README says "earlier time-resolved products including Réunion require separate checks". Only flaparrival (A vs SE) was re-run. flapreach, flapwave, flapsolver/flaphold six-site and drifter-validation tables were not. (2) The effect of the NOAA-vs-NCAR value exceptions on trajectories is explicitly untested.

## What was excluded and why

- Codex source: `work/flapwindqc/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- excluded type (.npz): 3
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
