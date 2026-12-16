# The delayed-turn map can stay stable while specific holds fail

**Holds** · 15 December 2026 · Hub README lines 78, 79 at `7b0bba2`

Under the revised stock the zero-loiter 37–38°S share rises from 69.26% to 96.5%. The delay-allowed share moves only from 60.3% to 61.4% because the delay rule weights 0–35 minutes equally and omits the fuel cost of holding. All six published Study 15 holds run dry 35.6–37.5 minutes early using Study 08 burn (five at about 35.7). They were tuned to the old stock. The bound here covers FL320–338 only.

## Evidence and limits

burn.py and rank.py evaluate 500 commands at six stocks. holds.py and bound.py test the three specific maneuvers and the endurance bound. Study 08 consumption, NOAA winds and the satellite scoring assumptions are conditional.

## What would change this conclusion

A documented alternative fuel ledger or a dynamically feasible delay that meets timing and fuel jointly.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. The run also reported 10 successful file checksum checks. This result covers the replay scope above. The blind review upheld the scoped result. The revised wording passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 14](../../studies/14_master_bayesian_posterior/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE). The starting quantity comes from [Appendix 1.6E, Table 3](https://www.mot.gov.my/my/Laporan%20Siasatan%20Mh370/02-Appendices/Appendices%20Set%201%20-%207%20Appendices%201.1A%20to1.9A/Appendix-1.6E-Aircraft-Performance-Analysis-MH370-%289M-MRO%29.pdf#page=5). Weather inputs are derived from NOAA reanalysis.
