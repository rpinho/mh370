# Réunion and Mauritius drift sampling audit

Private checkpoint, 2026-12-14 UTC. The comparison in PLAN.md was frozen before data access. This is a sampling diagnostic for two NOAA products derived from overlapping transmissions. Neither product establishes true tracks, windage of aircraft debris, or beaching.

**One undrogued Argos drifter, 133651, was closest to both islands.** Its estimated closest approach to Réunion on 19 September 2014 moves from 6.99 km offshore at 06 UTC in the six-hourly product to 5.39 km at 04 UTC in the hourly product. Linear interpolation of the six-hour positions at one-minute intervals reaches 6.48 km. Simply thinning the hourly estimates to 00/06/12/18 UTC yields 7.04 km. Thus sampling cadence alone is sufficient to change a 6 km screening decision here. The six-hour displacement vectors from 00 to 06 UTC differed by only 0.39 km, with lengths 12.71 and 12.35 km.

| Main island | Hourly UTC and position | Minimum km | Six-hour minimum UTC | Minimum km | Six-hour values interpolated to the hourly minimum, position separation km |
| --- | --- | ---: | --- | ---: | ---: |
| Réunion | 2014-09-19 04, 55.79610 E 21.40111 S | 5.386 | 2014-09-19 06 | 6.989 | 1.132 |
| Mauritius | 2014-09-07 16, 57.62480 E 19.68812 S | 32.422 | 2014-09-07 18 | 33.459 | 1.472 |

For Réunion, dropping the closest hourly sample and interpolating from its immediate neighbours gives 6.01 km. Changing the phase of every-sixth-hour subsampling spans 5.39 to 7.46 km. No drifter enters 5 km of either main island at the published hourly timestamps. At 10, 20, 25 and 50 km, both products count respectively 1, 2, 3 and 4 distinct undrogued drifters near Réunion, 0, 0, 0 and 2 near Mauritius. The other three undrogued drifters within 50 km of Réunion were 101664 (15.41 km on 5 February 2015), 109538 (24.08 km on 29 January 2015), and 101580 (32.03 km on 7 May 2014). All four were Argos. Closest undrogued GPS estimate was 58.72 km from Réunion. These distances exclude offshore islets, reefs, tides and inundation.

## Matched estimates

The closed spatial box 54–59 E, 23–18 S and UTC window 8 March 2014 through 29 July 2015 contain 10,681 hourly positions and 1,806 six-hour positions across the same 14 IDs. Eleven IDs have a reported lost drogue in this box, including 7,816 Argos and 1,518 GPS positions. Three attached Argos IDs account for 1,347 positions. Deployment metadata list 133651 as losing its drogue on 14 May 2014. The main estimate uses observation-level drogue flags. A separate loss-date comparison agrees throughout the subset. Dates at equality would be ambiguous. A drogue flag describes NOAA's inference, with no independent sensor check in this analysis.

Positions are anchored on hourly samples inside the box. The same ID's six-hour UTC neighbours may lie outside the box. Only a complete six-hour bracket or exact match is used. One unmatched hourly point (101702, 18 May 2014 11 UTC) is >210 km from either island. Of the 1,806 six-hour points, 21 have no hourly record (101702) and two have an hourly position just outside the box. Displacement uses common endpoints inside the box with all seven hourly samples present, reporting vector differences in local east/north coordinates. Statistics below are sample-weighted and highly serially correlated. They do not measure interpolation error against ground truth.

| Scope | Exact UTC n | Median / 95th percentile km | Intervening hours n | Median / 95th percentile km | Hourly after thinning, then interpolating, median / 95th km |
| --- | ---: | --- | ---: | --- | --- |
| All | 1783 | 0.140 / 0.530 | 8897 | 0.456 / 1.357 | 0.434 / 1.322 |
| Undrogued | 1557 | 0.138 / 0.537 | 7776 | 0.455 / 1.352 | 0.434 / 1.323 |
| Undrogued ≤50 km Réunion | 69 | 0.155 / 0.323 | 341 | 0.477 / 1.457 | 0.463 / 1.474 |
| Undrogued ≤50 km Mauritius | 25 | 0.192 / 0.457 | 126 | 0.682 / 1.468 | 0.659 / 1.453 |

For 1,536 complete undrogued six-hour displacement windows the median / 95th percentile vector difference was 0.206 / 0.793 km. Restricting starts to within 50 km yields 0.218 / 1.019 km near Réunion (69) and 0.372 / 0.751 km near Mauritius (25). Over all undrogued positions the maximum exact-hour separation is 2.91 km, the maximum intervening separation is 3.69 km and maximum displacement difference is 4.87 km. Both products smooth trajectories. Most typical intervening spread is reproducible by thinning one product, without postulating additional position errors.

## Source and completeness checks

Sources accessed 2026-12-14 UTC. Original URLs and SHA-256 hashes are in manifest.csv. Data credits are [Elipot et al., NOAA GDP hourly v2.01](https://doi.org/10.25921/x46c-3620) and [Lumpkin and Centurioni, NOAA GDP six-hourly](https://doi.org/10.25921/7ntx-z961). NOAA describes [hourly fitted estimates](https://erddap.aoml.noaa.gov/gdp/erddap/info/drifter_hourly_qc/index.html) and [six-hour kriging](https://www.aoml.noaa.gov/phod/gdp/interpolated/data/all.php). The raw source arrays of these products are publicly available. They contain estimated positions at regular intervals. A limited OSMC GTS cross-check for the Réunion event returned zero rows in both the local and wider boxes. This cannot confirm whether observations were transmitted. The archived reported gap value 248.42 s appears at both 03 and 04 UTC for 133651. Repeated equal gap values are common, and chronology and unit scaling cannot be independently established from these estimates. I did not use that field as evidence of individual fix times or precision.

1. The [AOML hourly ERDDAP directory](https://erddap.aoml.noaa.gov/gdp/erddap/files/drifter_hourly_qc/) in this snapshot listed 17,752 files. The regional query recovered only 5,019 in-box hourly positions from 7 IDs. The seven additional IDs in the primary archive have no matching files there, including all three other close undrogued Réunion tracks. Relying on that query would yield one versus four undrogued visitors within 50 km. Every returned position matched the fuller archive within 0.23 m.
2. I scanned **all** 197,214,787 timestamps in NOAA's [S3 v2.01 Zarr](https://noaa-oar-hourly-gdp-pds.s3.amazonaws.com/latest/gdp-v2.01.zarr/.zmetadata) before filtering latitude and then longitude. The time and latitude subsets contain 14,037,471 and 621,717 entries. This check found exactly the 14 IDs independently identified in six-hour data. Ragged offsets were checked against observation IDs. In v2.01 the location_type field contains a uniform 1 across all 19,396 trajectories. I used [v2.01.1](https://noaa-oar-hourly-gdp-pds.s3.amazonaws.com/latest/gdp-v2.01.1.zarr/.zmetadata) for the 14 full trajectories, where the global flags include 12,408 Argos and 6,988 GPS. All seven overlapping location labels agree with AOML. Times, coordinates, gap and drogue flags agree exactly between versions for all 14 trajectories.
3. The NOAA S3 [experimental September 2023 six-hour Zarr](https://noaa-oar-hourly-gdp-pds.s3.amazonaws.com/experimental/gdp6h_ragged_sep23.zarr/.zmetadata) gives the same 1,806 in-box position keys and values as the March 2026 AOML six-hour server edition within machine precision. The six-hour format stores 0.001° positions. Rounding hourly to that same precision shifts the median synchronous spread from 140 m to 151 m.
4. Shorelines are full-resolution mainland level-1 polygons containing (55.53, −21.12) and (57.55, −20.28) from [GSHHG v2.3.7](https://ftp.soest.hawaii.edu/gshhg/), original archived ZIP copied locally. Coast distance uses continuous polygon edges in island-centred azimuthal equidistant projections. A dense 20 m vertex grid checked by WGS84 ECEF candidate search and ellipsoidal geodesics differed by at most 1.11 m over the sample and <0.10 m within 50 km. An initial unit-sphere nearest search missed the nearest segment by up to 104 m, so the tight ECEF check is mandatory. This is algorithmic agreement only. Shoreline and Argos uncertainties are larger. Using island centres instead would give minimum hourly distances of 35.84 and 65.99 km.

## Replay and controls

Run ./replay.sh from this folder. Python 3.12.13 with NumPy 2.5.5, SciPy 1.18.1, Shapely 2.2.0, pyproj 3.8.0, requests 2.34.2 and numcodecs 0.16.5. For a fresh clone within src run the following commands. Raw files and the optional local numcodecs dependency remain private and outside Git.

    git clone -q . check2
    cd check2
    ln -s ../raw raw
    PYTHON=../../../env/bin/python CODECS=../.deps ./replay.sh
    git status --porcelain

verify.py --fetch attempts network recovery if a cache is missing. Live ERDDAP data may change. Retain original files and verify fingerprints. Replays require no network. Full hourly and six-hour tables are hourly.csv and six.csv. Match details are in match.csv, displacements in displace.csv, per-track minima in closest.csv and phase results in sensitivity.csv. The closest.csv hourly calculations use matched samples only. Including the one unmatched point does not change minima.

Seeded controls recover all 4,096 known signed injected offsets, reject all incorrect-ID controls and skip all missing brackets. Independent timestamp search matches 10,680 interpolations. Geodesic instead of coordinate-linear interpolation changes predictions by ≤3.34 m. Time scrambling within each track gives 53,248 false pairs with median separation 108 km. For 4,096 synthetic coastal tests per island, dense-grid versus projected distances differ by ≤5.26 m. A preliminary 1.5 m synthetic tolerance failed within metres of the coast because a grid step of 20 m can miss the perpendicular point by up to half its spacing. The replay applies 10.5 m there and keeps the stricter real-sample tolerances.
