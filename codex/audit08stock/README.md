# The fuel baseline changes which commands survive

**Holds** · 15 December 2026 · Hub README lines 72, 78 at `7b0bba2`

Study 08 starts with 38,000 kg total at 18:25:27. Boeing Appendix 1.6E Table 3 gives 73,908 lb or 33,524 kg near 18:28:06. Adding back 159 seconds at the final modeled leg rate gives 33,854 kg at the study start. With 500 kg unavailable, all 18 timing passes have negative final margins. None of the six original strict rows survives. Two different commands pass the tolerance with margins of −611 and −304 kg but reach exhaustion 292 and 88 seconds before the assumed 00:17:29 cutoff. The cutoff and burn assumptions are conditional.

## Evidence and limits

source.py and direct.py replay all 55 commands. Baseline margins agree within 0.05 kg. Strict requires timing RMS ≤60 µs, frequency RMS ≤12 Hz and absolute margin ≤1,000 kg. The wider comparison uses timing and ±1,500 kg. direct.csv records passage and shortfalls. Rows 18 and 36 duplicate one command. Fuel after exhaustion is accounting for unmet demand. Additional continuity tables reuse supplied fitted commands. Use sh replay.sh --refit to refit in a separate copy.

## What would change this conclusion

A reconciled fuel record at the same epoch, or commands that meet the radio and endurance checks under a supported alternative burn model.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before regenerating results. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. The run also reported 26 successful file checksum checks. This result covers the replay scope above. Independent review is pending.

## Sources

Reanalysis of [Study 08](../../studies/08_fuel_wind_envelope/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE). The starting quantity comes from [Appendix 1.6E, Table 3](https://www.mot.gov.my/my/Laporan%20Siasatan%20Mh370/02-Appendices/Appendices%20Set%201%20-%207%20Appendices%201.1A%20to1.9A/Appendix-1.6E-Aircraft-Performance-Analysis-MH370-%289M-MRO%29.pdf#page=5). Weather inputs are derived from NOAA reanalysis.
