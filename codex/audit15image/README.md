# A close image match changes with maneuver integration

**Fragile** · 15 December 2026 · Hub README lines 79 at `7b0bba2`

At 35.6°S the rounded parameters give a 27 m miss using the original five-second steps and about 1.97 km when the maneuver ends at the specified time. A revised path can be fitted. The image is not independently identified.

## Evidence and limits

original_check.py and sensitivity.py isolate the time-step effect. route.py, conservative.py and confirm.py test the refit and turn limits on the same archived inputs.

## What would change this conclusion

A time-converged solution with separately established image identity and timing.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before regenerating results. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. Independent review is pending.

## Sources

Reanalysis of [Study 15](../../studies/15_radar_igogu_hold_audit/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE).
