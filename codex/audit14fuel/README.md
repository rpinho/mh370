# The delayed-turn map can stay stable while specific holds fail

**Holds** · 15 December 2026 · Hub README lines 78, 79 at `7b0bba2`

Study 14 assigns equal delay weight from zero to 35 minutes. With the stock aligned to 18:25, the three released Study 15 holds run out about 35.7 minutes before the working power-loss time. A stable latitude ranking alone does not establish hold feasibility.

## Evidence and limits

burn.py and rank.py evaluate 500 commands at six stocks. holds.py and bound.py test the three specific maneuvers and the endurance bound. Study 08 consumption, NOAA winds and the satellite scoring assumptions are conditional.

## What would change this conclusion

A documented alternative fuel ledger or a dynamically feasible delay that meets timing and fuel jointly.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before regenerating results. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. The run also reported 10 successful file checksum checks. This result covers the replay scope above. Independent review is pending.

## Sources

Reanalysis of [Study 14](../../studies/14_master_bayesian_posterior/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE). The starting quantity comes from [Appendix 1.6E, Table 3](https://www.mot.gov.my/my/Laporan%20Siasatan%20Mh370/02-Appendices/Appendices%20Set%201%20-%207%20Appendices%201.1A%20to1.9A/Appendix-1.6E-Aircraft-Performance-Analysis-MH370-%289M-MRO%29.pdf#page=5). Weather inputs are derived from NOAA reanalysis.
