# A crop edge changes the rank of a delayed-turn cell

**Holds** · 15 December 2026 · Hub README lines 78, 81 at `7b0bba2`

Near 34.125°S, 94.303°E the early mask stops close to a 94.345094°E crop edge. Native imagery changes the earlier image fraction from 63.410% to 99.242% and the modeled detection probability from 0.511 to 0.794. The narrow delayed-turn cell falls from rank 2 to 36 through 2018, or 2 to 34 after the four later modeled phases at 5.5 km. Its earlier posterior share falls from 2.041% to 0.891%. Image presence does not certify acceptance.

## Evidence and limits

detail.py recounts the cell on two lattices using the included binary image crops. review.py and tests.py replay the corridor sensitivity with fixed sampled masks, terrain and model weights. See detail.csv and differences.csv. The full imagery and track archives are excluded. The optional rebuild.sh requires the upstream local datasets.

## What would change this conclusion

Operator-quality coverage polygons or a revised native aggregation that changes the sampled cell or rank.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before regenerating results. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib. Native raster processing also uses rasterio and Shapely.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. The run also reported 5 successful file checksum checks. This result covers the replay scope above. Independent review is pending.

## Sources

Reanalysis of [Study 14](../../studies/14_master_bayesian_posterior/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE). Terrain credits include [GMRT Synthesis](https://doi.org/10.1029/2008GC002332), CC BY 4.0. Acoustic sound-speed profiles use the NOAA World Ocean Atlas where applicable. Survey material where used is derived from [Geoscience Australia](https://www.ga.gov.au/scientific-topics/marine-and-coastal/showcase/mh370-data-release), governments of Australia, Malaysia and the People’s Republic of China. Traced layers where used are from [MH370 open search map](https://github.com/lilani-dk/mh370-open-search-map/tree/7a779dc13cc57818e70247addacd642502841dcd), CC BY 4.0. The supplied tables and crops are research derivatives.
