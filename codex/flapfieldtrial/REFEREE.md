# Referee record: flapfieldtrial

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** What does CSIRO's deployment-12.2 film (Tasmania 2017, cut-down B777 part vs drogued/undrogued floats) measure about leeway?
- **Headline:** Strongest-wind trial supports ~10 cm/s speed excess of the flaperon part over undrogued floats; bearing depends on reference (19.5° left of B, −2.4° vs plotted wind); overlays favour rotating the 10 cm/s increment
- **Numbers rerun:** **Reran in stdlib** from digitized.csv (OLS of position on time, WGS84 local scales, frames 2–17 / 2–9 / 10–17 / 2–12): F 22.74/21.17/23.51/22.06, B 12.46/11.92/12.38/12.41, gap 10.29/9.25/11.13/9.66, F left of B 19.49/26.35/15.97/22.43° — all identical to README table; |F−B| = 11.76 cm/s ✓; metrics.csv (10.29 cm/s, 19.49°, −2.41°, B −21.9° vs wind), contrast.csv (18.28° left of wind), overlays.csv thresholds (S−C 18.92°, S 9.31°, errors 0.005 vs 0.037) ✓. Film → digitized.csv extraction (movie.py/keys.py), SHA fingerprints (inputs not shipped), perturbation/control counts not rerun (numpy/ffmpeg/mp4 absent).
- **Notes:** Result is arithmetic on a digitised *animation* (frame-level coordinates ~2 m/pixel, 16 frames, 37.5 min, one deployment, one reused different genuine part), not raw GPS; the README says this. Not independent validation (same experiment used to choose 2017 model parameters); model-symbol test, replica and slope sensitivity were added after seeing data (exploratory). "Roughly 10 cm/s" holds for this film window only (halves 9.3–11.1); the angle is 16–26° relative to B and flips sign relative to wind between halves, so no robust bearing. Wind-slope fit (1.24%→0.038% without 12.2) shows no wind law. Does not apply to the recovered 9M-MRO part.

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** Refit OLS from digitized.csv frames 2–17: F 22.74, B 12.45, gap 10.29, abs(F−B) 11.76 cm/s, F left of B 19.49°. Matches the table.
- **Ledger rigor notes:** The PLAN was generic. The overlay test and replica comparison were added after seeing data, and the README says so. This is one deployment and the same film CSIRO used to set its parameters. Not independent validation, as stated.
- **Location relevance:** NONE
- **Dropped threads:** Independent deployments with wave spectra, GPS, wind and orientation are needed. Cannot be done from the desk.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
