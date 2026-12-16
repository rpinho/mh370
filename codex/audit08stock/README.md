# The fuel baseline changes which commands survive

**Holds** · 15 December 2026 · Hub README lines 72, 78 at `7b0bba2`

Study 08 assumes 38,000 kg at 18:25:27. Boeing’s modelled Table 3 estimate is 73,908 lb (33,524 kg) near 18:28:06. Adding back 159 s of modelled burn gives 33,854 kg. With 500 kg unavailable, all 18 timing passes among the 55 published commands have negative final margins. None of the original six strict commands survives. Two replacements exhaust fuel 292 and 88 s before 00:17:29. The nearest −304 kg margin becomes about +197 kg with no deduction.

## Evidence and limits

source.py and direct.py replay all 55 commands. Baseline margins agree within 0.05 kg. Strict requires timing RMS ≤60 µs, frequency RMS ≤12 Hz and absolute margin ≤1,000 kg. The wider comparison uses timing and ±1,500 kg. direct.csv records passage and shortfalls. Rows 18 and 36 duplicate one command. Fuel after exhaustion is accounting for unmet demand. Additional continuity tables reuse supplied fitted commands. Use sh replay.sh --refit to refit in a separate copy. extended.py checks the cumulative 455-command grid. Of 203 timing passes, 14 finish with nonnegative margin but fail frequency. Eighteen strict cases cluster at 37.08–37.95°S (FL370–400, Mach 0.83–0.84). The best five by margin run dry 95 s before to 62 s after 00:17:29. Across all 18 the range is 533 s early to 62 s late. None lasts to 00:19:29. At 34,136 kg three strict cases have positive margin. Distinguish the assumed power-loss cutoff from the final accounting time.

## What would change this conclusion

A reconciled fuel record at the same epoch, or commands that meet the radio and endurance checks under a supported alternative burn model.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. The run also reported 26 successful file checksum checks. This result covers the replay scope above. The blind review upheld the scoped result. The revised wording passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 08](../../studies/08_fuel_wind_envelope/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE). The starting quantity comes from [Appendix 1.6E, Table 3](https://www.mot.gov.my/my/Laporan%20Siasatan%20Mh370/02-Appendices/Appendices%20Set%201%20-%207%20Appendices%201.1A%20to1.9A/Appendix-1.6E-Aircraft-Performance-Analysis-MH370-%289M-MRO%29.pdf#page=5). Weather inputs are derived from NOAA reanalysis.
