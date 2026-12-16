# Changing the airspeed grid moves the immediate-turn leader

**Holds** · 15 December 2026 · Hub README lines 72, 78 at `7b0bba2`

The 35 distinct published constant-track commands reproduce. Adding 420 speed and altitude fits cumulatively shifts the immediate-turn leader from 37.375°S to 37.875°S on four successive grids. The two finest comparisons differ by only 0.24 percentage points between those bins, 82.2 km apart. The lead is unresolved. Adding just the step-5 commands instead gives 38.125°S.

## Evidence and limits

The replay checks the released sweep and transfers fitted rows into the scoring grid. See within.csv and the grid comparisons. The sensitivity uses the original fuel assumptions.

## What would change this conclusion

Stable integrated weights under a continuous, physically supported command distribution.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. The run also reported 7 successful file checksum checks. This result covers the replay scope above. The blind review upheld the scoped result. The revised wording passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 14](../../studies/14_master_bayesian_posterior/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE).
