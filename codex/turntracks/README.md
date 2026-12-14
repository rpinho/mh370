# Southern survey navigation and coverage maps

Private research. I recovered two survey coverage figures and a reconnaissance map. **I found no georeferenced navigation record that establishes a specific ship or sonar pass across the 12 simulated positions or the original four.** The figures support a several-kilometre offset from the plotted search bands. Their resolution cannot establish whether the nearest kilometre was searched. None of these positions is a detection.

## What is on the original charts?

The [ATSB operational report](https://www.atsb.gov.au/sites/default/files/investigation-reports/operational-search-for-mh370_final_3oct2017.pdf#page=229) includes Fugro report GP1500 figures 3.8 and 3.9, respectively Deep Tow coverage and AUV infill tracks. The closest colored pixels on those figures give the following approximate distances. The right columns use visible pixel centers in the public overview raster. The two representations can share original data.

| Modeled location | Deep Tow chart | AUV chart | Deep Tow overview | AUV overview |
|---|---:|---:|---:|---:|
| 206 | 8.08 km | 31.46 km | 9.21 km | 33.67 km |
| 207 | 6.95 | 31.39 | 8.14 | 31.13 |
| 416 | 8.29 | 31.63 | 9.34 | 33.81 |
| 417 | 7.04 | 31.37 | 8.22 | 31.15 |
| 386, comparison | 4.97 | 28.50 | 6.44 | 30.91 |
| 12 interpolations | 7.72–8.35 | 32.51–34.04 | 8.63–9.31 | 32.23–33.95 |

The [interpolations](cells.csv) use durations 93–98 and indices 0 and 132 from the edgepair analysis. They were selected for missing depth and backscatter within 1 km, so these are dependent diagnostic examples. Their selection can favor the observed pattern. The other rows come from the [survey analysis](survey.csv). Decimal precision is for reproduction only.

I initialized a UTM 45S similarity transform with eight distant landmarks on the reconnaissance bathymetry, then refined it by iterative nearest-edge fitting outside an approximately 65 km disk. The exclusion radius is an estimate from 1,050 m Web Mercator pixels scaled by 0.83 km per pixel. Within the disk 410 withheld backdrop edge points had nearest-edge residuals at the 95th percentile of 1.35 and 1.49 km. Nominal chart pixels span 1.63 and 1.92 km. These residuals are one-way distances and can understate along-edge offsets. They do not bound the placement of colored overlays. No random translation of 5–20 pixels in 4,096 trials matched either median residual.

With looser color extraction, four alternate UTM fits plus the nominal model give 7.72–8.60 km and 32.10–34.33 km for the 12 cases. Strict colors give 8.85–9.82 and 33.52–35.50 km. The nearest loose pixels remain 4.56 and 28.71 km away after subtracting one full pixel and the held-out 95th percentile for each UTM fit. These are sensitivity margins only. An affine Web Mercator stress test failed locally with 95th percentile errors of 4.55 and 3.45 pixels. Its approximate physical scale uses a local cosine adjustment. See [fits](fit.csv) and [controls](fit.txt).

At 4,096 randomly drawn visible overview centers per product, the loose mask never missed as far as the closest interpolation. Strict Deep Tow missed that far 50 times, so narrow or faint lines can disappear. Among 4,096 absent centers, 3,676 and 2,282 respectively were at least as distant as the closest interpolation under loose color selection. A 25-pixel shift roughly along the prevailing survey direction produced only 24 and zero such misses even at visible centers. A perpendicular shift produced 392 and 373. The test is weak along track. Spatial correlation, JPEG artifacts and compression of the survey lines preclude inference about accepted swaths or individual passages.

[ATSB figure 48](https://www.atsb.gov.au/sites/default/files/investigation-reports/operational-search-for-mh370_final_3oct2017.pdf#page=77) places the nearest detected October color at least 18.9 image pixels away from these examples by graticule interpolation. It depicts only October–December 2014 Fugro Equator mapping. Color absence cannot exclude another trip or another vessel.

## Archive checks

* [NCI](https://geonetwork.nci.org.au/geonetwork/srv/eng/xml.metadata.get?uuid=19fc382c-6317-48d6-b174-4b4664fb10cd) records retirement of its collection in April 2025. The original [directory listing](catalog.htm) preserves the cleaned point-cloud path. Both checked catalogue URLs returned 404. [Query log](sources.csv).
* The [Geoscience Australia ZIP](https://files.ausseabed.gov.au/survey/MH370Search_Surveys_GeoCAT_82625_GeoTIFF.zip) contains [map products](listing.txt). SJ45 panels named 40m have actual RGB pixel spacings of 116.32 and 135.73 m in UTM 45S. Both show color at 206 and 416 and blank centers at 207, 386 and 417 under either pixel convention. Matching world-file and TIFF numeric tiepoints do not settle the center-versus-corner ambiguity. These are derived images.
* [NOAA ICOADS](https://www.ncei.noaa.gov/products/international-comprehensive-ocean-atmosphere-data-set) October–December 2014 final untrimmed R3.1.0 and January 2015 R3.0.2 near-real-time files yielded 2,329 regional reports out of 10,490,763. January used the available near-real-time archive instead of the planned final one. Thirteen reports had ship codes 0–5, all type 5 with duplicate field 1. The closest to any of the five original centers was 95.968 km from 417. No report of any type lay within 20 km. This limited weather sample cannot establish navigation absence throughout 2014–17. The 4,096 synthetic positions checked report precision, time shifts and geodesic recovery. No named ship join was possible.
* [AMSA](https://www.operations.amsa.gov.au/spatial/DataServices/Download?contentItemId=923) offers monthly positions but supplies a terms form. No terms were accepted and no request was sent. Hourly, de-identified fixes could constrain vessel motion only after independent identification.

A decisive check requires time-stamped navigation, towfish or AUV positioning, sonar range, acceptance and reacquisition logs. Ship presence alone would not resolve this question.

## Replay

Use Python with NumPy, SciPy, Pillow and pyproj. Run `sh replay.sh` for a hash-checked offline analysis. The compact inputs preserve the report's original embedded JPEGs for private checking only. To regenerate from the full local files, use `python3 pdf.py ../../disposition/2017c.pdf` with PyMuPDF, followed by sj.py, field.py, masks.py and extract.py in that order. Those use ../raw/optimal.zip, ../../records/grid.tif, ../../southmask/src/display.npz and the four ../raw/YYYY-MM.gz files respectively. weather.py downloads missing monthly archives and [receipts](receipts.csv) record hashes. The Python fetch scripts preserve the search procedure. Current catalogues may differ. [Phase 1](https://pid.geoscience.gov.au/dataset/ga/122551) and [Phase 2](https://doi.org/10.4225/25/5b0cd3b139def) data are credited to Geoscience Australia and the governments of Australia, Malaysia and China.
