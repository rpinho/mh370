# Shorter distance does not guarantee higher modeled signal-to-noise

**Holds** · 15 December 2026 · Hub README lines 53, 88 at `7b0bba2`

For the three Fork A locations five of six stored surface comparisons favor HA01. At the H01 target SWAMS is also farther away, 1,910.5 versus 1,853.5 km. The shorter SWAMS distance for Diamantina stands.

## Evidence and limits

compare.py recomputes differences from pairs.json derived from Study 24. No waveform evidence is inferred from the modeled noise.

## What would change this conclusion

Synchronized usable recordings or measured noise in the relevant frequency bands and time window.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before regenerating results. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3 with its standard library.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. Independent review is pending.

## Sources

Reanalysis of [Study 24](../../studies/24_ohasisbio_kerguelen_hydro/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE).
