# Northern MH370 leads checked against native sonar imagery

12 December 2026 · No wreckage identified

**Point A merits the first request for historical AUV coverage data among these three.** A lies about 2 km from the closest displayed Deep Tow sonar. B, close by, lies about 1 km away. C is marginally farther from Australian-led imagery but lies just 1.6 km beyond an uncertain boundary of Ocean Infinity's 2018 operations. The public [MH370 Map](https://mh370map.com/) already marks the gap containing A and B. These coordinates are screening points for a data request. Their ranking by clearance cannot establish the probability of a crash there.

![Native Deep Tow pixels around A and B](north.png)

## Site comparison

Distances in km from each location. All three points lie outside the respective later search estimates. See [native pixel counts](native.csv), [historical tracks](track.csv), [later polygons and vessel checks](later.csv), and the [run log](replay.log).

| Point | S | E | Nearest Deep Tow pixel | 2018 Site 1 edge | Modeled 2025–26 edge | 6–12 Dec 2026 ship |
|---|---:|---:|---:|---:|---:|---:|
| A | 34.81045 | 92.69278 | 2.00 | 7.99 | 12.68 | 22.30 |
| B | 34.81773 | 92.70389 | 0.97 | 9.27 | 12.77 | 23.58 |
| C | 34.78569 | 92.62271 | 2.18 | 1.58 | 15.94 | 16.17 |

The native 512 × 512 tile at B was much larger on disk than a blank tile. Its 67,927 nonzero pixels, 229 distinct values including zero, and 37.5 intensity-unit standard deviation among nonzero pixels show genuine texture in part of the tile. The pixel at B is zero. Only 35 positive pixel centers fall within 1 km of B, all at least 973.7 m away. At A the whole tile is zero. The nearest positive pixel is 2,001.1 m from A. Across the extension around C, none appears nearer than 2,183.3 m. These are ellipsoidal WGS84 center distances. Precision is limited by raster resolution and registration.

In both neighborhoods the native Fugro AUV crop is entirely zero and the Dong Hai Jiu 101 crop is entirely 256, its declared no-data code. GoPhoenix starts east of all three points, and the neighboring four decoded blocks are all zero. The other products may have ambiguous blank values. These images are a visualization product processed from high-resolution surveys. Absence of texture cannot rule out other observations, processing omissions, later revisits, or a hidden swath.

## Challenge from later operations

The [alternative MH370 Map search polygons](https://mh370map.com/data/search_areas.geojson) put both earlier southern leads (35.697°S 91.241°E and 35.870°S 92.435°E) inside the 2018 Site 1 outline by 7.83 km and 4.58 km. This contradicts the earlier working assumption that both sit outside the later footprint. This alternate boundary was traced by [Frederik Lilani](https://github.com/lilani-dk/mh370-open-search-map) from Malaysia's 24 April 2018 Diagram 1 with reported georeferencing RMS about 1.2 km. It describes a search box with possible holes. Only a georeferenced swath log could settle how much of the box was scanned. Point C’s 1.58 km margin is particularly fragile.

- [CAPTION](https://www.mh370-caption.net/index.php/armada-tracking/) hourly observations put the nearest Seabed Constructor track segments on 29 January 2018 at 10.6, 11.8 and 4.7 km from A, B and C. The nearest segments below 8 km/h were 12.4, 13.3 and 11.4 km from those points. Armada 78 06 came within about 16.0, 15.7 and 14.7 km in February 2025.
- [AP reported a new search](https://apnews.com/article/1ba20b82f0414e09cc45005ec6c8473d) starting 6 December 2026. I checked 335 public [Armada 86 05 fixes](https://mh370map.com/api/live) from 6 December through 12 December 2026, 23:00 UTC, interpolating only segments up to an hour long. The [daily log](https://mh370map.com/news/search-log) documents the distinction between ship and AUV movements. Ship proximity cannot prove or disprove sonar coverage.

Ask for accepted swath polygons, gaps and mission identifiers around A–C for Seabed Constructor on 29 January 2018, Armada 78 06 on 23–26 February 2025, and Armada 86 05 from 6 December 2026 onward. The AUVs can work far from their host. All apparent gaps remain provisional.

## Reproduction

Run `python3 replay.py` in an empty copy of this package. Requires curl, NumPy, SciPy, pyproj, Shapely and Matplotlib. The script reads the [GA Phase 2 visualization archive](https://files.ausseabed.gov.au/survey/MH370-Phase2-SOnarImagery-Backscatter-5m-2018.zip) via HTTP byte ranges (about 100 MB), parses the embedded GeoTIFF directories and decodes the native five-meter tiles. The restart routine uses stored DEFLATE block boundaries. At least eight unique GDAL tile length markers must agree on absolute byte offset. Every decoded tile is checked for prefix length, trailer repetition and zlib checksum. SHA-256 hashes guard the four stitched crops. Source archive URL and version are fixed in archive.py. CAPTION historical files are pinned to commit 3e88c149b2a5e3a6bc64f89bc598e380b1e4585f. Later layers and live ship feeds can change or roll off. Comparison hashes for this snapshot are in replay.py. The script reports changes and fails if the live feed no longer covers the cutoff. The raw live feed is not redistributed.

[Source imagery](https://doi.org/10.4225/25/5b0cd3b139def) from the Governments of Australia, Malaysia and the People's Republic of China, 2018, Geoscience Australia / AusSeabed, CC BY 4.0. Crops, analysis and annotations added. Alternative polygons from MH370 Map, including [Frederik Lilani's open search map](https://github.com/lilani-dk/mh370-open-search-map), CC BY 4.0, and vessel reports via CAPTION. Research only, unsuitable for navigation.
