# Nearby control locations can also pass the image screen

**Holds** · 15 December 2026 · Hub README lines 79 at `7b0bba2`

At least eight of 24 displaced locations pass the image and flight screens. Eight fit better than the candidate. The independent ±60 s exit scan raises the pass count to 12/24. The control locations share the fitted model and are not independent sightings.

## Evidence and limits

controls.py fits the same model to nearby points and summarize.py counts outcomes. This is a local specificity check, not a sky-wide false-positive rate.

## What would change this conclusion

An independent observation that selects the actual location over displaced controls.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. The blind review upheld the scoped result. The revised wording passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 15](../../studies/15_radar_igogu_hold_audit/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE).
