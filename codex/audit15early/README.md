# The fitted incoming segment misses two early timings

**Holds** · 15 December 2026 · Hub README lines 79 at `7b0bba2`

All 25 local fits share the approach. At 18:28:05.904 and 18:28:14.904 their ordinary R1200 timing errors are −88.51 and −77.24 µs. The light match alone does not solve the earlier timing problem.

## Evidence and limits

audit.py, geometry.py, envelope.py and lens.py hold the starting fix, speed and altitude history and the fitted hold entry fixed. See residuals.csv. Channel offsets follow the earlier radio replay.

## What would change this conclusion

A different approach fitting both early bursts while retaining later constraints.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before regenerating results. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib. PDF extraction uses PyMuPDF.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. Independent review is pending.

## Sources

Reanalysis of [Study 15](../../studies/15_radar_igogu_hold_audit/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE).
