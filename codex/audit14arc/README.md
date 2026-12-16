# A small cross-track prior shift changes the leading cell

**Holds** · 15 December 2026 · Hub README lines 78 at `7b0bba2`

In the wide delayed model a 2.3442 NM outward shift switches the highest-ranked bin between centers 185.47 km apart. This measures sensitivity to a prior. It does not relocate the reference arc.

## Evidence and limits

The replay uses WGS84 geometry and numerical quadrature against the published grid. A 20,000 ft reference line and the endpoints of the offset distribution have different roles.

## What would change this conclusion

An independent constraint on the cross-track distribution that separates the competing cells.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before regenerating results. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. The run also reported 11 successful file checksum checks. This result covers the replay scope above. Independent review is pending.

## Sources

Reanalysis of [Study 14](../../studies/14_master_bayesian_posterior/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE).
