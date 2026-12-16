# Shorter distance does not guarantee higher modeled signal-to-noise

**Holds** · 15 December 2026 · Hub README lines 53, 88 at `7b0bba2`

SWAMS is 798–991 km closer than HA01 for Diamantina with higher modelled signal-to-noise in all eight comparisons. At Fork A, HA01 leads by only 0.17–1.88 dB in five of six surface cases. For deep sources SWAMS leads in five of six. For H01 the distances are 1,910.5 km to SWAMS versus 1,853.5 km to HA01. With equal noise SWAMS leads in zero surface and three deep cases out of six.

## Evidence and limits

compare.py recomputes differences from pairs.json derived from Study 24. No waveform evidence is inferred from the modeled noise.

## What would change this conclusion

Synchronized usable recordings or measured noise in the relevant frequency bands and time window.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3 with its standard library.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. The blind review upheld the scoped result. The revised wording passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 24](../../studies/24_ohasisbio_kerguelen_hydro/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE).
