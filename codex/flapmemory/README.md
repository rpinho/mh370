# Can prior velocity carry a trajectory through a coastal cell marked as land?

**The actual recent movement helps predict six-hour displacement. The last modeled ocean current does not transfer that advantage.** An unseen test at Mauritius gives the same direction as the original Réunion comparison. No validated rule for contact or a crash location follows.

## Paired comparison

We extracted [NOAA six-hour drifter positions](https://erddap.aoml.noaa.gov/gdp/erddap/info/drifter_6hour_qc/index.html) within 100 km of either island. Both ends had to exceed 1 km from the mapped main shoreline and the connecting line could not intersect the main island. The origin needed a missing nearest BRAN node and a contiguous 12-hour history. The maximum 24-hour lookback stops on a missing record. No drifter ID overlapped the islands. A preceding six-hour velocity is an observational benchmark. A trajectory simulation lacks this measurement. The test gives the current model the actual earlier positions, which a free-running simulation would also lack.

The primary rule carries the interpolated velocity at the last wet position if the observation is one or two six-hour steps earlier. This covers the first 12 hours of a run of dry starts. Otherwise use the nearest wet node at the current position. Mean vector displacement error after six hours in km, first averaged within each ID. No tuning on Mauritius. [Details](summary.csv) and [individual errors](forecasts.csv).

| Island | IDs | Starts | Nearest wet | Carry | Prior observed | Prior with 6h gap | No motion |
|---|---:|---:|---:|---:|---:|---:|---:|
| Réunion | 12 | 90 | 6.44 | 6.87 | 5.04 | 5.96 | 7.28 |
| Mauritius | 17 | 120 | 3.95 | 4.01 | 3.02 | 3.78 | 3.90 |

The improvement at Mauritius is −0.062 km (ID bootstrap interval −0.132 to −0.001 km). Only 49 of 120 starts have a wet position within the carry horizon. In that subset the interval includes zero. Dropping each ID in turn keeps the mean difference unfavorable in both full samples. The predeclared transfer criterion failed. For undrogued Mauritius starts, even gapped prior motion produced 4.54 km against 4.36 km nearest. Histories conditioned on survival and kriging may make persistence look stronger. See the [independent hourly test](../../flapmemoryhour/src/README.md) for separate cross-shore errors and dependence checks.

[BRAN2023](https://thredds.nci.org.au/thredds/catalog/gb6/BRAN/BRAN2023/daily/catalog.html) and [BRAN2020](https://thredds.nci.org.au/thredds/catalog/gb6/BRAN/BRAN2020/daily/catalog.html) daily velocity sources are in manifestM.csv and manifestR.csv. A full-grid vs cropped-grid decimal roundoff at exactly −21.05° caused a dry classification conflict for the earlier position of 46019. Full-grid index arithmetic and a regression probe preserve the trajectory solver convention. The exact tie depends on floating-point arithmetic. IDs share currents, weather and deployment periods. Intervals and paired signs are descriptive.

## Fixed instrument

The [ACTIMAR report pp. 29–35](https://swac-sudreunion.re/wp-content/uploads/2020/05/modelisation-rejet.pdf#page=29) describes measurements in about 50 m of water off Saint-Pierre. Both nearest grid cells at the two depths are dry. The nearest usable node is 10.48 km away and the only valid interpolation corner. This is an offshore proxy comparison.

The 9 m mean speed including tides was 0.23 m/s. For comparison with daily model output use the red filtered residual magnitude from Figure 2-17. We extracted the embedded image using PyMuPDF. Monthly axis ticks gave the time mapping. For 126 noon samples from January 23–April 23 and August 9–September 12, the median red pixel per column averages 0.052 m/s. We dropped January 22 because a one-pixel shift grazed the boundary. No gap interpolation. The average of the lower and upper edges separately was 0.025 and 0.079 m/s. A stricter color test left one column at x=250 empty, interpolated only in that sensitivity. ±1 pixel with strict color gives means 0.051–0.0514. Sampling time zone, smoothing, thick traces and unresolved variability limit timing precision.

The nearest BRAN daily speed averages 0.051 m/s at 2.5 m and 0.048 at 7.5 m. Agreement in average hides poor timing. Pooled Spearman correlations +0.090 and −0.042. Within-window weighted statistics are +0.110 and −0.035 with 1,082 and 5,168 of 8,192 circular rotations at least as high. Different offshore nodes change the result. These rotations repeat some combinations. The report's dominant west direction does not fix a daily vector. See [station series](trace.csv), [node distances](nodes.csv), [comparisons](station.csv) and [timing stress](phase.csv). Tides and detailed nearshore physics are unresolved.

## Offline replay

Run sh replay.sh from a clean sibling clone, preserving the relative raw paths. The 40 monthly components under raw/ cover Mauritius. The 12 under gauge/ have two depths near Réunion. The overlapping four months at 2.5 m reproduce every full-domain value. The first study reuses the previously pinned Réunion month subsets. Sampling controls cover 12,000 carry windows, 3,000 synthetic displacements, 5,316 synthetic plotting columns and 6,000 phase controls. Fresh-clone replay reproduced all output hashes.
