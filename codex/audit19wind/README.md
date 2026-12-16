# Monthly direction averaging changes simulated endpoints

**Holds** · 15 December 2026 · Hub README lines 37, 83 at `7b0bba2`

After 115 days at six-hour steps, averaging unit wind vectors gave the closer endpoint in 27 of 31 paths. Median separations from the six-hour reference were 194.23 versus 559.00 km. At three-hour integration steps the count was 26. This diagnoses a numerical approximation to a fixed 10 cm/s term.

## Evidence and limits

score.py recomputes group medians and counts from paths.csv for every archived time step and horizon. This compact replay begins at saved path separations. test.py and verify.py document the full calculation with the larger separate forcing file.

## What would change this conclusion

Drifter validation or a resolved forcing comparison supporting monthly treatment in the relevant current and wind regime.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before regenerating results. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. Independent review is pending.

## Sources

Reanalysis of [Study 19](../../studies/19_windage_leeway_sweep/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE).
