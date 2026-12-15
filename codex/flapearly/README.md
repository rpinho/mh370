# Elevated surface particulate organic carbon was already regional in early 2014

**From Jan 1 through Mar 5, 2014, Aqua MODIS surface particulate organic carbon (POC) in 89–94°E, 37–39°S was about 20.4% above the same-date reference medians, second highest in 22 years. The neighboring boxes to the west and north both ranked first.** Any explanation that starts the entire elevation on March 8 conflicts with these earlier data. These images do not establish a cause, measure transport, or locate wreckage. Private.

## Measurement

All 176 original [NASA Ocean Biology Processing Group Aqua MODIS 8-day Level 3 POC grids](https://oceandata.sci.gsfc.nasa.gov/opendap/MODISA/L3SMI/2014/0101/AQUA_MODIS.20140101_20140108.L3m.8D.POC.poc.4km.nc.das) and corresponding attribute responses were acquired as 144×360 regional subsets. Years 2003–24, start days 001 through 057 inclusive in steps of eight. Only a single instrument and closely related R2022 revisions were used. Named composite dates end March 5 in 2014. The final NASA global processing window [ends March 6 at 02:44:59 UTC](https://oceandata.sci.gsfc.nasa.gov/opendap/MODISA/L3SMI/2014/0226/AQUA_MODIS.20140226_20140305.L3m.8D.POC.poc.4km.nc.das), before March 8. The metadata are global, with no individual pixel time implied.

Use packed Int16 data in [−32000,−27000], excluding −32767 and nonpositive unpacked values, scaled by float32 0.2 and offset 6400 mg m⁻³. Eighteen values above the packed valid range were excluded across the entire 9.12 million pixel download. The 4 km product has 24 grid cells per degree. The 48×120 center directly matches NASA's independent [DAP subset](https://oceandata.sci.gsfc.nasa.gov/opendap/MODISA/L3SMI/2014/0101/AQUA_MODIS.20140101_20140108.L3m.8D.POC.poc.4km.nc.dods?poc%5B3048:1:3095%5D%5B6456:1:6575%5D). An independent coordinate-based decoder verified every primary tile and pixel summary.

| 2014 composite | Valid area by pixel count | POC mg m⁻³ | Same-date median | Descending rank |
|---|---:|---:|---:|---:|
| Jan 1–8 | 81.1% | 76.1 | 59.2 | 2/21 |
| Jan 9–16 | 81.2% | 75.2 | 60.5 | 3/21 |
| Jan 17–24 | 99.0% | 61.7 | 61.3 | 11/22 |
| Jan 25–Feb 1 | 85.9% | 70.7 | 60.8 | 2/21 |
| Feb 2–9 | 38.3% | 72.0 | 61.3 | 4/20 |
| Feb 10–17 | 57.7% | 80.3 | 65.0 | 1/21 |
| Feb 18–25 | 92.9% | 80.9 | 64.2 | 1/21 |
| Feb 26–Mar 5 | 99.7% | 76.6 | 66.1 | 2/22 |

We used median log POC in half-degree tiles, then equal tile weights with a median; weekly differences from the log median of eligible years were median-combined and exponentiated. All eight 2014 dates passed the 20% coverage and ≥20/40 eligible-tile thresholds. The statistic measures a typical concentration ratio, not spatially integrated carbon. First four vs last four date-adjusted medians differ by +0.2%, rank 10/22. The trend ranks 15/22. The elevation existed in January with no sustained upward ramp.

## Stress tests and limitations

* The preregistered top-two stability rule **failed**. Unweighted pixel medians give rank 2 with +20.7%. Removing dates 001, 009, 041 or 049 gives rank 3. Year 2021 was first (+28.4%) and 2020 third (+20.3%). Strict R2022.0 only (2003–20) places 2014 first, whereas 2007–24 places it third. R2022.0.1 and R2022.0.3 coincide with different years, so version and time effects are inseparable.
* Adjacent west, east, north and south boxes were +25.6%, +10.7%, +31.5%, +4.6% (ranks 1, 4, 1, 6). The centered log contrast of the primary box against those regions ranks 15, 7, 21 and 1 respectively. The north box ranked first on seven dates and second on one. This is a broad pattern with a north–south gradient. No independence assumption across regions.
* Restrict each date to the shared valid cells of 2014 and one other year, using identical tile thresholds. All 21 pairs retain ≥6 dates. The 2014 median difference is positive for 20/21, only +0.009% vs 2020. Under randomly superimposed historical masks, 8134/8192 draws remained evaluable, 64.9% ranked top two and just 13.2% stayed top two through all date deletions.
* Reassigning full seasons as pseudo-targets puts only 2021 in the top two under every deletion. In 8192 draws, random complete-season assignment passed this rank-only stability check 4.38% of the time; shuffling years independently for each date gave 2.30%. A synthetic ×1.5 signal under real peer masks passes in 98.5% of evaluable draws. At ×1.2 that falls to 33.9%, so failure cannot exclude a real but moderate elevation. These diagnostics are not probabilities of an aircraft origin. Clouds, retrieval biases, changing instrument characteristics, optical constituents, and persistent ocean structure are uncontrolled. Independent ocean-color sensors and upstream water-mass trajectories would test persistence and advection.

## Reproduction

PLAN.md at 9895a7b predates retrieval. RULE.md specifies implementation after the first header/format check and before aggregation. Python 3.12.13 with requirements.txt. Run sh replay.sh for offline verification. Raw DAP2 responses in raw/, source addresses, timing and SHA256 in manifest.csv. probe.py and source.py can fetch from NASA separately in a scratch copy. An attribute parser initially returned no fields and was fixed to distinguish POC from coordinate fill values. archive.py checks all ten fields on every image. weekly.csv, annual.csv and score.csv contain all estimates. paired.csv, deletion.csv, versions.csv, pseudotarget.csv and nulls.csv retain all stresses. No outside contact or release.
