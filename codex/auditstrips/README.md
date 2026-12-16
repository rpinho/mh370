# Two Go Phoenix reports share background imagery

**Dead end** · 15 December 2026 · Hub README lines 92 at `7b0bba2`

Saved matches for GP-020 and GP-021 on line 17S show −92 and −93 row background shifts across three smoothing scales. Count the overlap once. The operator images on pages 41 and 44 are absent, so the shifts cannot be recomputed here. At roughly 3 m pitch, 92 rows means about 276 m, still unreconciled with about 376 m along line. Absolute placement remains unresolved.

## Evidence and limits

edge.py recomputes crop sensitivities and summary.py rechecks the registration decisions from saved tables. This compact replay excludes the operator images. The original image extraction and relative comparison are documented in the code.

## What would change this conclusion

Native line coordinates, independently tied landmarks or a verified repeat from the reciprocal view.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib. Image processing also uses Pillow, PyMuPDF and rasterio.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. The run also reported 10 successful file checksum checks. This result covers the replay scope above. The blind review upheld the scoped result. The revised wording passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 28](../../studies/28_unified_fork_a_targets/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE). Survey material where used is derived from [Geoscience Australia](https://www.ga.gov.au/scientific-topics/marine-and-coastal/showcase/mh370-data-release), governments of Australia, Malaysia and the People’s Republic of China. Traced layers where used are from [MH370 open search map](https://github.com/lilani-dk/mh370-open-search-map/tree/7a779dc13cc57818e70247addacd642502841dcd), CC BY 4.0. The supplied tables and crops are research derivatives. See the [Go Phoenix investigation reports](https://web.archive.org/web/20250708101947id_/https://mh370.radiantphysics.com/wp-content/uploads/2023/10/Contact-Investigation-Report-GP-merged.pdf).
