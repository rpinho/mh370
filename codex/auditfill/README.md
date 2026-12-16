# Wider tiles reduce the area assigned default terrain

**Holds** · 15 December 2026 · Hub README lines 104 at `7b0bba2`

Wider tiles fill about 37,955 km². Terrain assigned by default falls from 21.97% to 0.28% of the ±40 NM area. This measures missing grid values. Some added relief is interpolated and unsearched cells keep survival one regardless of terrain. The shipped area replay does not establish ranking retention.

## Evidence and limits

The separate restricted-input run recorded 98.70% (B) and 100% (C) retention among the top 1% of positive-density cells in ±40 NM. Its posterior share in searched cells with default terrain fell from 12.14% to 0.22% (B) and 9.79% to 0.24% (C). These are unverified summaries in residual.csv and pockets.csv. area.py checks area and table consistency only. Missing tracks and footprints prevent a public replay of those posterior figures or a searched-only area calculation. The optional replay.sh argument is the original model data directory and requires the auditterrain sibling.

## What would change this conclusion

Independent survey support that changes the high-density cells, or accepted pass data replacing the search proxies.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

The area replay needs Python, NumPy, pyproj and rasterio. Full modelling also uses SciPy and Shapely.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. The blind review requested a correction to the scope or interpretation. This revision incorporates it and passed final review on 16 December 2026.

## Sources

Model inputs and adapted analysis code follow [the archived study](https://github.com/rpinho/mh370-armada-residual-map-2026/tree/094363dbd79252567e264fb7fee0ed4a42d178a4) and its [CC BY 4.0 terms](https://creativecommons.org/licenses/by/4.0/). The additional comparisons and compact replay are changes for this review. Terrain credits include [GMRT Synthesis](https://doi.org/10.1029/2008GC002332), CC BY 4.0. Acoustic sound-speed profiles use the NOAA World Ocean Atlas where applicable. Survey material where used is derived from [Geoscience Australia](https://www.ga.gov.au/scientific-topics/marine-and-coastal/showcase/mh370-data-release), governments of Australia, Malaysia and the People’s Republic of China. Traced layers where used are from [MH370 open search map](https://github.com/lilani-dk/mh370-open-search-map/tree/7a779dc13cc57818e70247addacd642502841dcd), CC BY 4.0. The supplied tables and crops are research derivatives.
