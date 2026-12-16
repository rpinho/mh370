# One drift catalogue entry has no register match

**Holds** · 15 December 2026 · Hub README lines 37, 83 at `7b0bba2`

D10 in the drift configuration is Nature’s Valley, South Africa, 22 April 2016, marked almost certain. In the 32-row Malaysian summary there is no matching place or South African find on that date. Item 6 is in Mozambique. This is a record discrepancy. It cannot disprove a report outside that register.

## Evidence and limits

compare.py checks the input transcription against register.csv, lists same-day candidates and prints the five South African entries. The possible IDs are crosswalk notes, not validated matches. The exact upstream configuration hash is in source_hashes.json. The record is inherited through the drift implementation, rather than a separately observed find in Study 19.

## What would change this conclusion

A primary recovery record linking that date, locality and confidence class, or a documented correction to the source row.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before regenerating results. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3 with its standard library.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. Independent review is pending.

## Sources

Reanalysis of [Study 19](../../studies/19_windage_leeway_sweep/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE). See the [32-item Ministry summary](https://www.mot.gov.my/en/Laporan%20MH%20370/Summary%20of%20Debris%20Recovered%20-%20Updated%2030%20Dec%202018.pdf) and the [catalogue import](../../studies/19_windage_leeway_sweep/windage_leeway_sweep.py#L42-L53) (upstream commit `bf379db0e5eae09058db23cf14bacd6e2e33e3db`, src/config.py lines 96–105, digest in source_hashes.json). The local register transcription records ambiguity explicitly.
