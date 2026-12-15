# A second thermal check at finer resolution

The nearest NASA VIIRS I-band sample to the [bright DNB pixel](../dnb1855/README.md) was 73 m from its grid center. Its I4 and I5 brightness temperatures were **0.033 and 0.039 K below** the local median. The other low-light pixel had a nearest sample 147 m away with excesses of 0.013 and 0.164 K. No unusual combination of heat and short-wave excess appeared. This cannot rule out a light source smaller than a thermal footprint.

Using the original VNP02IMG and VNP03IMG arrays, the five valid samples within 500 m of the brighter center produced peaks of 0.122 K in I4 and 0.009 K in I5 above their respective 3–6 km backgrounds. Out of 4,096 comparison locations, 1,952 and 3,324 reached these levels respectively. Expanding to 1 km raised the maximum I4 minus I5 contrast to 0.545 K. It was matched by 193 comparison positions and 7 of 15 comparison nights. The nearest thermal sample to the second DNB cell is also ordinary. A spherical recomputation of all four peak windows shifts the results by less than 0.002 K.

These finer bands and [the M-band test](../native1855/README.md) share the same scanner, scene and control positions. Their null results cannot be treated as independent experiments. March 17 and 18 failed the strict zero quality flag rule. [The output](result.txt) includes row and column sensitivities. The viewing angle and scan timestamps match the low-light observation.

## Replay

See the [plan](PLAN.md), [calibration](METHOD.md), [input hashes](sources.json) and [observations](observations.csv). Run `sh replay.sh` with Python 3.12, NumPy, SciPy and pyproj. Optional raw check with h5py and a directory containing the 36 original NASA products, either flat or grouped by date, runs with `sh replay.sh /path/to/files`. The separate source extraction expects the original cache layout. Geolocation supplies mirror side and scan quality. Radiance files supply band flags. All three scan times must match.

The script recovers 4,096 synthetic positive and negative signals of 10 K and rejects every displaced injection. Permutation puts a planted sample back in the window 228 times, consistent with selecting 4 of 140 samples containing two planted values. This validates the calculation at strong contrast. It provides no calibrated point-source detection limit. Comparison apertures can overlap and include clouds. Negative cold scores indicate even the coldest sample was warmer than the median. Counts describe this particular scene.
