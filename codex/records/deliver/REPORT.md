# MH370 terrain and the edges of the earlier survey

**12 December 2026. The northern gap looks like the edge of a swath on gently sloping ground.** At A and B no sampled 1 km neighbourhood slope exceeds 10°. The gap opens out between diagonal strips in the old imagery. The southeastern comparison site lies against much rougher terrain. These observations inform which survey records to inspect. None shows wreckage or establishes whether subsequent searches covered these sites.

![Slope of the seabed and the limits of early imagery](terrain.png)

## Depth and relief

The [Geoscience Australia Phase 1 product](https://pid.geoscience.gov.au/dataset/ga/122551) is a weighted grid of hull-mounted multibeam measurements from June 2014 through February 2017. Its purpose was to map the seabed before searching it. Slopes and relief below are calculated within a 1 km radius. Depth refers to the cell nearest the coordinate. Relief means deepest minus shallowest depth. The last column is the fraction of slopes above a descriptive 10° threshold. That threshold is not a sonar performance limit.

| Sample | Coordinates, S and E | Depth m | Relief m | Median slope | 95th percentile | Above 10° |
|---|---|---:|---:|---:|---:|---:|
| A | 34.81045, 92.69278 | 4,106 | 72 | 2.32° | 5.90° | 0% |
| B | 34.81773, 92.70389 | 4,082 | 56 | 2.22° | 5.89° | 0% |
| C | 34.78569, 92.62271 | 4,273 | 95 | 3.37° | 6.88° | 1.4% |
| W | 35.69682, 91.24056 | 4,008 | 142 | 4.58° | 13.13° | 10.9% |
| SE | 35.87045, 92.43500 | 4,182 | 374 | 8.32° | 27.58° | 39.3% |

**Controls.** We also sampled four points 10 km north, east, south and west of each map center, irrespective of coverage. The control south of A had a 7.38° median and 27.5% above 10°, yet visible Phase 2 data at all sampled cells within 1 km. The SE north control had a 9.6° median and 43.3% above 10°, also with visible data throughout. Conversely the shallow-sloping control north of W had no visible Phase 2 data. Slope alone does not explain the empty pixels. Visibility says nothing about full detection quality.

**Sensitivity.** At 2 km, A and B include steep terrain, with 7.8% and 8.7% above 10°. A regional grid can miss smaller obstacles. A wider gradient baseline about 980 m instead of 245 m reduces 1 km median slopes to 1.75° at A, 1.34° at B and 5.93° at SE. Direct altitude, geometry and shadow records would be needed to diagnose a missed return. [All sites](sites.csv) · [500 m through 20 km neighbourhoods](terrain.csv)

## Is this an isolated hole?

I tested four-neighbour connections to each edge of a 40 km square on a 40 m grid, then repeated at 120 m. The imagery mask uses positive values except 256 in the four [GA Phase 2 visualization overviews](https://doi.org/10.4225/25/5b0cd3b139def). Zero values can be ambiguous. Omitted returns and processing effects remain possible. The comparison in this section deliberately excludes Ocean Infinity.

* A and B connect to the north and east sides through blank pixels on both grids, even after adding the Deep Tow vector footprint. Expanding the visible coverage by 1.5 km still leaves a route from A to the east side. B lies much nearer a visible edge. C connects to the north and west. W and SE likewise connect to the limits of their maps.
* The apparent enclosure of A and B when adding all the [AusSeabed vector layers](https://warehouse.ausseabed.gov.au/geoserver/ausseabed/ows?service=WFS&request=GetCapabilities) is caused by the **GoPhoenix file rectangle**. It begins at 92.71456679°E, about 2 km from A. The closest positive GoPhoenix overview sample is about 17.31 km from A. Inside 10 km the rectangle includes 73,568 samples, none positive on that layer. The rectangle can serve as a conservative exclusion but cannot prove a swath.
* The imagery provides stronger support for a boundary of the 2014–17 survey product than a local terrain-related hole. It cannot identify the operational reason why imagery ends. It would take accepted navigation tracks and survey quality logs to do so. [Connectivity and distance tests](connectivity.csv) · [Straight-ray tests](edges.csv)

## Later records

[ATSB’s 2022 review](https://www.atsb.gov.au/sites/default/files/2024-02/mh370-data-review-2022-final-report-v2.pdf) documented terrain avoidance and shadow zones, and said the hull-mounted data lacked resolution to identify debris. Its study was within 40 nautical miles of 33.177°S, 95.3°E, elsewhere. Its rates cannot be assigned here. It excluded Ocean Infinity data.

I found no public official accepted-swath layer for 2018 or 2025–26 in the records checked. The [NOAA multibeam database](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc%3AG01034%3Bview%3Diso) returned only the 2019 Thomas G. Thompson transit survey TN364 for 90.8–93.1°E, 36.2–34.5°S. Its approximate display segments pass 26–32 km from the northern samples. The registry also omits the known Australian search in this query, so absence carries no exclusion weight. [Track calculation](tn364.csv)

[Ocean Infinity announced a 120,000 km² donation of AUV data to Seabed 2030](https://oceaninfinity.com/news/ocean-infinity-donates-120000-square-kilometres-of-data-for-missing-malaysian-airliner-to-gebco-seabed-2030-project/). [GA’s 2018 symposium slide 5](https://www.gebco.net/sites/default/files/documents/minchin_gebco_symp_2018.pdf) describes the Phase 3 extent as 112,000 km². Neither area total proves local coverage. Ask for source IDs, georeferenced source footprints, AUV mission traces and accepted swath boundaries with rejection flags.

## Method and replay

The source GeoTIFF is in Web Mercator with 150 m pixel spacing. Correcting for projection with a WGS84 geodesic gives roughly 121–123 m between nearby cell centres. That spacing does not imply greater effective resolution. A 3×3 Horn gradient weights orthogonal neighbours twice as much as diagonals. Slopes are in degrees. Independent Sobel checks and a 13% synthetic plane validate the implementation. Within each 1 km circle all terrain cells have data. The projection for each circle is centered on the sample. Distances to outlines are approximate because the coverage test uses overviews. Use the native 5 m analysis for nearest visible pixel distances.

The package includes [metadata](meta.xml), compact windows, masks and NOAA search records. Run from this directory with Python, NumPy, SciPy, Shapely, pyproj and Matplotlib.

```sh
python3 test.py
python3 fine.py
python3 tracks.py
python3 verify.py
python3 plot.py
```

For full extraction, first run `python3 fetch.py` to retrieve the [GA archive](https://files.ausseabed.gov.au/survey/Southern%20Indian%20Ocean%20(MH370)%20Bathymetry%202017%20150m.zip). Compare [source hashes](origin.txt). With 0.tif through 3.tif and dt, dh and ph GeoJSON files from the earlier seabed replay in the sibling seabed directory, run `python3 extract.py`, then `python3 fine.py --extract`. Run `python3 ncei.py` to refresh the NOAA geometry separately. Dynamic records may change.

Data from Geoscience Australia / AusSeabed, Governments of Australia, Malaysia and the People’s Republic of China, MH370 Phase 1 (2017) and Phase 2 (2018), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived crops, terrain gradients, masks and graphics. Research only, unsuitable for navigation.
