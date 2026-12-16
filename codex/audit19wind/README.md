# Direction averaging is step-sensitive in a fixed-speed drift control

**Holds** · 15 December 2026 · Hub README lines 37, 83 at `7b0bba2`

At 115 days with a six-hourly base wind, averaging unit directions instead of normalizing the monthly mean gave closer simulated endpoints in 22–27 of 31 paths depending on method and step. The coarse 27/31 and 194 versus 559 km are unconverged. At 30 and 15 minute RK4 steps the counts are 22 and 23, with median distances of 356 versus 505 and 355 versus 548 km respectively. Individual paths remain sensitive.

## Evidence and limits

The fixed 10 cm/s term rotated 20° is a separate flaperon experiment. Study 19 describes a percentage of rotated wind. The fixed term is not established there. With a monthly base the direction comparison has no clear advantage (24/31 at six hours, 19/31 with medians reversed at three hours, 16–18/31 in independent one-hour runs). For linear wind alone, monthly versus six-hour forcing moves endpoints by about 265–345 km. Simulated separations do not measure drift error against observations.

## What would change this conclusion

Drifter validation or a resolved forcing comparison supporting monthly treatment in the relevant current and wind regime.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. The RK4 check requires pyproj.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. The blind review requested a correction to the scope or interpretation. This revision incorporates it and passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 19](../../studies/19_windage_leeway_sweep/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE).

The ocean subset uses [BRAN2023](https://thredds.nci.org.au/thredds/catalog/gb6/BRAN/BRAN2023/daily/catalog.html) daily 2.5 m velocity at 0.1° spacing, packed scale 0.0003051851, 60–122°E and 47–13°S. Daily fields are interpolated linearly between noon timestamps. The wind subset uses [NOAA PSL NCEP R1 10 m Gaussian winds](https://psl.noaa.gov/data/gridded/data.ncep.reanalysis.html) with valid UTC already applied. The local input studies were flapnative and flapwindqc. The optional pack.py script accepts a root containing those folders. It is unnecessary for replay.

The five ocean files are consecutive time blocks. forcing.py loads them with wind.npz. Their arrays were checked against the original pack named in upstream.txt. test.py regenerates the three CSVs, verify.py cross-checks trajectories, score.py verifies the summaries and rk4.py repeats the independent step study. The optional pack.py produces the historical unsplit file.
