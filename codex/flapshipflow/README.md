# December 2014 shipboard currents west of Réunion

Private. One transect. The ship measured westward flow on average where both ocean models predicted eastward flow. Neither this sign nor the disagreement identifies a surface drift route.

[Ship data](../../flapgauge/src/README.md) from the Copernicus FNCM archive. [BRAN2023](https://thredds.nci.org.au/thredds/catalog/gb6/BRAN/BRAN2023/daily/catalog.html) and [HYCOM](https://tds.hycom.org/thredds/dodsC/GLBv0.08/expt_53.X/data/2014.html) queries and hashes are in the sources CSVs. All velocities in m/s. Positive east.

* test.py uses 907 of 1,418 profiles with good flags at 52.34 m. Daily BRAN interpolation at depth uses 172 local profiles. Three of 48 shifted dates perform at least as well. Synthetic checks cover 24,576 injected currents and 4,096 dry points.
* common.py restricts the daily near comparison to 155 profiles shared with HYCOM. Eastward means were −0.118 observed, +0.037 BRAN, +0.159 HYCOM. East signs agreed on 3 and 10 profiles respectively. Mean vector errors were 0.188 and 0.335 versus 0.258 for zero flow. The seven longitude segments are parts of one passage.
* bins.py and shear.py require paired valid velocities and complete interpolation. At 1,012.34 m reference depth, sign agreement on 68 profiles rises from 3 to 60 after subtracting the simultaneous deep current from the shallow one in observations and BRAN. A common offset cancels by construction. Real currents can also be shared between depths.
* matched.py is a follow-up using the same 47 local profiles at all depths. Raw agreement is 1/47. For shallow minus 244, 484 and 1,012 m, agreement is 9, 24 and 40 of 47. Mean vector error changes from 0.189 to 0.204, 0.186 and 0.122. With equal weights on five UTC hour bins the signs agree in 0, 2 and 5 bins respectively versus 0 raw. These bins are correlated. The improvement depends on reference depth even at fixed locations.

[Independent reconstruction](../../flapshipref/src/README.md) also found the discrepancy. A reciprocal line or an independently calibrated same-depth measurement is needed to separate model and instrument errors. No beaching prediction.

Run sh replay.sh in a fresh sibling clone with the hashed external caches and existing Python environments available. PLAN, ALTERNATE and SHEAR record the sequence of decisions. CSVs specify the comparisons actually run.
