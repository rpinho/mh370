# Seven labeled terrain tiles match GMRT exactly

**Holds** · 15 December 2026 · Hub README lines 36, 66, 104 at `7b0bba2`

All 3,938,081 finite depths and 10,037 missing values match seven Study 04 GMRT crops. This rules out independent validation by those arrays, while the delivery route and survey mix remain unknown. On 194,836 common pixels the RMS is 12.71 m with corner sampling, 10.27 m with half a pixel on both axes, and 3.43 m with half a pixel in latitude only. The best tested shift (+0.05 x, +0.50 y) gives 3.35 m. The comparison cannot assign the longitude error to either grid.

## Evidence and limits

identity.py verifies all 14 source file hashes and uses metadata to set crop columns. bathy.py uses the high grid from sibling audit02steps. compare.py compares point membership with traced progress and the original outline. The tile identity concerns relief only. Native search-sonar acceptance remains unknown. See identity.csv, alignment.csv and groups.csv. bathy.py prints the two-axis scan separately from alignment.csv, which contains only equal-axis offsets. The native lattice spans about 191–206 m. Traced 2018 shading contains 437 of 441 inner-band points versus 441 in the broad outline. The four differences are within 310 m of the boundary.

## What would change this conclusion

A documented independently sourced relief layer, and direct operator records for sonar acceptance.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python with NumPy, SciPy, pyproj, Pillow, Shapely, Matplotlib and xarray. Depth reading uses netCDF4 and the residual grid uses rasterio.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. The blind review requested a correction to the scope or interpretation. This revision incorporates it and passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 04](../../studies/04_oi2018_holidays/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE). Terrain credits include [GMRT Synthesis](https://doi.org/10.1029/2008GC002332), CC BY 4.0. Acoustic sound-speed profiles use the NOAA World Ocean Atlas where applicable. Survey material where used is derived from [Geoscience Australia](https://www.ga.gov.au/scientific-topics/marine-and-coastal/showcase/mh370-data-release), governments of Australia, Malaysia and the People’s Republic of China. Traced layers where used are from [MH370 open search map](https://github.com/lilani-dk/mh370-open-search-map/tree/7a779dc13cc57818e70247addacd642502841dcd), CC BY 4.0. The supplied tables and crops are research derivatives. Compare [the narrow tiles listed in the archived manifest](https://github.com/rpinho/mh370-armada-residual-map-2026/blob/094363dbd79252567e264fb7fee0ed4a42d178a4/data/manifest.json) with [the public wide-grid provenance](../../studies/04_oi2018_holidays/data/bathy/bathy_provenance.json). The [GeoTIFF pixel-area convention](https://docs.ogc.org/is/19-008r4/19-008r4.html) puts centers half a pixel from the corner.
