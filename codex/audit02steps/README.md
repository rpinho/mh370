# The 32.2°S single-station shadow depends on solver steps

**Holds** · 15 December 2026 · Hub README lines 36, 66 at `7b0bba2`

At 32.2°S, the published HA08s excess loss is 25.06/26.50 dB (channel/surface). A uniform 125 m cap gives 13.33/13.34 dB. The 125 m shallow / 250 m deep control gives 13.33/13.11 dB. At 7.8125 m range and 15.625 m depth spacing, the same scheme gives 6.75/7.02 dB. Independent PyRAM runs instead give 0.07–0.72 dB in-channel and −4.46 to −3.48 dB at the surface. Neither calculation establishes the physical loss or a robust 20 dB shadow.

## Evidence and limits

All 36 published Test 1 values change by 0.2–21.7 dB at 31.25 m. None reaches 20 dB at 31.25 or 62.5 m. The dual-station count remains 0/9 at those steps. See original.csv, paired.csv, split.csv and fine.csv. The default check uses smoke.py and check.py. paired.py rewrites the same split-step method. The separate referee solver uses PyRAM 1.3, the same GMRT and WOA18 transect, receiver window and seabed rule. See ram.txt or run python ram.py with PyRAM installed. Density ratio 1.8 is a separate sensitivity.

## What would change this conclusion

A converged, environmentally supported calculation retaining the high loss across step and reference choices.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python with NumPy, SciPy, pyproj, Pillow, Shapely, Matplotlib and xarray. Depth reading uses netCDF4 and the residual grid uses rasterio.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. The blind review upheld the scoped result. The revised wording passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 02](../../studies/02_sofar_318s_deepdive/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE). Terrain credits include [GMRT Synthesis](https://doi.org/10.1029/2008GC002332), CC BY 4.0. Acoustic sound-speed profiles use the NOAA World Ocean Atlas where applicable.
