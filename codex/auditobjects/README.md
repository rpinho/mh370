# B · The March satellite objects cannot calibrate the image floor

**Holds** · 15 December 2026 · Hub README lines 104 at `7b0bba2`

Within the 23 March 2014 scenes the three-origin mixture scored above 0.5 in 14/216 design cases (median 0.325). The primary origin alone did so in 9/216 (median 0.377). Neither reliably distinguishes grade 5 from grades 1–3. A weak reversal also falls within label-permutation variation. These data neither confirm nor reject an origin.

## Evidence and limits

Grade 5 means probably human-made. No class identifies aircraft debris. The same four scenes helped define the origins. Only three have grade 5. Scene 4 contains 36 of 70 objects and nine of the 12 grade-5 rows. Valid-pixel masks are missing, so the test scores matched positions and cannot score absences.

[The frozen plan](inputs/PLAN.md) compares within-scene pairs, with inverse cluster-size weights at 250 m and equal scene weights. A score of 0.5 is a tie in expected discrimination. The main design crosses three current products, two winds, two scrambled Sobol draws and three smoothing widths with six scoring variants. Each case averages leeway 0%, 1.2% and 3%. The 216 cases reuse data and are strongly correlated. They are not 216 trials of significance.

Weights proportional to peak height times variance give 4/36 above 0.5 on the base contrast. Literal heights give 12/216 across variants. The direction changes with scene, current and smoothing. The planned consistency rule fails. Unrelated-flotsam floor values remain assumptions in the [rank test](../auditranks/).

## What would change this conclusion

Independent regrading, imagery outside the origin-selection sample, valid-pixel masks and independently validated transport at sub-scene scales could provide a stronger test.

## Replay

Run `sh replay.sh` from a fresh copy of this folder. Set `PYTHON` to select the interpreter. The script checks inputs.sha256 before and after execution. Use Python 3.12 with NumPy, SciPy, pyproj and Matplotlib. transport.py integrates 73,728 paths including the partial-current control. No trajectory left support. Control endpoints agreed within 0.12 m. refscore.py rebuilds the catalogue contrasts. check.py tests the counts. Generated files go to out/. The reference scores, denominators and control checks are in reference/.

## Clean replay

Passed in a separate copy. The default checks use evidence and code from the independent review. This packaging passed final review on 16 December 2026.

## Sources

The [residual-map release](https://github.com/rpinho/mh370-armada-residual-map-2026/tree/094363dbd79252567e264fb7fee0ed4a42d178a4) supplies the CSIRO origin kernels. inputs/objects.csv transcribes the Geoscience Australia Pléiades object tables with table and page identifiers. footprints.csv contains estimated outer windows. The independent replay uses [HYCOM](https://www.hycom.org/), [BRAN2020 and BRAN2023](https://thredds.nci.org.au/thredds/catalog/gb6/BRAN/catalog.html), [NOAA geostrophic currents](https://coastwatch.noaa.gov/) as a partial control, and [NOAA PSL NCEP winds](https://psl.noaa.gov/data/gridded/). The NOAA variables are repacked as arrays without file-level metadata, with the original digest in upstream.txt. The prior endpoint checks share the forcing. Reproducing them validates implementation only.
