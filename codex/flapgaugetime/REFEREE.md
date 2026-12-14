# Referee record: flapgaugetime

## Blind referee verdict: PASS

- **Question:** Does the nearest BRAN2023 cell reproduce the plotted 9 m low-pass residual speed (digitised SWAC Saint-Pierre ADCP, Fig 2-17) day by day in 2014?
- **Headline:** Similar average speed (0.0514 vs 0.0482 m/s) but figure does not validate day-by-day timing/direction; no robust positive validation; no flight/wreck inference
- **Numbers rerun:** **Reran in stdlib** from series.csv: n 93/36/129, trace means 0.05146/0.05135/0.05143, model means 0.04882/0.04649/0.04817, MAE 0.03207/0.03132/0.03186, correlations −0.0491/−0.0006/−0.0374 (README −0.0491, −0.0006, −0.0374) ✓; model speed = hypot(east,north) ✓; circular-shift counts ≥ observed 54/93 and 18/36 ✓; model outside ink span 66/129; mean ink bounds 0.02477/0.07836 ✓. results.txt/checks.txt agree. SHA256SUMS OK for shipped files except .gitignore; INPUTS.sha256 refers to external DAP/PDF inputs (absent). timing.py/refine.py/controls.py (numpy) not rerun; 1,926/3,348 and block-permutation counts taken from results.txt/checks.txt only.
- **Notes:** The claim is deliberately weak and the numbers support it: the near-zero correlations mean "similar mean speed" is the only positive statement, and README says so. Caveats a reader needs: the observation is a pixel read-out of a smoothed plot (1 px ≈ 10.5 h, unknown plot clock, ink thickness 0.049 m/s median span — comparable to the signal), single coastal site in ~50 m water 10.5 km from the BRAN cell, 7.5 m BRAN level vs 9 m gauge, daily-mean vector vs low-passed speed. Zero-correlation also can't be read as proof the model is wrong at this site (non-identifiable under adversarial endpoints, r −0.53…+0.53).

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** Recomputed from series.csv: window 1 n=93 mean 0.05146 vs 0.04882, MAE 0.03207, r −0.0491. Window 2 n=36, r −0.0006. Pooled n=129, r −0.0374. Exact.
- **Ledger rigor notes:** Freezes 70bb61c and fe06e54 come before tracing. Thick-stroke limits and adversarial ±0.53 r range are disclosed. Agrees with flapmemory's independent trace (0.052 vs 0.051).
- **Location relevance:** NONE
- **Dropped threads:** Needs time-stamped raw 9 m ADCP components from ACTIMAR. Not obtained, and outside the no-contact rule.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`, `.replay/.git`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 2 x .gitignore, 2 x .jpeg, 2 x .png.
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
