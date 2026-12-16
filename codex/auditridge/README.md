# Curtin’s ridge comparison has the opposite sign

**Holds** · 15 December 2026 · Hub README lines 137 at `7b0bba2`

The C2 test expects more loss over the shallower ridge. In the published 20 Hz curves, subtracting the 301.61° median from 302.36° over 5,800–6,000 km gives approximately −11.3 dB. A raster read gives −11.2, and the local calculation gives −11.8 or −11.7 with halved steps. At 5,977 km the near-surface and in-channel contrasts are −11.72 and +8.37 dB. The C2 factors 5.1 and 2.3 lack a common calibration target. The written gate still fails. C5 retains a discrepancy.

## Evidence and limits

summary.py reads digitized curves, simulated profiles and 405 paired cells. The two readings share one figure. digitize.py uses CMST report 2014-30 p.29 from the IMOS archive. The model uses PyRAM, WOA23 and GMRT. In the separate Rio comparison the caption says 800 m and the figure says 1,500 m. Both were tested. Run sh replay.sh full in a separate copy with PyRAM 1.3.0 for the slower simulations. Across the window comparisons the contrast spans −10.5 to −11.8 dB. Negative means less transmission loss on the shallower 302.36° path.

## What would change this conclusion

Raw reference fields with matched depths, environments and averaging, or a measured graded-ridge control.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with NumPy and SciPy. Geometry and plotting scripts can also use pyproj and Matplotlib. Digitization uses Pillow and pypdf. The optional full calculation uses netCDF4 and PyRAM 1.3.0.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. This result covers the replay scope above. The blind review upheld the scoped result. The revised wording passed final review on 16 December 2026.

## Sources

Model inputs and adapted analysis code follow [the archived study](https://github.com/rpinho/mh370-hydroacoustic-shadow-7th-arc-2026/tree/e24d231f07125a2eaf7693334d6c4523dece067c) and its [CC BY 4.0 terms](https://creativecommons.org/licenses/by/4.0/). The additional comparisons and compact replay are changes for this review. Compare [CMST 2014-30, Fig. 13 in the IMOS package](https://imos-data.s3-ap-southeast-2.amazonaws.com/IMOS/ANMN/Acoustic/MH370.zip) with [the registered criterion](https://github.com/rpinho/mh370-hydroacoustic-shadow-7th-arc-2026/blob/e24d231f07125a2eaf7693334d6c4523dece067c/FREEZE.md#L94-L97). The separate 7 Hz comparison uses [Fig. 5](https://link.springer.com/article/10.1007/s00024-020-02625-7#Fig5). Terrain credits include [GMRT Synthesis](https://doi.org/10.1029/2008GC002332), CC BY 4.0. Acoustic sound-speed profiles use the NOAA World Ocean Atlas where applicable.
