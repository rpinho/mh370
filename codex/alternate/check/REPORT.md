# A close drift match fails the alternate-current test

**The 754 m coincidence is specific to one calculation.** Holding the release point, observation time, numerical solver and winds fixed, two Australian ocean reanalyses miss the same object by 264 km and 151 km. This removes the coincidence as a robust reason to prioritize FD0078. Neither outcome identifies the object or rules out a geographic area.

![Model paths to the March 23 image time](comparison.png)

## Matched calculation

A hypothetical floater starts over the later sonar contact FD0078 at 35.555046°S 92.249590°E at 00:20 UTC on 8 March 2014. Object 19 in image PHR4 is at 34.50437°S 91.305206°E. [Geoscience Australia’s Table 4](https://d28rz98at9flks.cloudfront.net/111041/Rec2017_013.pdf#page=19) rates it probably human-made. Its origin is unknown. The [CSIRO report, p. 3](https://www.atsb.gov.au/sites/default/files/media/5773371/mh370_csiro-ocean-drift-iiil.pdf#page=9) gives the approximate observation time as 04:00 UTC on 23 March. The target pair was selected after inspecting the original model’s results.

Distance to PHR4 point 19 in km, with downwind leeway as a percentage of 10 m wind speed. R1 and R2 refer to NOAA’s NCEP/NCAR and NCEP/DOE wind reanalyses.

| Current field | R1, 0% | R1, 1.2% | R1, 3% | R2, 1.2% |
|---|---:|---:|---:|---:|
| HYCOM | 21.81 | **0.75** | 37.72 | 6.67 |
| BRAN2020 | 264.56 | **263.59** | 237.30 | 258.14 |
| BRAN2023 | 160.42 | **150.76** | 141.90 | 147.95 |

- **All starts.** For 12 sonar coordinates × 3 leeways and R1 winds, HYCOM places one endpoint in the four reconstructed image frames. BRAN2020 places one there, from FE0150, a [geological ROV control](https://www.arcgis.com/home/item.html?id=53b12c81b3024726936859b84fa6692a). BRAN2023 places none. The closest approach to any of the 12 grade 5 points across each 36-run set is 0.75, 11.31 and 53.96 km, respectively. [Full results for both winds](comparison.csv) include signed distances to frame edges, positive inside.
- **Nearby starts.** The same 4,096 starts sampled uniformly by area within 25 km of FD0078, at 1.2% leeway and R1 winds, put 976 HYCOM endpoints inside any image frame, including four within 754.094 m of PHR4 point 19. Neither BRAN run places a sampled point in any frame. The two closest approaches to point 19 are 37.81 and 66.02 km. This is a [sensitivity test](nearby.csv) of a chosen disk. The counts do not estimate a probability of origin.
- **Clock and leeway.** Varying the endpoint by ±2 hours and sampling leeways every 0.1 percentage point from 0 to 3% leaves both BRAN distances above 141 km for the FD0078 pair. Averaging HYCOM over UTC days, linearly interpolating between daily centers and holding the first average fixed for the first 12 hours gives 5.21 km at the nominal endpoint and 1.2%. [Sensitivity grid](sensitivity.csv). Daily averaging alone does not reproduce the larger discrepancies.

## Two buoy checks

The [NOAA Global Drifter Program six-hour series](https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.html) gives two drifters in the study box. Both had 15 m drogues at the time. Each passive run starts at the observed location at 00:00 UTC on 8 March and uses no leeway. Below are geodesic errors in km after 10 days. The stationary benchmark leaves the buoy at its initial position.

| Buoy | Depth | Stationary | HYCOM | BRAN2020 | BRAN2023 |
|---|---|---:|---:|---:|---:|
| 101706 | Upper layer | 181.75 | 372.51 | 242.96 | 167.53 |
| 300234011279030 | Upper layer | 151.77 | 156.99 | 185.35 | 180.40 |
| 101706 | 15 m | 181.75 | 363.93 | 127.01 | 153.17 |
| 300234011279030 | 15 m | 151.77 | 251.94 | 157.87 | 113.87 |

Only BRAN2023 at drogue depth beats the stationary benchmark on both buoys at ten days. Its errors still exceed 100 km. Both buoys started east of 98°E, hundreds of km from FD0078. Two tracks at a different depth cannot calibrate localization error near the proposed release. Possible shared assimilation further limits independence. [Upper-layer checks at 1, 3 and 10 days](drifter.csv) and [depth-matched tests](drifter15.csv) include integration step sensitivity. HYCOM 15 m numbers come from the accompanying buoy audit in [buoys.csv](buoys.csv).

## Sources and limitations

- The current products differ in model dynamics, assimilation, forcing, depth and temporal resolution. [HYCOM GOFS 3.1](https://www.hycom.org/dataserver/gofs-3pt1/reanalysis), GLBv0.08 expt_53.X, is sampled at nominal 0 m on a 0.08° regional grid, generally every three hours. Three six-hour gaps use actual-time interpolation. The [Australian BRAN2020](https://doi.org/10.25914/6009627c7af03) and [BRAN2023](https://doi.org/10.25914/2wxj-vt48) subsets are daily means centered at noon UTC on a 0.1° grid. Their first layer spans 0–5 m, centered at 2.5 m. The 15 m test interpolates between centers at 12.5 and 17.515 m. The [BRAN2020 methods paper](https://essd.copernicus.org/articles/13/5663/2021/) describes its mesoscale assimilation. BRAN2020 and BRAN2023 are related versions. All runs rely on modeled currents, and the two BRAN versions do not supply independent votes.
- The shared RK4 solver uses WGS84 local metric factors and linear interpolation in time and both horizontal dimensions. Winds come from [NCEP/NCAR R1](https://psl.noaa.gov/data/gridded/data.ncep.reanalysis.html) and [NCEP/DOE R2](https://psl.noaa.gov/data/gridded/data.ncep.reanalysis2.html). The simple downwind multiplier omits object-specific orientation, explicit wave drift and random dispersion. Under R1, halving the nominal one-hour step altered the tested endpoints by at most 31 m. Buoy integrations used 30-minute steps and a 15-minute check.
- The model discrepancy is visible from the start in the [current samples](departure.csv). At the FD0078 launch, HYCOM’s meridional current points north at 0.061 m/s while BRAN2020’s points south at 0.039 m/s. Later differences grow as paths enter different parts of the flow. These are model estimates. No observed current at that position selects one path.

## Reproduction

Run `sh replay.sh` inside the archive with Python 3.12, NumPy 2+, SciPy, pyproj, Shapely and Matplotlib installed. The archived subsets support offline replay. [Source URLs and SHA-256](sources.csv) document 6.67 MB of BRAN data, calibration samples and metadata from the [NCI catalogue](https://thredds.nci.org.au/thredds/catalog/gb6/BRAN/catalog.html). [Checks](validate.log) compare packed OPeNDAP values against a separate text query at 32 locations/times/components, validate NOAA coordinates and drogue status and reproduce all 36 baseline HYCOM distances. The common velocity, site and wind files originate from the main hindcast. Source data retain their terms. Bluelink data are credited to the Australian Bluelink partnership under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). GA numerical tables and contact positions are adapted from Commonwealth of Australia (Geoscience Australia), 2017 and 2018, under the same licence.
