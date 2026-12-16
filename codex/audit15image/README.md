# The 15 m image match is a five-second integration artefact

**Holds** · 15 December 2026 · Hub README lines 79 at `7b0bba2`

The reported 15 m image match at 35.6°S depends on turn and leg ends snapping to a 5 s grid. Rounded parameters give 27 m and 32.08 µs BTO RMS at 5 s. At 0.1 s they give 1,968 m and 51.95 µs, consistent with the event-timed miss of about 1.97 km. A refit recovers 29.97 µs. Image identity remains open.

## Evidence and limits

original_check.py and sensitivity.py isolate the time-step effect. route.py, conservative.py and confirm.py test the refit and turn limits on the same archived inputs. The referee also found the non-image 35.6°S hold changes from 27.67 to 47.73 µs at 1 s, while only the 35.0°S hold stays below 30 µs. These are integration checks on fixed parameters.

## What would change this conclusion

A time-converged solution with separately established image identity and timing.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. The blind review upheld the scoped result. The revised wording passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 15](../../studies/15_radar_igogu_hold_audit/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE).
