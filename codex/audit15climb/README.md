# A post-hold climb narrows the deficit in only one fuel model

**Fragile** · 15 December 2026 · Hub README lines 74, 79 at `7b0bba2`

Of 293 slower cruise cases, 273 pass the 60 µs RMS screen and associated constraints, four carry enough fuel under the drag calculation, and none under the endurance table. Under a 58 µs individual-error limit 116 pass the nonfuel screen and zero pass fuel in either model. These families are finite and selected.

## Evidence and limits

The scripts join the early approach to three hold families and replay two weather fields. Inspect counts.py, individual.py and sensitivity.py. A search over other maneuvers could behave differently.

## What would change this conclusion

A continuous radio-compatible trajectory that survives both fuel models at a documented initial stock.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before regenerating results. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. The run also reported 17 successful file checksum checks. This result covers the replay scope above. Independent review is pending.

## Sources

Reanalysis of [Study 15](../../studies/15_radar_igogu_hold_audit/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE). The starting quantity comes from [Appendix 1.6E, Table 3](https://www.mot.gov.my/my/Laporan%20Siasatan%20Mh370/02-Appendices/Appendices%20Set%201%20-%207%20Appendices%201.1A%20to1.9A/Appendix-1.6E-Aircraft-Performance-Analysis-MH370-%289M-MRO%29.pdf#page=5). Weather inputs are derived from NOAA reanalysis.
