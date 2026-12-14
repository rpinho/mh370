# Private Boeing export audit

Use only boeing.zip, original source links and local primary documentation. No radio models or other workers' numerical results. Inspect ZIP entries, provenance and what is actually documented about rounding. Verify cadence and precision of all ten cases. Distinguish representational resolution from accuracy of measurements or interpolation.

Test integer-foot height lattice, horizontal fixed-point lattice, binary-degree increments scaled by 60 nautical miles and a candidate latitude-dependent longitude factor. Check candidate fits on held-out rows and other cases. Explicitly test failures of alternative scales. Compare reconstructed coordinate steps and round-to-nearest versus truncation bounds with ±2 m horizontally and ±0.5 ft vertically. Evaluate whether a spatial datum, chart convention or rescaling has a larger impact than a digitization unit. Do not assume an unverified geographic origin.

For finite differences, derive joint error constraints from shared samples. Compare deterministic extrema, synthetic independent rounding and correlated examples on thousands of seeded controls. Quantify one-second and longer-baseline effects and contrast chart export error with finite sampling or projection artifacts. Do not claim statistical calibration from lattice detection. Replay in a private clean clone without any network or publication.
