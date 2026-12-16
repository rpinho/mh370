# Last-burst fits depend on the drag law

**Fragile** · 15 December 2026 · Hub README lines 72, 79 at `7b0bba2`

For route 433 the unpowered interval to the first final burst is 97 s under Study 08 burn and 410 s under the endurance table. Removing the unusable-fuel allowance keeps the engines running at 00:19:29. Six schedules connect selected early and final checks in both weather fields. None retains the tight result under both alternate drag equations. No location inference follows.

## Evidence and limits

The scripts replay two saved commands and their descent schedules. See confirmed.csv and shift.csv. Timing, fuel, electrical restart and descent assumptions all matter.

## What would change this conclusion

A solution stable across independently validated consumption, drag and receiver-startup models.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. The run also reported 23 successful file checksum checks. This result covers the replay scope above. The blind review upheld the scoped result. The revised wording passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 08](../../studies/08_fuel_wind_envelope/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE). The starting quantity comes from [Appendix 1.6E, Table 3](https://www.mot.gov.my/my/Laporan%20Siasatan%20Mh370/02-Appendices/Appendices%20Set%201%20-%207%20Appendices%201.1A%20to1.9A/Appendix-1.6E-Aircraft-Performance-Analysis-MH370-%289M-MRO%29.pdf#page=5). Weather inputs are derived from NOAA reanalysis.
