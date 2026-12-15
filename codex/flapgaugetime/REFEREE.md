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

Removed from the release on 2026-12-15 because release folders may not contain dot-folders: `.replay/` (20 files; in this repository's git history before that date):

* `.replay/CLOCK.md` (342 bytes) sha256 68a3ad688158ce1a65200663e964574f021ca3d5a5749fb00a31e98767a8821d
* `.replay/INPUTS.sha256` (1322 bytes) sha256 c083c7b607f248303708fda60a51cf93567739f3532ab0b805ea51ef3b376ccf
* `.replay/METHOD.md` (2523 bytes) sha256 2892a851002d93709ee1a295a2b12f8825e455e2db7d6399337de57e8cbfc2ca
* `.replay/PLAN.md` (400 bytes) sha256 f7059bb2cbcc15e20bb6628bd0fd3cf3a5366559533e17f9225cb2689faf9e90
* `.replay/README.md` (6678 bytes) sha256 375bdc2ca4a4cee5554ab91d34073bf6c379353ce4e5479a79592a189a988caa
* `.replay/REFINEMENT.md` (857 bytes) sha256 e403e9c868002e1e8c4cc7747297ecbfae21ee263b8c51326e2ced88287d1f46
* `.replay/SHA256SUMS` (1531 bytes) sha256 e820ba1f77b17505641b26159ee89dd3bc62c599c98659c21281015c90f34e2c
* `.replay/checks.txt` (330 bytes) sha256 5cecb15bf6f280fda6885d236abe88ae033fea5e1887c6b3d3bb4549b97bd565
* `.replay/clone.sh` (160 bytes) sha256 bb6ff49ee57f6b63e8f7a5ccbc5a17fffac1e915dedd447312ca5410105672f4
* `.replay/controls.py` (3726 bytes) sha256 74fb6647eb41dc2dc2453d82de6c3e269fa05dff24ba6707f355786798b412b2
* `.replay/ink.txt` (1699 bytes) sha256 9cf4de9c44d00cdb954a7edd6b672654ac7244694668274ac709dfef38217a85
* `.replay/raw.py` (3016 bytes) sha256 9b7ff74930ec7ab7aa8dfbe1d7f07f46a6dc34fd7885b3de4b15cd4f6ac597fa
* `.replay/refine.py` (2810 bytes) sha256 1f1e383f3f156c7265904ec1411ef9844e6b78435bbe7c0720ed34f1c8a79412
* `.replay/replay.sh` (360 bytes) sha256 57115d2de0cefa888f950f15e82b1d90ada1d6a4f1adb21c58e0d4fca97de78b
* `.replay/requirements.txt` (55 bytes) sha256 3ef011907b9a9a8c7429debbd6c4a8325b6b36a313a8c0d3b269163024da375c
* `.replay/results.txt` (1319 bytes) sha256 f70e353b2563dfcd3a0aa335e7664fc72144e0ec0aec7fea9273e110c26737b3
* `.replay/runs.csv` (18186 bytes) sha256 5236f15d28c406eeb4c7647d10ab4afea123d5e5d90a96b8e869af5aae3bea10
* `.replay/series.csv` (11158 bytes) sha256 022c6792a0dd16220afce05a142597aa04247c0d021132d8896cab187507d4c7
* `.replay/timing.py` (3998 bytes) sha256 621a8f01096a6865d46f70c80d4af5221363733bbcc6ad5de516090623327677
* `.replay/trace.py` (2561 bytes) sha256 2de2de6810d6875d376a6aece088c5072fc699dce53ed93d64f19ceb2969ac5f

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
