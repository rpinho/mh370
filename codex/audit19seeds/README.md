# Catalogue choice and particle seeds both change the win count

**Fragile** · 15 December 2026 · Hub README lines 37, 83 at `7b0bba2`

With 0.012 Stokes and 14-day lag, NCEP yields 100/100 band wins for the original ten, 98/100 for the register ten and 80/100 with the earlier Mossel Bay photograph date. Omitting D10 alone gives 100/100 with only 0.059 dex minimum margin. The original 100 is itself fragile. It loses 1/8 repeat comparisons under each wind product. Register losses are 0/8 for NCEP and 1/8 for Metop-A.

## Evidence and limits

compare.py scores the saved particle kernels from 25 flaperon and four panel simulations per wind choice. recheck.py reconstructs recovery, temperature and Australian non-recovery terms. The contrast is 34.5–35.5°S against 37–38°S, not the probability that either band is correct. stress.py reuses only the affected settings for repeat seeds. No new advection is required. Four additional seeds cover just the 2.5%, −25° flaperon and 0.6% or 1.0% panel settings. The referee’s deterministic quadrature gives two original Metop-A losses including one at −0.007 dex. Differences of about 0.02 dex matter near zero. The replay checks all ten catalogue rows against config.py and prints the photo-dated and repeat results for both winds.

## What would change this conclusion

Replicated reversals over independent seeds and defensible observation-effort and catalogue choices.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. The blind review requested a correction to the scope or interpretation. This revision incorporates it and passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 19](../../studies/19_windage_leeway_sweep/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE). See the [32-item Ministry summary](https://www.mot.gov.my/en/Laporan%20MH%20370/Summary%20of%20Debris%20Recovered%20-%20Updated%2030%20Dec%202018.pdf) and the [catalogue import](../../studies/19_windage_leeway_sweep/windage_leeway_sweep.py#L42-L53) (upstream commit `bf379db0e5eae09058db23cf14bacd6e2e33e3db`, src/config.py lines 96–105, digest in source_hashes.json). The local register transcription records ambiguity explicitly.
