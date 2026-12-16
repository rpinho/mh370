# Go Phoenix reports do not yet validate cross-sensor recovery

**Dead end** · 15 December 2026 · Hub README lines 92 at `7b0bba2`

Of 43 evaluable native report positions seven pass the selected same-product test. After excluding earlier single-cell hits, zero of 35 do. No alignment passes in 20 sensor pairs covering 17 distinct sites. Repeated rows are not independent controls.

## Evidence and limits

check.py audits the saved pair, rank, translation and sensitivity tables. The replay is a table audit. It does not extract imagery or select new sites. High local contrast alone does not identify a wreck.

## What would change this conclusion

Independent withheld contacts with linked lines, known identity and demonstrably successful registration.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before regenerating results. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3 with its standard library.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. Independent review is pending.

## Sources

Reanalysis of [Study 28](../../studies/28_unified_fork_a_targets/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE). Survey material where used is derived from [Geoscience Australia](https://www.ga.gov.au/scientific-topics/marine-and-coastal/showcase/mh370-data-release), governments of Australia, Malaysia and the People’s Republic of China. Traced layers where used are from [MH370 open search map](https://github.com/lilani-dk/mh370-open-search-map/tree/7a779dc13cc57818e70247addacd642502841dcd), CC BY 4.0. The supplied tables and crops are research derivatives. See the [Go Phoenix investigation reports](https://web.archive.org/web/20250708101947id_/https://mh370.radiantphysics.com/wp-content/uploads/2023/10/Contact-Investigation-Report-GP-merged.pdf).
