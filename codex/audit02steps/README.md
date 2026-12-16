# The 32.2°S single-station shadow depends on solver steps

**Holds** · 15 December 2026 · Hub README lines 36, 66 at `7b0bba2`

At HA08s the published real-minus-flat loss is 25.06 dB in the channel and 26.50 dB at the surface. A matched 250 m range cap gives 25.65 and 29.34. Halving only the shallow step gives 13.33 and 13.34. With a 7.8125 m cap and 15.625 m depth spacing the losses are 6.75 and 7.02 dB. This removes the basis for calling that cell a robust 20 dB shadow. Other frequencies and physical detectability are unresolved.

## Evidence and limits

smoke.py checks both schedules. check.py regenerates the critical point including fine steps and compares two implementations at 250 and 125 m. paired.py implements a separate transform-based solver for the same equations. See original.csv, split.csv and fine.csv. The acoustic model and settings come from Study 02 with GMRT and WOA18 March profiles.

## What would change this conclusion

A converged, environmentally supported calculation retaining the high loss across step and reference choices.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before regenerating results. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python with NumPy, SciPy, pyproj, Pillow, Shapely, Matplotlib and xarray. Depth reading uses netCDF4 and the residual grid uses rasterio.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. Independent review is pending.

## Sources

Reanalysis of [Study 02](../../studies/02_sofar_318s_deepdive/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE). Terrain credits include [GMRT Synthesis](https://doi.org/10.1029/2008GC002332), CC BY 4.0. Acoustic sound-speed profiles use the NOAA World Ocean Atlas where applicable.
