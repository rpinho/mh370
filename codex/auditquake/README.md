# The December 2001 earthquake is a weak control for the 32.2°S path

**Dead end** · 15 December 2026 · Hub README lines 137 at `7b0bba2`

The end of the original GMRT grid is short by 12 or 18 samples. Substituting NOAA ETOPO1 or continuing the last valid depth changes the wide-window estimate by at most 0.00055 dB. The received path geometry still differs from the candidate ridge crossing.

## Evidence and limits

bearings.py checks 405 paths. control.py check uses archived field results to verify the two end treatments. The supplied tail contains coordinates and elevation only. The numerical agreement concerns these continuations, not the seismic source or detectability.

## What would change this conclusion

A well-characterized event on the same propagation geometry with independently measured received levels.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before regenerating results. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.14 with NumPy, SciPy, pyproj and netCDF4. The acoustic solver also uses PyRAM 1.3.0.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. The run also reported 3 successful file checksum checks. This result covers the replay scope above. Independent review is pending.

## Sources

Model inputs and adapted analysis code follow [the archived study](https://github.com/rpinho/mh370-hydroacoustic-shadow-7th-arc-2026/tree/e24d231f07125a2eaf7693334d6c4523dece067c) and its [CC BY 4.0 terms](https://creativecommons.org/licenses/by/4.0/). The additional comparisons and compact replay are changes for this review. Terrain credits include [GMRT Synthesis](https://doi.org/10.1029/2008GC002332), CC BY 4.0. Acoustic sound-speed profiles use the NOAA World Ocean Atlas where applicable. tail.npz contains only the latitude, longitude and altitude arrays from the NOAA grid. See source_hashes.json for the original file digest.
