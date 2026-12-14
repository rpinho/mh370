# Referee record: flightreach

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** Do eight assumed FL380 routes that have enough fuel to reach 00:17:29 also run dry at the estimated exhaustion time (≈120 s before the 00:19:29 log-on) under the "cubic" and "smooth" flow laws?
- **Headline:** All eight can reach 00:17:29 (earlier Boeing-based calibration); at zero deduction only four fit exhaustion within 30 s under the cubic law and none under the smooth law; the two laws never agree within 30 s for any deduction 0–150 kg
- **Numbers rerun or rechecked:** From windows.csv (96 rows, 4 cases × 2 turns × 2 laws × 2 stock × 3 penalties) and penalties.csv (stdlib): the README 3×4 table reproduces exactly (cubic/smooth counts within 30 s: 0 kg 4/0, 70 kg 4/0, 150 kg 0/4; within 60 s 4/0, 4/2, 0/4; identical for linked and fixed stock); linked interval widths 0.2102–0.2159 and fixed 0.2679–0.2801 percentage points ✓; shared 60–180 s deduction interval for R1 = 84.5 (max smooth_low, R1_mach t0) to 122.8 kg (min cubic_high, R1_mach t1), so 100 kg works ✓; R2 needs ≥539.3 kg (min cubic_low, R2_mach t1) ✓; no overlap within 30 s for any case (intersection_kg = 0 for all 90–150 s rows I inspected). SHA256SUMS: windows.csv and penalties.csv OK. window.py not run: imports ../fuelanchor (calibrate, runpf, roots.csv) which is absent.
- **Notes:** The first headline clause (all eight scenarios reach 00:17:29) depends on the earlier fuelanchor calibration that is not in the folder and cannot be checked. The "none under smooth" statement holds at 0 and 70 kg deductions only; at 150 kg the pattern flips (smooth 4, cubic 0), which the table shows but the headline does not say. The ±30 s tolerance and the 120 s centre are illustrative (stated); the test assumes last engine stopped from fuel exhaustion and constant FL380 (the README itself flags the single-engine ceiling inconsistency). No location content.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** windows.csv recount: cubic primary passes 4/4/0 and smooth 0/0/4 for 0/70/150 kg (×2 stock modes), as tabled. penalties.csv: 90–150 s intersections all 0. 60–180 s R1 shared band max(smooth_low) 84.49 to min(cubic_high) 122.83 kg. R2 minimum 539.28 kg. Exact.
- **Rigor notes:** The plan title says it was written "after seeing the margins at 120 s". The continuous 0–150 kg scan was added after the planned three amounts, and the README discloses this.
- **Location relevance:** NONE (no route ranking). It says the fuel-exhaustion clock does not discriminate among the FL380 routes.
- **Open threads:** The single-engine descent re-fit it calls for was done by sibling singlefuel (12-13 13:18). That study agrees: no descent works at 0–150 kg, and it changes at 250 kg (post hoc). Not dropped.

## What was excluded and why

- Codex source: `work/flightreach/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
