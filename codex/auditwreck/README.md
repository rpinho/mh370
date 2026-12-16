# Known wrecks failed the cross-sensor registration test

**Dead end** · 15 December 2026 · Hub README lines 92 at `7b0bba2`

None of four wrecks or four masked flags passed terrain alignment. Of 24 broader pairs, only GA1029 passed alignment. This did not establish repeat-object recovery. A translated copy of the same imagery recovered all 24 offsets. Cross-sensor repeatability remains unvalidated and the wider aircraft scan stays closed.

## Evidence and limits

score.py reruns the masked ten-pair pilot from GA image crops and selftest.py tests synthetic translations. check.py verifies the decode and the saved 24-pair diagnostic. The latter is a table check, not a fresh extraction of 43 contacts. The four flags were not used for tuning.

## What would change this conclusion

Several independently located, withheld wrecks recovered by a frozen cross-sensor procedure using external alignment evidence.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. The run also reported 2 successful file checksum checks. This result covers the replay scope above. The blind review upheld the scoped result. The revised wording passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 28](../../studies/28_unified_fork_a_targets/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE). Survey material where used is derived from [Geoscience Australia](https://www.ga.gov.au/scientific-topics/marine-and-coastal/showcase/mh370-data-release), governments of Australia, Malaysia and the People’s Republic of China. Traced layers where used are from [MH370 open search map](https://github.com/lilani-dk/mh370-open-search-map/tree/7a779dc13cc57818e70247addacd642502841dcd), CC BY 4.0. The supplied tables and crops are research derivatives.
