# The earlier satellite records do not select a unique route

**Fragile** · 15 December 2026 · Hub README lines 79, 80 at `7b0bba2`

Six frozen commands share the approach through 18:28:06. A post hoc transient of 40 s instead of 54.2 s lets the direct climb schedules fit five early ordinary readings within 7 Hz; the hold family already fits at 54.2 s. One direct command still needs a 7.46 Hz peak tolerance across 80 call bursts plus five handshakes. Neither family passes every strict screen.

## Evidence and limits

Replay holds the routes fixed and varies receiver history, measurement selection and offsets. See fine.csv. The different error tests answer different questions.

## What would change this conclusion

An independently calibrated transient and common per-reading radio error model.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. The run also reported 7 successful file checksum checks. This result covers the replay scope above. The blind review upheld the scoped result. The revised wording passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 16](../../studies/16_phone_call_bfo_forensics/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE).
