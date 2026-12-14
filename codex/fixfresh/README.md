# The ship moved 113 m between the latest two fixes

The [16:00 UTC position on December 13](https://github.com/trise5631/trise5631.github.io/blob/7c758d970676c4f58b568a1a6fe360735f27c5cc/tracking.js) preserves all 1,045 earlier times, positions, speeds and directions in the [previous snapshot](https://github.com/trise5631/trise5631.github.io/blob/a1d1ffe4f71dfdcf90e15d0717e778c726f5a192/tracking.js). The ship was 183.21 km from A and 153.04 km from sample 13102. None of the 22 reference points had a new closest approach since December 6.

The smallest margin over an earlier fix was 138.59 km. A 50 km/h hypothetical speed limit would allow up to 25 km travel during this half hour, still too little to change the result. The last column of [compare.csv](compare.csv) uses the much shorter direct geodesic. This comparison concerns only the surface vessel. A short displacement cannot establish a deployment or collection.

Computed speed from the previous half hour was 0.1214 knots. The display gives 0.1 knots and no heading. This matches the earlier speed rule. Run `python3 -B calculate.py` with NumPy and PyProj. For the original prefix test append the earlier and later tracking.js paths in that order. Both hashes are pinned. Data from MH370-CAPTION, with derived distances and a local replay subset. Private research only.
