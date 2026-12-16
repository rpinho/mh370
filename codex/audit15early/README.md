# The fitted incoming segment misses two early timings

**Holds** · 15 December 2026 · Hub README lines 79 at `7b0bba2`

Under the published approach all 25 local fits share ordinary R1200 timing errors of −88.51 and −77.24 µs at 18:28:05.904 and 18:28:14.904. A light match alone leaves those residuals unresolved. The two code paths use copies of the same formula and provide no independent check on that formula.

## Evidence and limits

audit.py, geometry.py, envelope.py and lens.py hold the starting fix, speed and altitude history and the fitted hold entry fixed. See residuals.csv. Channel offsets follow the earlier radio replay.

## What would change this conclusion

A different approach fitting both early bursts while retaining later constraints.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib. PDF extraction uses PyMuPDF.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. The blind review upheld the scoped result. The revised wording passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 15](../../studies/15_radar_igogu_hold_audit/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE).
