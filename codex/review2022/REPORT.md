# Can a public sonar map reproduce the 2022 MH370 review?

**It can reproduce the broad footprint. It cannot show where detection was reliable.** The public 5 m archive gives 4,885 km² of visible sonar within 40 nautical miles of 33.177°S, 95.3°E. Geoscience Australia (GA) reported reviewing about 4,900 km². Along one strip GA marked as having a lower chance of detecting objects, **all 14 sampled locations show continuous imagery within 100 m**.

The [official review](https://www.atsb.gov.au/sites/default/files/2024-02/mh370-data-review-2022-final-report-v2.pdf#page=8) therefore supports using the public imagery to check geography. A positive pixel does not establish a good look at the bottom. A blank pixel does not establish that no survey took place. The review did not cover our main northern, western or southeastern leads.

![Coverage and quality markers in the review disk](analysis/calibration.png)

## Which denominator?

The 40 NM radius is 74.08 km on WGS84. GA rounded the requested area to 17,000 km². It examined roughly 4,900 km² of higher-resolution Phase 2 data. The two rounded areas give 28.8%, reported as 29%. [GA’s methods and Table 1](https://www.atsb.gov.au/sites/default/files/2024-02/mh370-data-review-2022-final-report-v2.pdf#page=6) describe Go Phoenix synthetic aperture sonar and multibeam backscatter plus Fugro Equator side scan. Shipborne Phase 1 bathymetry lacked the required detail. Ocean Infinity’s 2018 data were unavailable to GA.

| Radius | Geodesic disk, km² | Go Phoenix and Deep Tow display, km² | All four displays, km² | Display fraction, all four |
|---:|---:|---:|---:|---:|
| 5 NM | 269.4 | 267.7 | 269.2 | 99.92% |
| 10 NM | 1,077.5 | 1,043.7 | 1,052.8 | 97.71% |
| 20 NM | 4,310.1 | 2,794.9 | 2,813.6 | 65.28% |
| 40 NM | 17,240.4 | 4,855.5 | 4,884.9 | 28.33% |

Each column counts overlap once. The first combination is a closer instrument proxy. Some Deep Tow lines could differ from those GA used, and the archive does not separate every backscatter source. Adding AUV and Dong Hai Jiu gives another 29.4 km². Within 10 NM the southeast quadrant accounts for 23.2 km² of the 24.7 km² blank on the 20 m test grid, consistent with GA's description. The exact review perimeter was unavailable. [Radial results](analysis/radial.csv) · [Per-platform checks](analysis/native.csv)

**A different denominator applies to the quality warnings.** Table 3 totals 72.79 km², made up of 71.22 km² documented previously and 1.57 km² newly identified. That is 1.49% of the rounded reviewed area, or 0.42% of the whole geodesic disk. Lower detection probability alone accounts for 48.91 km². The balance includes equipment failure, shadow, terrain avoidance, course deviations and new gaps. These are areas flagged for several different reasons. Neither percentage is a miss probability. Do not add these areas to the unreviewed area without the original polygons and overlap rules.

## The quality test

I compared map symbols from the [April 2022 report copy, Figure 3](https://www.dropbox.com/s/iy5yx89wi349lgk/mh370-data-review-2022.pdf?dl=0) with the native public displays. I used the [official V2 text](https://www.atsb.gov.au/sites/default/files/2024-02/mh370-data-review-2022-final-report-v2.pdf#page=9) for the findings and definitions. The visual measurements use the earlier copy because I could not extract the V2 figures directly. Exact agreement between editions is unverified.

- **Lower detection strip.** Fourteen samples along the long purple strip each showed 100% positive display within 100 m. All [17,426 native Go Phoenix cell centers](analysis/centers.csv) in those disks were positive before any resampling. After shifting those centers by 100 m in eight directions, the worst individual disk was still 98.9% positive. An illustrated shadow zone was 99.0% positive at the unshifted center.
- **Newly marked gaps.** At ten distinct pink marks, 100 m disks averaged 53% positive display. Moving the same disks 1 km in eight directions raised the average to 97%. Two neighboring marks near 33.410°S, 94.849°E and 33.415°S, 94.855°E sit over entirely blank 100 m disks even though the reconstructed review polygon contains both. All ten lie outside the public map's separate large-gap layer. These are examples of previously reported gaps. They are neither independent samples nor new search targets.
- **Counting only enclosed blanks fails.** On a 20 m grid, four-neighbor connected holes closed inside the disk total 9.75 km² across all products, or 39.13 km² on the two-product proxy. Requiring a bounding-box span greater than about 100 m on either grid axis gives 4.97 and 31.98 km². These omit open edges, sloping narrow shapes and poor data that remain visible. Results depend on connectivity and the span rule. They cannot recreate the official 72.79 km².

[Figure locations](analysis/examples.csv) · [Fine sampling](analysis/fine.csv) · [Position sensitivity](analysis/shifts.csv) · [Hole tests](analysis/holes.csv)

## Earlier hypotheses and later searches

Only **one of 321 core cell centers** from the [independent 16-scenario analysis](https://github.com/arniXIII/mh370/tree/56af9a46c34eb6349385c6e5fbec6ea43a856124/out) lies inside the requested disk. It is 34.41 NM from the review center, at 33.38°S, 94.66°E. The center is about 1.40 km outside the nearest positive historical display. Approximately 13% of its 0.04° cell shows historical imagery. The simplified review polygon overlaps a similar fraction. **The original data do not identify which part of this cell GA actually reviewed.** Both reconstructed 2018 Ocean Infinity footprints include its center, with substantially different margins. GA's conclusion cannot be applied to that later survey.

The original contact GP-038 lies 39.74 NM from the review center. The earlier [GA contact catalog](https://www.arcgis.com/home/item.html?id=53b12c81b3024726936859b84fa6692a) records a geological disposition and ROV dive 03. It is distinct from the eleven additional contacts described in 2022. FE0086, FD0078, FE0194, FE0196, the A/B and western and southeastern points, the eleven separate flat-field candidates and the ten conditional southern impact locations all lie outside the requested disk. No rates transfer to those sites.

The [MH370 Map](https://mh370map.com/data/search_areas.geojson) review layer is an approximation based on older imagery. Its intersection with the exact disk is 4,909 km². The broader 2014–17 outline covers 4,917 km² there. A second reconstruction gives 4,976 km². The AusSeabed Go Phoenix vector layer includes **13,910 km²** inside the disk because its boundary is a rectangle. Counting that rectangle as searched would badly inflate coverage. [Overlay results](analysis/overlap.csv) · [Sites tested](analysis/prior.csv) · [Inside the disk](analysis/inside.csv) · [Cell detail](analysis/cell.csv)

## A report consistency question

V2 [pages 6–7](https://www.atsb.gov.au/sites/default/files/2024-02/mh370-data-review-2022-final-report-v2.pdf#page=6) list GA_03, GA_04 and GA_11 as possibly human-made and describe separation greater than 20 NM. On Figure 2 in the earlier copy, GA_03 and GA_04 appear about **19.4 km, or 10.5 NM**, apart. The other two pairwise distances are about 43 and 35 NM. Even a 2 km error on each of the two closer positions would keep them below 13 NM. The original contact coordinates or a check of the revised map would resolve this numerical discrepancy. At roughly 19 km, the two marks are still widely separated. Nothing here links them to a common debris field or overturns the independent review.

I fitted figure margins to the latitude and longitude ticks using WGS84 UTM zone 45S, testing zones 43–48 for Figure 3. The resulting center is 32 m from the red marker in that image. An independent previous-contact symbol in Figure 2 lands 58 m from GP-038. These checks support the map alignment. Individual pixels represent about 91 m in Figure 3 and 205 m in Figure 2, and the plotted symbols are wider. The estimated coordinates are for comparison only. [Fit](analysis/calibration.csv) · [Checks](analysis/alignment.csv) · [Distances](analysis/separation.csv)

## Offline replay

After extraction, run `cd analysis` and `python3 -B replay.py` with NumPy, SciPy, pyproj and Shapely 2.1. Add `--figures` with Matplotlib. The package includes bit masks and overview extracts from all 7,447 native blocks needed for the circle, cropped vector layers, comparison points and map measurements. Each native block was checked against TIFF lengths, neighboring markers, trailer and zlib checksum. The offline code validates the masks against archived counts and replays the spatial comparisons. An optional `--archive` fetches about 381 MB in byte ranges from the [5 m archive](https://files.ausseabed.gov.au/survey/MH370-Phase2-SOnarImagery-Backscatter-5m-2018.zip) for a fresh extraction. `--mirror` checks symbol centroids if the original April file is supplied as `analysis/mirror.pdf` with PyMuPDF installed.

A value from 1 through 255 counts as positive display. Zero is ambiguous in some products, and Dong Hai Jiu uses 256 as a missing-data code. Sampling uses containing cells, a WGS84 surface-area element and geodesic radial cuts. Two 5 m sampling phases differ by only 0.06 km² in total displayed area. A coarser archive overview gives 4,903 km². Polygon comparisons use a 20 m grid. The ten pink marks and fourteen strip samples are selected visible color components, without any claim that symbol area measures the area of a gap.

Source imagery and derivatives credit the Governments of Australia, Malaysia and the People's Republic of China, Geoscience Australia / [AusSeabed](https://ausseabed.gov.au/data), 2017–2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Public outline excerpts credit [Frederik Lilani](https://github.com/lilani-dk/mh370-open-search-map), [arniXIII](https://github.com/arniXIII/mh370) and [CAPTION](https://www.mh370-caption.net/index.php/armada-tracking/). Masks, crops, map estimates, overlays and plots added. [Archive ledger](analysis/data/ranges.csv) · [Tile checks](analysis/data/tiles.csv) · [Source digests](analysis/data/origins.json)
