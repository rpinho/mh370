# Six-hour drifter motion near Réunion where the nearest current cell is dry

Private historical check. **Matched current dates carry information. Filling a dry node with its nearest wet neighbor still gives substantial errors.** The test uses archived interpolated buoy positions and reanalyzed daily current fields. It does not establish real-time forecasting skill, confirm grounding or identify an aircraft location.

## Sample

Of 3,034 NOAA GDP fixes within 100 km of 55.53 E, 21.12 S, 117 had a nearest BRAN grid point marked missing. Six lay on or inside the GSHHG main-island outline. Three more lacked a six-hour successor. All **108 offshore starts with a six-hour successor** had matching daily velocity data in the 16 provided months, as well as an immediate preceding six-hour position. These came from only 12 drifters. One supplied 37 observations and three supplied only one each. Starting shoreline distances 0.14–11.73 km, median 4.84, and nearest wet node distances 5.41–12.59 km, median 8.24. Four endpoints appear onshore and five observed straight chords intersect land. None of the chords between the origin and selected wet node intersects the outline. Six of the model's six-hour endpoint chords intersect it. Neither a chord nor a grid mask establishes actual contact.

## Results

The primary metric is the Euclidean magnitude of the error in east/north displacement in km over six hours. First average each drifter's errors, then average across drifters. The paired intervals resample 12 IDs with replacement 5,000 times. They describe sample variation conditional on the observed archive and do not account for all dependence or reanalysis uncertainty.

|Comparator|Starts / IDs|Nearest wet|Comparator|Wet minus comparator, 95% ID resampling|IDs favoring nearest wet|
|---|---:|---:|---:|---:|---:|
|Stationary|108 / 12|6.35|7.25|−0.89 [−2.23, +0.24]|6|
|Previous 6 h continued|108 / 12|6.35|4.98|+1.37 [−0.07, +3.17]|2|
|Same-node current, 7 d earlier|100 / 12|6.41|7.37|−0.96 [−1.82, −0.07]|8|
|Same-node current, 7 d later|102 / 10|6.92|8.15|−1.23 [−2.27, −0.27]|7|
|Same-node current, 14 d earlier|60 / 9|5.88|6.55|−0.67 [−1.99, +0.59]|5|
|Same-node current, 14 d later|86 / 9|5.84|6.98|−1.15 [−2.87, +0.49]|6|

* ID-weighted RMS errors were 7.67, 8.95 and 5.89 km for wet, zero and persistence. Mean wet error vector (prediction minus observation) was +2.53 km east and −0.44 km north. Weighting fixes equally changes the comparison with zero. Mean wet, zero and persistence errors then become 4.94, 4.87 and 4.24 km. Mean wet bias becomes +1.53 east, −1.31 north. The data provide no robust superiority over either simple baseline.
* Retaining only the first eligible step per ID gives 6.24, 7.05 and 5.01 km. Excluding three singleton IDs gives 5.50, 5.95 and 4.58 km. Restricting starts to >2 km offshore gives 6.79, 7.58 and 5.20 km. Removing the five land-intersecting observed chords gives 6.42, 7.27 and 5.00 km. Even the separate comparison group of 310 wet-node starts within 25 km of shore in available months gives 6.70, 7.08 and 4.25 km. That group omits 224 continued wet-node starts in unavailable months.
* Sixty dry steps after reported drogue loss gave 7.18, 7.39 and 5.23 km. Forty-eight attached steps gave 4.05, 6.75 and 3.56 km. The latter are from just three IDs, with one ID represented in both strata over time. A loss date matching end date is treated as attached through the observed fixes. Drogued and undrogued buoys sample different depth and wind responses. Neither is a flaperon.
* Simultaneously rotate each month's dates by its own uniformly chosen nonzero integer day, retaining locations, time separation within that month modulo month length, and matched U and V. In 5,000 rotations the average error was 7.53 km and only 2 rotations did as well as or better than the actual 6.35 km. The first-step-only comparison gave 6.24 vs 8.15 km. A shared offset fraction across all months yielded 58 distinct alternative errors, all larger than the measured one. These are time-association diagnostics only. Synoptic persistence, nonstationary month boundaries, campaign selection and potential assimilation dependence prevent using the rotation ranking as a calibrated independent p-value.
* On 2014-09-19 at 06 UTC, ID 133651 at 55.758 E, 21.421 S was 7.12 km offshore. Nearest point (55.8 E, 21.4 S) dry, nearest wet (55.8 E, 21.5 S) 9.77 km distant. Actual translation was (−16.58, −5.99) km, inferred nearest wet (−1.55, −3.21) and previous (−11.92, −3.22). Wet error 15.29 km versus zero 17.63 and prior 5.42. This single extreme motion illustrates the bias of relying on one date.

## Method and controls

The preregistration is 0170ca5. Metric WGS84 nearest grid point and nearest wet point evaluated at the initial fix. U and V share all coordinates and masks, with 46 missing nodes in the 41×41 local domain at every one of 489 daily means across both releases. Component-wise nearest wet lookup is therefore identical. Replacing geodesic dry classification with planar degree distance leaves 107 dry steps. Four-neighbor inverse squared distance gives 6.36 km. Linear interpolation of daily noon values to the midpoint gives 6.40 km. A simple monthly mean at the nearest wet node gives 7.08 km.

DODS fields contain Int16 packed velocities in four-byte XDR words. Verify dimensions and duplicated counts, actual grid and time vectors, depth 2.5 m, WGS84 distance, four representative DAS headers from both releases and both components. Scale 3.051851e−4 m/s per unit, offset zero, −32768 missing. Time is Gregorian days since 1979-01-01 with daily means indexed at noon. Treat the local regular grid axes as east and north. Hold the initial current fixed for 21,600 seconds, then compare displacement to the GDP WGS84 inverse. Persistence uses the previous interval's initial east and north components unchanged. No additional wind or wave term. Both NOAA's six-hourly kriging and daily reanalysis may incorporate information acquired after the initial fix. Official forecast independence is unverified. The test excludes failed or stranded devices without continuing records and is conditional on movement near one island.

Per STRESS.md, a second pass directly unpacked 108 pairs by byte position, did an exhaustive nearest-node search and verified endpoint error via direct WGS84 geodesics within 0.1 m for every row. 5,000 random injected geodesic displacements round-trip within 1e−7 km with scrambled, reversed and zero checks. The spatial and temporal comparisons share source observations. Intervals are descriptive, particularly for few IDs.

## Reproduction and inputs

Offline `sh replay.sh`, Python 3.12.13 with requirements.txt. RAW.SHA includes copies of all raw data, PRODUCTS.SHA all tabular products. The GDP file and GSHHG high-resolution level-1 data came from work/flappassage/src/raw. BRAN DODS subsets came from work/flapwet/src/subset, except original wider September 2014 files from work/flapnative/validated. Only those raw sources and metadata were used. No outputs or other code read. Original U March 2009 metadata came from work/flapwet/src/old.das. Three additional headers were downloaded from the original NCI public host using the same file pattern. Explicit source names and paths are embedded in the DODS headers.

* NOAA Global Drifter Program six-hourly interpolated QC, DOI https://doi.org/10.25921/7ntx-z961 . Data collected and made freely available by the NOAA Global Drifter Program https://www.aoml.noaa.gov/phod/gdp/ via https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.html . CC BY 4.0. Regional subset 29–61 E, 8–28 S.
* GSHHG 2.3.7 high-resolution shoreline https://www.soest.hawaii.edu/pwessel/gshhg/ . Main island only, local azimuthal equidistant projection.
* NCI BRAN2020 through 2009 and BRAN2023 for later dates. Example metadata https://thredds.nci.org.au/thredds/dodsC/gb6/BRAN/BRAN2023/daily/ocean_u_2014_09.nc.das . Monthly files uYYYYMM and vYYYYMM retain original bytes including full native 201409 input.
* origins.csv tracks coverage, cases.csv matched steps and vectors, drifters.csv ID averages (status at first observation), summary.csv all paired comparisons, shifts.csv month rotations, common.csv shared offsets, independent.csv geodesic checks and validation.csv stress tests. In cases.csv, node_x and node_y are wet cell coordinates, wet_x and wet_y are model displacement components. dry_x and dry_y denote the nearest original grid point, even when wet. The lost column gives status at the step start.
