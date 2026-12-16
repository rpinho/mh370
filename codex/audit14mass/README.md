# Study 14 uses the full corridor for its quoted miss probabilities

**Holds** · 15 December 2026 · Hub README lines 78, 81 at `7b0bba2`

The 22.73% and 23.43% values integrate the full ±40 nautical mile prior. Joint probability of a miss and location inside ±20 is 21.52% and 22.34% of the original prior. Conditioning on a miss uses another denominator. Keep the three quantities separate.

## Evidence and limits

audit.py and independent.py reconstruct the mass and conditional updates from the archived 960-cell priors and survival grids for Studies 14 and 17. See mass.csv, update.csv and rank.csv. These are model probabilities, with the search masks held fixed. Renormalizing the prior within ±20 NM before computing the miss probability gives 22.54% and 23.41%.

## What would change this conclusion

A different normalized prior or an explicit alternate calculation producing the quoted values inside ±20.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. The run also reported 3 successful file checksum checks. This result covers the replay scope above. The blind review upheld the scoped result. The revised wording passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 14](../../studies/14_master_bayesian_posterior/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE). Survey material where used is derived from [Geoscience Australia](https://www.ga.gov.au/scientific-topics/marine-and-coastal/showcase/mh370-data-release), governments of Australia, Malaysia and the People’s Republic of China. Traced layers where used are from [MH370 open search map](https://github.com/lilani-dk/mh370-open-search-map/tree/7a779dc13cc57818e70247addacd642502841dcd), CC BY 4.0. The supplied tables and crops are research derivatives.
