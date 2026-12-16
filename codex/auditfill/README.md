# Wider terrain inputs reduce imputation without changing the leading regions

**Holds** · 15 December 2026 · Hub README lines 104 at `7b0bba2`

Default terrain falls from 21.97% to 0.28% of the ±40 NM band when filling only missing cells. About 37,955 km² gain values. Models B and C retain 98.70% and 100% of their highest-density percentile respectively. Total variation is 4.55% and 3.82%. A grid value can include interpolated relief.

## Evidence and limits

area.py recomputes the area from the derived terrain classes and checks saved posterior tables. To rerun the actual spatial models supply the original residual archive data directory as the only argument to replay.sh, with the auditterrain sibling present. The original restricted track inputs and their footprint are excluded. The default replay checks the summary level only. The underlying run held priors, search masks and detection settings fixed.

## What would change this conclusion

Independent survey support that changes the high-density cells, or accepted pass data replacing the search proxies.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before regenerating results. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python with NumPy, SciPy, pyproj, Pillow, Shapely, Matplotlib and xarray. Depth reading uses netCDF4 and the residual grid uses rasterio.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. Independent review is pending.

## Sources

Model inputs and adapted analysis code follow [the archived study](https://github.com/rpinho/mh370-armada-residual-map-2026/tree/094363dbd79252567e264fb7fee0ed4a42d178a4) and its [CC BY 4.0 terms](https://creativecommons.org/licenses/by/4.0/). The additional comparisons and compact replay are changes for this review. Terrain credits include [GMRT Synthesis](https://doi.org/10.1029/2008GC002332), CC BY 4.0. Acoustic sound-speed profiles use the NOAA World Ocean Atlas where applicable. Survey material where used is derived from [Geoscience Australia](https://www.ga.gov.au/scientific-topics/marine-and-coastal/showcase/mh370-data-release), governments of Australia, Malaysia and the People’s Republic of China. Traced layers where used are from [MH370 open search map](https://github.com/lilani-dk/mh370-open-search-map/tree/7a779dc13cc57818e70247addacd642502841dcd), CC BY 4.0. The supplied tables and crops are research derivatives.
