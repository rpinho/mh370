# Private ship-motion check from observations alone

Run `python3 turns.py | diff -u result.txt -` here (Python 3.15.2). The two inputs are checksum-checked copies of the supplied first-bin and additional depth extracts. The latter carries no QC columns. Its quality-1 selection is taken as supplied. All extra-depth indices match good first-bin rows. Use physical depth, since column indices vary. Exclude first bins other than 52.34 m. GPS uses all timestamped positions independently of current QC.

## Interpretation

The near turn by itself does **not** establish a correction. Write velocity as east + i north. The coefficient β describes an additive apparent current β × ship velocity. Positive imaginary β points to port. A formula in north + i east with observed = ship + K × (true − ship) maps to K = 1 − conjugate(β) if the transformed ocean term has no residual covariance with ship motion.

The three navigation-defined windows [48,117), [485,530), [1356,1401) are offsets from index 1731468. They cover every >1.5 m/s change between adjacent ~10 min averages, grouping consecutive maneuvers. The paired 52 and 244 m mean avoids letting available depth vary within a window. Remove a separate constant and time slope from each window's currents and centered ~4 min navigation velocities. Estimate β by complex least squares, preserving east-north geometry. Leverage is residual navigation energy.

|Peak distance (km)|Pairs|Weight|Re β|Im β|Translated radius (95%)|
|---:|---:|---:|---:|---:|---:|
|865|40|85.9%|−.02167|+.04093|.01901|
|556|30|9.1%|−.01272|+.01103|.04411|
|50|39|5.0%|+.03232|−.00050|.05825|

The remote double turn appears in both halves, also at 484 and 1012 m. Its 52 minus 244 m difference is small relative to translated shear. The pooled β of −.01814 + .03614i exceeds all 6000 reference draws. Omitting the first episode gives +.00337 + .00691i against a radius of .03405. Equal episode weighting gives −.00069 + .01715i. The alternative median of short pairwise ratios supports the first event but responds to repeated records at the second. Pairs share observations. Use the detrended result as a description of each event, since the ratio estimator retains underlying gradients. The separation of first vs rest does not exceed the sum of their 97.5% radii. These data also cannot establish a changing calibration.

At 50 km the local-only reference radius is .04276 (13/108 at least as large as the observed modulus), compared with .05825 throughout the track (386/1066). Under transfer of those errors the corresponding upper apparent speeds are .249 and .300 m/s at 3.311 m/s. A 1° transverse injection passes the local threshold only 8–10% of the time. The coefficient discrepancy from the first two events is .06566. The predictive comparison in the output treats that remote fit as fixed, understating uncertainty.

## Checks and limits

Translate complete navigation templates onto other contiguous passages with a ten-row buffer. Preserve recipient gaps, temporal structure and shared depth signals. Draw nonoverlapping passages within each replicate. The local windows overlap heavily (only three can be disjoint) and carry 20–32 pairs vs 39 at the event. The radii describe sensitivity under transferable quiet-passage variability. They have no guaranteed frequentist coverage or independence. Selecting maneuvers, depth availability, sea-state changes, true coherent flow and turn-dependent navigation error can all defeat transfer. Centered GPS approximates ship motion over ground. It lacks heading and exact ensemble timing. Changing width or shifting one sample barely affects the pooled estimate. A constant offset is unobservable here. A true current proportional to ship velocity is exactly confounded. A depth difference cancels both this counterexample and common measurement errors.

For each multi-episode fit, 6000 resamples set a radial threshold and another 6000 test it. Injection power uses linearity, checked with 2000 raw complex injections per fit including exact shear cancellation. Axial power order is positive real, negative real, positive imaginary, negative imaginary. Fully scrambled pairs pool different water masses, inflating pooled false alarms to 17.3% with a contiguous-window cutoff. Their own cutoff gives 4.55%. Neither resampling scheme creates independent voyages. No unconditional numerical calibration bound follows.
