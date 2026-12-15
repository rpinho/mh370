# A drift match that fails a change of wind data

One simulated particle from the position of **FD0078** ends **754 m** from object 19 in the fourth French satellite scene after 15 days. Changing only the wind dataset moves the miss distance to **6.67 km**. Both paths end inside the scene. The satellite observation and sonar return have no demonstrated link to one another or to MH370.

![Two trajectories and the satellite observations](drift.png)

## What was compared

We modeled floating objects released at 00:20 UTC on 8 March 2014 and measured their positions at approximately 04:00 UTC on 23 March. The object times are approximate. [Geoscience Australia](https://d28rz98at9flks.cloudfront.net/111041/Rec2017_013.pdf) graded 12 of the 70 observations probably human-made. Four are within 252 m of each other. Proximity to similar items influenced the grading. We use those scores as labels and do not multiply evidence across the objects. [Locations and approximate scene boundaries](../pleiades/REPORT.md)

The [initial comparison](PLAN.md) covered the five earlier samples A, B, C, W and SE, plus the published CSIRO example. We added FE0086, then examined all 12 catalogue entries between 33°S and 36°S after seeing a cluster of backward paths near two entries and shipwreck 4. The code also tests a separately screened position near FE0116. The closest object, source and wind assumption were selected **after looking at the results**. We used a surface location above each contact as a hypothetical source. Sinking objects may move horizontally, and the sonar coordinates are indicative.

| Source | Distance to closest grade 5 object, km at zero wind contribution | At 1.2% | At 3% |
|---|---:|---:|---:|
| A | 46.9 | 50.8 | 40.1 |
| B | 48.1 | 52.3 | 41.2 |
| C | 52.1 | 47.0 | 34.4 |
| W | 94.8 | 68.6 | 102.7 |
| SE | 57.2 | 72.2 | 11.8 |
| CSIRO example, 35.6°S 92.8°E | 65.8 | 64.9 | 58.0 |
| FE0086 | 24.4 | 37.2 | 25.3 |
| FD0078 | 17.2 | 0.75 | 35.7 |

[First seven sources](endpoints.csv) · [All 12 contacts](overlap.csv) · [Distances to image edges](framed.csv). These results use a different velocity product from CSIRO. Their published origin was conditional on the imagery containing debris, and our deterministic results cannot rule out the region.

## What breaks the match

- Of the 36 combinations of 12 contacts with three wind assumptions using the first weather record, just one endpoint is inside the reconstructed images. At 1.2% for FD0078, the miss to object 19 changes from 754 m to 2.26 or 1.24 km when we shift the observation by two hours earlier or later. With 1.1% or 1.3%, the 04:00 miss changes to 2.29 or 1.03 km. [Wind sweep](wind_test.csv) · [Timing and cluster exclusions](challenge.log)
- A backward calculation for the nine grade 5 points in the fourth image gives a coordinate median 3.48 km from FD0078 and 4.91 km from **a known shipwreck**, FE0152, under the first wind record at 1.2%. Under the second, FE0116 becomes the closest of the 12 sites at 7.34 km. Dropping the tight group of four still gives FD0078 for the first wind record and FE0116 for the second. [Origin comparisons](sensitivity.csv)
- From 4,096 random starting points spread by area within 25 km of FD0078, 976 finish in any scene. Four end within 754.094 m of the same object, 37 within that distance of any grade 5 object and 105 within it of any listed object. The scene count ranges from 912 to 1,038 if the boundaries move inward or outward 500 m. Starting points share a common current field. These are local sensitivity checks with a radius chosen after the match, **not** a significance test. [Controls](controls.csv)
- A separate grid uses the [paired timing arc](../timing/REPORT.md) from 33°S to 36°S every 0.02° and normal offsets from −25 to +25 nautical miles in 5-mile steps. At zero, 1.2% and 3%, respectively 25, 37 and 36 of 1,661 paths finish within 10 km of any grade 5 object. The grid extends over searched areas for comparison. It is too coarse to measure sub-kilometre alignment reliably. [Grid](grid.csv)
- The zero-wind surface model was worse after ten days than leaving each of two NOAA buoys stationary. Their position errors were 157 and 373 km. Both had underwater drogues, and neither was near the contact. The test provides no local error radius. It shows why apparent agreement to hundreds of metres is unsafe to interpret literally.

## Model and replay

We used [HYCOM GOFS 3.1 reanalysis](https://www.hycom.org/dataserver/gofs-3pt1/reanalysis) at zero depth on a nominal 0.08° grid. The source is experiment 53.X, [2014 OPeNDAP](https://tds.hycom.org/thredds/dodsC/GLBv0.08/expt_53.X/data/2014.html). Velocities are in thousandths of a metre per second. Of 125 time intervals three span six hours, the others three hours. We interpolated linearly in time, latitude and longitude. The wind fields are NOAA PSL six-hourly 10 m winds from [NCEP/NCAR R1](https://psl.noaa.gov/data/gridded/data.ncep.reanalysis.html) and [NCEP/DOE R2](https://psl.noaa.gov/data/gridded/data.ncep.reanalysis2.html). We use the valid times reported, including the R2 forecast fields. The two products are related. Their difference is only one source of uncertainty.

The added downwind component uses the 0%, 1.2% and 3% tests in [CSIRO Part III, pp. 6–8](https://www.atsb.gov.au/sites/default/files/2024-02/mh370_csiro-ocean-drift-iiil.pdf). It approximates wind and wave effects. No object-specific leeway measurements are assumed. Fourth-order Runge–Kutta steps are at most an hour on the WGS84 ellipsoid. Halving the step changed the first 21 endpoints by at most 12 m. A separately written five-minute geodesic midpoint integrator reproduced the two highlighted miss distances to within 2 m. Sixteen individual current values matched a second download in plain text. [Independent check](verify.log)

Additional [2](spread2.csv), [5](spread5.csv) and [10](spread10.csv) nautical mile random-walk examples add isotropic Gaussian increments with that radial RMS over one day, scaled by the square root of elapsed days. Each is a sensitivity calculation with 384 paths per starting point and wind assumption for the first seven sources. This is one interpretation of daily dispersion, without calibration to MH370.

Use Python 3, NumPy, SciPy, pyproj, Shapely 2 and Matplotlib. Run `sh replay.sh` in this folder. The included current subset, wind files, contact positions and satellite tables suffice offline. The sibling timing directory supplies the arc model. To retrieve the original current data in a clean copy, run `python3 acquire.py` with the included coordinate file or refresh that file from the [axes service](https://tds.hycom.org/thredds/dodsC/GLBv0.08/expt_53.X/data/2014.ascii?time,lat,lon,depth). Compare the output with [the file hashes](velocity.log). Winds are retrieved from the URLs in winds.py and winds2.py when local copies are absent.

Observation data adapted from Geoscience Australia, 2017 and 2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Current data from the HYCOM Consortium and Naval Research Laboratory. Wind data provided by NOAA PSL, Boulder, Colorado, USA. Analyses and visualizations are ours. Unsuitable for navigation.
