# GP pairs and survey line placement

**Sixteen of 18 selected pair midpoints fall within 37 m of an independently predicted surface line.** Neighboring lines are about 1,600 m apart. The two blanks in those pairs typically sit on opposite sides of one line, approximately 400 m from its center. Their separation is about half a line spacing. The plausible alternatives include paired side-image regions on one pass, selective editing and line-dependent image processing. The geometry alone cannot distinguish these from a recording interruption affecting both sides. There is no paired sensor telemetry, shared incident time or documented failure here.

## Independent spacing and phase

The frozen design is PLAN.md at c5f002d. The 18 pairs in pairs.csv come from markgeo15's exploratory GP4 screen. Selection already required 750–850 m separation and 130–140° axial orientation, so angle and width are descriptive. A prior December 2014 reconstruction around pair 13 suggested a 1.6 km array. No target vector, expected pitch or target phase went into fitting. Neither displacement nor clustering removes earlier exploratory selection.

The 33 local aisphase regional extracts span May 2014 through January 2017. Within the analysis box 2,106 of 14,806 timestamped reports have 1.3–2.4 kt speed and valid course. All 2 km target disks were excluded when learning each local axis and array from reports within 15 km. For each site, 31–59 aligned observations passed. Circular concentration was searched over 400–4,000 m, plus or minus 4° around the local modal course, with longest near-tied peak preferred. All sites passed. Fitted headings are 44.15–45.25° and pitch 1,600–1,610 m. The small-area pairs 3 and 4 are exceptions to central alignment at 588 and 176 m offsets. They occupy a single cluster.

| Original features | Pair | Line pitch m | Predicted line minus midpoint m | Blank positions relative to line m |
|---|---:|---:|---:|---:|
| 205/206 | 10 | 1600 | +10.8 | −428, +406 |
| 671/674 | 17 | 1600 | −36.0 | −377, +449 |
| 723/725 | 12 | 1600 | −17.4 | −385, +420 |
| 931/935 | 13 | 1600 | −12.4 | −377, +402 |

Several shorter harmonics scored comparably. The independent gap check in CHECKS.md sorted cross-line positions and took medians in groups split by 100, 150 or 250 m. Median local gap was 1,598.55 m for all three choices, 1,602.50 m requiring repeated reports per group. Early data through June 2015 alone give 1,600 m at all sites. Later data are too sparse locally. These checks use many of the same records.

## Controls

Single-linkage grouping at 15 km gives 10 clusters. Each cluster has equal weight and receives one random phase displacement, preserving local orientation and within-group phase differences. Across 65,536 controls the upper tails corrected for two tests were .000031 for both midpoint cosine and quarter-position error. Mean absolute endpoint error was .0345 pitches for a line between the blanks versus .4733 for a pair of adjacent lines. Among the 13 pairs outside the original 2.5 km neighborhoods, adjusted tails were .000061 and .000031. Removing pair 13's cluster leaves both at .000031. Using 30 km gives five clusters and .000061 and .000031 for the full sample. See null.csv.

A conservative stress test with one phase shared across all 18 sites weakens these comparisons to .0628 and .0081. Both are conditional on the fitted array. Physical coherence of repeated lines, selection of enclosed blanks within surveyed regions, common geometry of survey boundaries and reuse of reports reduce effective independence. Pairs 14/15 differ by just 2.8 m across line and 430 m along it. Random orientation tests are only diagnostics because direction was selected.

## Imagery and timing

GP nonzero pixel values were sampled 2–8 km along each flank and up to 8 km across the locally fitted axis. All target disks were left out. A 500 m Gaussian local baseline was removed with nonzero-support normalization. Matched cross-line profiles on the two flanks have intensity correlations .36–.88. The strongest shared wavelength varies from 400 to 1,840 m, including harmonics. The image cannot uniquely determine line pitch. Averaged in bands within 1/16 pitch, predicted lanes are brighter than halfway positions at all 18 sites by a median 25.45 display units. The exploratory cluster-phase two-sided tail is .000015 at 15 km and .039 sharing one phase. Absolute differences between adjacent samples show no consistent texture contrast. Band choice and texture comparisons are exploratory. This imagery is from the same GP product.

Six interpolated surface crossings are within 100 m of five midpoints with gaps ≤2.5 h and a supporting third observation. They involve pairs 1, 2, 6, 13 and 18. Pair 1 has repeats. A 3.5 h ceiling adds pair 9. Only pair 13 among the four originals has such a close primary crossing, on December 20, 2014 around 05:22 archive time. Of 83 station crossings within 7 km across line, 82 are within 100 m of some fitted line. Omitting reports ±12 h around each crossing in turn leaves 80 of 83 within 100 m. These are checks on array placement, not 83 independent transits. A crossing may involve another pass or survey. Sparse surface data give no sensor tow position. The apparent along-axis offsets of paired centers are ≤66 m by selection and local course. They do not date the imagery or demonstrate simultaneous failure.

## Reproduction

Use `sh replay.sh` from a directory two levels below work with access to the hash-checked local GP file and regional extracts. GEO selects the Python environment with NumPy, SciPy, rasterio and pyproj. No network, identities or outreach. The reduced-grid spectral comb test recovered 4,096/4,096 synthetic periods with 0/4,096 scrambled detections. The separate spacing check recovered 4,096/4,096 jittered arrays with 14/4,096 scrambled matches. These tests measure algorithm behavior under idealized sampling, not field specificity. See fit.csv, surface.csv, withheld.csv, imagery.csv, phasecheck.csv, periods.csv and check.csv for each site.

A clean local clone of 40e66f4 regenerated all 11 output checksums byte for byte and remained clean.
