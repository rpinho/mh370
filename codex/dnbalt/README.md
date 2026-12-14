# Bright pair and dark sides already present in the March 7 detector counts

**Private status.** Two positive samples and both dark sides survive examination of the [NASA Ocean Color Level 1A high-gain counts](https://oceandata.sci.gsfc.nasa.gov/directdataaccess/Level-1A/SNPP-VIIRS/2014/07-Mar-2014/). A later NOAA calibration preserves the signs as well. **No NOAA March 7 SDR was recovered.** The inputs represent one spacecraft observation. The available counts cannot distinguish optical light, particle hits, electronics or onboard processing, identify a moving object or associate it with MH370.

## What precedes calibration

The raw row order initially gave a mismatch. On non-target scans the correspondence is detector 15 minus the row within each 16-row group, preserving column order. Thus scan 54, column 1310 in [NASA C2](https://doi.org/10.5067/VIIRS/VNP02DNB.002) maps rows 873 and 874 to zero-based raw detectors 6 and 5. All 202 valid scan starts and ends match exactly to stored precision and agree in mirror side. VIIRS scan number 1503339, orbit 12221, Earth-view scan midpoint 18:55:37.341 UTC. Lower and middle gain files contain only fill in this cut, and the Level 1A exposes one high-gain Earth-view array, so no independent high-gain channel comparison is possible.

| Aligned line | Left | Center | Right |
|---|---:|---:|---:|
| Raw upper | 357 | **383** | 354 |
| Raw lower | 358 | **368** | 361 |
| C2 upper | 0.195 | **0.989** | 0.151 |
| C2 lower | 0.240 | **0.548** | 0.328 |

The raw 3–5 pixel square ring median is **359 counts**. The pair is +24 and +9. The two horizontal flanks are −2 and −5. The ratio of lower to upper excess is 0.375. Under a hypothetical ±0.5 count of rounding per sample including the median this ratio spans 0.320–0.435 and both sides remain low. The raw flanks stay negative against same-row medians excluding the nearest two samples on each side at all tested half-widths 5–50. Column-specific bias, readout correlations and onboard aggregation are still possible. Radiance units in this report are nW cm⁻² sr⁻¹.

**Can the calibration of these samples explain the flanks?** A separate affine mapping for each mirror, detector and column predicts all 1,616 measurements in the held-out scan to within 1.8×10⁻⁷ from raw counts alone. The 100 other same-mirror scans set those coefficients. This also holds in split validation across the granule. Substituting the center gain and offset at both adjacent locations gives 0.224 and 0.136 instead of 0.195 and 0.151. Both are still below the measured 0.266 ring median. This challenges an isolated Level 1B processing error. An effect already in the raw count stream can reproduce the data. [Regression](regression.txt) · [Checks](checks.txt)

## Does the rarity survive?

The 355 matched peers from dnbref were selected in calibrated data. The statistic is the mean of the horizontal neighbors, minus the square ring median, divided by 1.4826 times the ring median absolute deviation. More negative means darker. These are post-selection comparisons without independent source labels.

| Normalization | Target flank score | Other peaks as low, of 355 | Lower to upper excess |
|---|---:|---:|---:|
| Unadjusted high-gain counts | −1.180 | 2 | 0.375 |
| NASA C2 | −1.612 | 0 | 0.390 |
| Raw counts, subtract each row median at offsets 3–5 | −1.574 | 6 | 0.375 |
| Raw counts, row offsets 3–15 | −1.012 | 6 | 0.408 |
| Raw counts, empirical detector and column median correction | −2.023 | 0 | 0.400 |
| Raw counts, clipped mean correction | −1.358 | 0 | 0.363 |

Neither of the two raw comparisons with a lower score has **both** neighbors below its own ring median. Their mean deficits are 2 counts with half the target's scale. The March 2 example, ID 9662, does have a positive second row, with lower-to-upper ratio 0.333 and sides −5 and +1 counts. No peer had an unadjusted mean deficit as large as the target's 3.5 counts. Ties, quantization and small scale changes matter. The direction of the deficit is much more stable than its rank. [All scores](scores.csv) · [Alternate normalizations](compare.txt)

The raw detector and column correction subtracts a median pattern over other clean same-mirror scans in each granule, after subtracting per-detector 31-column medians. The alternative uses means after clipping at ±6 counts. These are heuristic corrections, susceptible to scene structure. One broader-only peak had raw value 5023 above the declared 4095 maximum. It was excluded from raw tests, leaving 403 broader and all 355 matched comparisons. Negative C2 values occur in wider strips outside the original 11×11 central windows. These were retained when checking the ±15 row baseline. No independent null probability follows.

## What the NOAA data add

[NOAA JPSS public files](https://noaa-jpss.s3.amazonaws.com/?list-type=2&prefix=SNPP/VIIRS/SNPP_VIIRS_Day-Night-Band_SDR_SVDNB_Reprocessed_V2/) listed 130 objects, including 19 data archives for April 20–24, 2014. The March 7 listing was empty. NOAA’s [CLASS reprocessed inventory](https://www.class.noaa.gov/search/RPVIIRSSDR) covers 2014 and offers ordering. No order or account request was made. The separate operational S3 lookup starts in 2023. CMR gave only C2 for VNP02DNB. The NASA-derived [Black Marble grid](https://ladsweb.modaps.eosdis.nasa.gov/api/v2/content/archives/Document%20Archive/Science%20Data%20Product%20Documentation/VIIRS_Black_Marble_UG_v1.3_Sep_2022.pdf) cannot supply an independent calibrated swath. Ocean Color supplied direct Level 1A access despite empty CMR VNP01 queries.

**Later-date sensitivity test.** We extracted four NOAA RP2 SDRs on Apr 24, 48 days later, and matched two NASA Ocean Color granules by timestamp and mirror. Both products are from the same VIIRS sensor. Independent affine fits use the 18:54 high-gain counts and RP2 radiances, excluding two scans containing counts above 4095 within the strip. Alternating same-mirror halves give 323,200 held-out predictions within 2.1×10⁻⁵. Applied provisionally to March counts, this gives radiances 0.168, **0.914**, 0.113 on the upper row, **0.477** below, and 0.224 background. The lower fraction is 0.367 and the flank score −1.396. Time-dependent offsets, stray light and gain prevent interpreting those values as March radiances. See [NOAA reprocessing](https://repository.library.noaa.gov/view/noaa/65852).

Only 5 of the 121 March samples fall in their channel's count range in the first April window. To challenge extrapolation we added the 18:42 window on the same orbit. Forty of 203 scans had all strip quality flags clear and only the mirror bit in the scan flag. All 64,640 predicted values were within 1.4×10⁻⁵, including 61,412 outside the initial per-channel count range. The combined ranges cover 118 of 121 March counts, including all six reported cells. This validates lower-count prediction on April 24 alone. [April results](transfer.txt) · [Earlier orbit segment](independent.txt)

## Verification and limits

The [registration and supplements](PLAN.md) document known target selection and decisions. The raw detector reversal wins independent ±32 lag searches in both half-panels, mean correlation 0.959 over 31 columns. Over 101 columns it falls to 0.930 without column corrections, below the proposed 0.95 check. Removing fixed channel means learned on the opposite half restores minimum detector correlation above 0.9978. A displaced column and unreversed rows each miss by >0.01 in over 86% of the target scan. Full checks include 4,096 time alignments, 4,096 displaced rejections, 4,096 synthetic affine calibrations, planted and scrambled morphology tests and direct matching of overlapping crops. One comparison scan 100 had different raw and calibrated brightest columns. The ranking of weak detector noise can change.

The April reader excludes a trailing padded Level 1A scan, respects a 47-scan granule, and tests bit 0 for mirror identity. A first attempt using NASA’s 0.5638 s duration missed NOAA’s granule end conventions by 13.8 ms. The 0.55 s last-scan span measured from NOAA begin/end headers and cadence aligns start times within 25 µs. The archive reader checks time, mirror and calibration residuals independently.

**Falsifiers and next test.** A registered March 7 operational or reprocessed SVDNB granule covering orbit 12221 could overturn the transferred flank signs. A substantially different native count stream would challenge the input alignment. A calibrated along-scan response test on compact reference lights, or separate high-gain arrays if available upstream, is needed to distinguish optical structure from acquisition effects.

Run `sh replay.sh` offline with Python, h5py and NumPy. Use `sh replay.sh full` to regenerate crops with the [24 raw inputs](RAW) in ../raw and ../../dnb1855/raw. [NASA retrieval](ocean.json) plus Apr 24 [listing](O114.html), NOAA [byte ranges](sdrfiles.json) and [earlier byte ranges](earlysdr.json) record provenance. The original nine-night input selection is pinned in [peers.csv](peers.csv). Acquisition helpers are separate from replay and require existing Earthdata access only for Ocean Color. No publication.
