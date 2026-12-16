# A shallow box minimum is 14 km off the modeled path

**Holds** · 15 December 2026 · Hub README lines 137 at `7b0bba2`

The 704.4 m node is on the edge of the small box and 14.025 km off the 32.2°S to HA08S geodesic. The on-path high-grid minimum inside the box is 977.6 m, close to the 982.8 m coarse sill. The box cannot define the full propagation environment.

## Evidence and limits

closest.py and verify.py sample the WGS84 path in each GMRT tile and compare it to the archived geometry. See closest.csv.

## What would change this conclusion

An on-path survey or a validated three-dimensional propagation calculation that couples the offset feature to the receiver.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.14 with NumPy, SciPy, pyproj and netCDF4. The acoustic solver also uses PyRAM 1.3.0.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. The blind review upheld the scoped result. The revised wording passed final review on 16 December 2026.

## Sources

Model inputs and adapted analysis code follow [the archived study](https://github.com/rpinho/mh370-hydroacoustic-shadow-7th-arc-2026/tree/e24d231f07125a2eaf7693334d6c4523dece067c) and its [CC BY 4.0 terms](https://creativecommons.org/licenses/by/4.0/). The additional comparisons and compact replay are changes for this review. Terrain credits include [GMRT Synthesis](https://doi.org/10.1029/2008GC002332), CC BY 4.0. Acoustic sound-speed profiles use the NOAA World Ocean Atlas where applicable.
