# A · The residual-map leader depends on how regions are defined

**Holds** · 15 December 2026 · Hub README lines 104 at `7b0bba2`

The frozen Model C leader reproduces (17.212% mass in 2,396.2 km²). On the published 2,000 sensitivity draws it leads 2,000 times if boundaries stay fixed, but only 828 times if regions are extracted again and any overlap counts. Exact-radius masks give 840. These frequencies describe model sensitivity. They do not assign a probability to the aircraft's location.

## Evidence and limits

[FREEZE §5](https://github.com/rpinho/mh370-armada-residual-map-2026/blob/094363dbd79252567e264fb7fee0ed4a42d178a4/FREEZE.md) promised pocket ranks. [Suite 3](https://github.com/rpinho/mh370-armada-residual-map-2026/blob/094363dbd79252567e264fb7fee0ed4a42d178a4/src/null_calibration.py) varied radius (3–8.5 km), image floor (0–0.5) and tracking completeness (0.65–0.98). Its four summaries concern area and mass. The released trial output contains no regional rank test. Both leaders are south of 34.5°S.

The reconstruction uses the top 4% of positive densities in ±40 NM, eight neighbours, 15 km² minimum and integrated mass rounded to five decimals. Baseline ranks 9 and 10 tie at that precision. With Jaccard overlap ≥0.5, the first region stays first in 779 interpolated draws (776 exact). The same three regions occupy the first three ranks in order in just 95 draws under either method. Interpolation changes the leading family in 12 draws.

Equal-area comparisons use cell centres in an azimuthal equidistant plane around the published C and B leaders (35.707°S, 92.632°E and 37.740°S, 88.530°E). Under Model C the C disk wins 1,644/2,000 at nominal 100 km², 1,291/2,000 at 1,000 km² and 986/2,000 at 3,000 km² with interpolation. Use 1,644 in place of the earlier 1,705. Realized disk areas differ from nominal by up to 1.7% at 100 km². Under Model B the B centre wins throughout.

At radius 5.5 km and completeness 0.85 the leader flips at floor 0.217453. A single entering cell (37.455°S, 88.945°E) joins southern components while one northern cell leaves. Posterior total variation across the bisection bracket is below 2 × 10⁻¹⁵. This is a connectivity transition, with no abrupt change in the underlying density.

## What would change this conclusion

A justified low floor would narrow the claim. All 763 interpolated draws below 0.1919 kept the original leader. A separately calibrated image model or prespecified search area could change the comparison. The [scene test](../auditobjects/) provides no such calibration.

## Replay

Run `sh replay.sh` from a fresh copy of this folder. Set `PYTHON` to select the interpreter. The script checks inputs.sha256 before and after execution. Python 3.12 and NumPy suffice. check.py recalculates rankings and disk wins from s2_draws.npz and checks the recorded sweep against the bridge diagnostics in s5_diag.json. It does not regenerate the spatial fields.

## Clean replay

Passed in a separate copy. The default checks use evidence and code from the independent review. This packaging passed final review on 16 December 2026.

## Sources and full rebuild

The reference is the [residual map at 094363d](https://github.com/rpinho/mh370-armada-residual-map-2026/tree/094363dbd79252567e264fb7fee0ed4a42d178a4) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The reconstruction adapts the blind referee's analysis and uses the published model for the underlying grid, loaders and detection functions. The default replay uses derived evidence. No raw tracks, track footprints or claim of accepted coverage are included.

For an optional upstream rebuild use a separate working copy, the release's Python environment, and only data you are authorized to use. Export MODEL as the release root containing src and DATA as its original data directory including the tracking inputs. Work from this folder. The rebuild writes intermediate spatial data locally. Keep those intermediates out of the repository.

Create cache and out directories. Run the scripts in rebuild/ in order, build_cache.py, s1_baseline.py, s2_draws.py, s3_analyse.py, s4_sweep.py and s5_diag.py. The original digitizations, calibration summary and published region table are in inputs/. Compare the generated out/ diagnostics with the supplied records. The full 2,000 exact-mask computations are expensive.
