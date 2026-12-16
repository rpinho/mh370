# Vertical speed changes what the first call rules out

**Holds** · 15 December 2026 · Hub README lines 80 at `7b0bba2`

All-reading frequency RMS is 1.241 Hz straight and level, 1.702 Hz for the level symmetric turn, and 1.264 Hz for that 63.84° track change with a rounded vertical-speed profile. Reversing the profile gives 3.224 Hz. This is a fitted counterexample, not evidence the aircraft turned.

## Evidence and limits

fit.py, score.py, stress.py, rounded.py and check.py replay the 51-row first-call comparison. The altitude profile was chosen after fitting, so the result tests uniqueness only.

## What would change this conclusion

Altitude or vertical-speed evidence independent of the fitted call.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. The blind review upheld the scoped result. The revised wording passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 16](../../studies/16_phone_call_bfo_forensics/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE).
