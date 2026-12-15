# Did Ocean Infinity leave a trace in GEBCO?

**No identifiable 2018 survey footprint emerged at the five sites.** All five were already mapped by a ship in Phase 1. The public GEBCO codes cannot show whether a later underwater vehicle scanned the same terrain. Neither coverage nor lack of coverage by Ocean Infinity can be inferred here.

![New labels in GEBCO from 2019 to 2026 and their proximity to the RV Investigator transit footprint](changes.png)

## The announcement and the record

[Ocean Infinity announced a 120,000 km² donation in June 2018](https://oceaninfinity.com/news/ocean-infinity-donates-120000-square-kilometres-of-data-for-missing-malaysian-airliner-to-gebco-seabed-2030-project/). A year later [GEBCO still described it in future tense](https://www.gebco.net/news/international-project-chart-worlds-ocean-floor-announces-doubling-data-available-definitive-0). GEBCO’s [2019 source list](https://www.gebco.net/data-products/gridded-bathymetry-data/gebco-2019) and [current acknowledgements](https://www.gebco.net/about-us/acknowledgements/our-data-contributors) credit the Australian MH370 Phase One release. I found no public receipt or source-to-cell record identifying the proposed donation in this region. An indirect contribution or an unpublished dataset remains possible.

## Three independent checks on the interpretation

**1. Which source can explain the cells?** Both historical SRTM15+ source grids examined, versions 2.4 and 2.7, assign 10118 to every grid center within 3 km of each sample. The [v2.4 key](https://topex.ucsd.edu/pub/srtm15_plus/sid_filelist_metadata.txt.V2.4) maps this ID to AGSO’s si46_45m tile. The table’s 2018 field does not establish acquisition that year. The [Australian Phase 1 release](https://researchdata.edu.au/mh370-phase-1-ga-4430/3439692) contains the corresponding SI46_45m map with a 14 February 2017 ZIP timestamp. It shows nonwhite imagery at all of these cells. The shipborne Fugro Equator survey footprint also includes them all. The SI46 display map is RGB. Only its footprint was used. Depth comparisons use a separate [150 m GA grid](https://pid.geoscience.gov.au/dataset/ga/122551).

**2. Would the code reveal another survey?** GEBCO’s [type code 11](https://www.gebco.net/data-products-gridded-bathymetry-data/gebco2026-grid) indicates multibeam data and carries no mission ID. Across the 41,725 cells inside the estimated Site 1 outline in the study area, 40,252 already bore code 11 in 2019. Replacing every one of those 41,725 cells with a new multibeam measurement could change the code in only **1,473 cells (3.53%)**. Within each of the five 3 km circles, it could change none. This is a test of label sensitivity under complete replacement, not a detection probability. The first GEBCO grid compared is from after the 2018 search.

| Sample | 3 km cells | Code 11 in both editions | Phase 1 map present | Nearest newly labeled center in region | Median absolute depth change 2025–26 |
|---|---:|---:|---:|---:|---:|
| A | 162 | 162 | 162 | 52.3 km | 6.0 m |
| B | 162 | 162 | 162 | 53.5 km | 6.0 m |
| C | 160 | 160 | 160 | 45.5 km | 4.0 m |
| West | 162 | 162 | 162 | 42.1 km | 5.0 m |
| Southeast | 160 | 160 | 160 | 36.6 km | 6.5 m |

The circles overlap. All distances refer to centers inside the study rectangle. A changed depth also cannot identify a new voyage. Among 187,229 persistent code-11 cells, 171,498 changed depth from 2025 to 2026, with a median absolute change of 4 m across the persistent cells. The base grid and processing can change too. SRTM15+ v2.7 is the 2025 base. The 2026 compilation uses v2.8. The historical SRTM identifiers are a provenance check, never a decoding of the final GEBCO pixel. [Site table](sites.csv) · [ID key extract](SID_excerpt.txt)

**3. Where do labels actually change?** Across 259,200 cells from 90.75–93.25°E and 36.25–34.45°S, 586 changed from code 40 (prediction) to 11 between 2019 and 2026. None falls inside the traced 2018 Site 1 outline. Of these, 547 (93.3%) overlap [Australia’s public survey register](https://warehouse.ausseabed.gov.au/geoserver/ausseabed/ows?service=WFS&request=GetCapabilities) record 20200002S for the [RV Investigator 2020 transit](https://doi.org/10.25919/5f7e3b93126ea). The 440-cell and 108-cell patches in the southeast touch the analysis boundary. They had zero multibeam labels in 2020, and 440 and 98 respectively by 2022. These are plausible contributions from another survey. [Changes](transition.csv) · [Patch dates](clusters.csv) · [Register comparison](register.csv)

This last match is geographic only. The registered transit footprint is broader than the linked Broken Ridge product. The 200 m BAG file has **no valid depths** in its southwestern crop intersecting our box. We cannot verify an exact source match. The footprint is a coarse control, and small shifts can even improve agreement. For example an eastward shift by a single column gives 556 overlapping cells. Conversely 2,073 cells lost code 11 between editions. Archive revision affects labels in either direction.

As a separate test, 187,081 of 187,815 current multibeam cells contain previously mapped Phase 1 terrain in the sampled 3×3 neighbourhood of the 150 m product. Of 430 centers farther than 1 km from the nearest such supported center, 417 are in the Investigator footprint. All 430 lie east of 93.03°E, south of 35.96°S and outside the Site 1 outline. This test is limited to the crop. Neither pre-existing bathymetry nor the absence of a new code settles side-scan or synthetic-aperture sonar coverage.

**Decisive evidence** would be a contribution accession, mission-specific grids with geographic provenance from the Seabed 2030 regional center, and accepted sonar swath boundaries, terrain shadows and rejection logs from the operator or Malaysia. No search area should be discarded based on these grids.

## Replay

From this folder run Python 3.11+, NumPy, SciPy, pyproj and optionally Matplotlib. Original downloads are unnecessary for the included check.

```sh
python3 audit.py
python3 verify.py
python3 plot.py
```

The script uses native 15 arc-second cell centers and WGS84 geodesic radii. It counts eight-connected patches only inside the analysis rectangle. Local depth values refer to the GEBCO cell center nearest each coordinate. [Run output](log.txt) · [Verification and footprint shifts](check.txt) · [Optional rebuild](REBUILD.md)

Data comprise [GEBCO Compilation Group, GEBCO 2026](https://doi.org/10.5285/4f68d5c7-45eb-f999-e063-7086abc036fa) and [archived GEBCO grids](https://www.gebco.net/data-products/historical-data-sets), [Tozer et al. SRTM15+](https://doi.org/10.1029/2019EA000658), Geoscience Australia / AusSeabed and the governments of Australia, Malaysia and China, plus [Coffin et al. and the CSIRO Marine National Facility](https://doi.org/10.25919/5f7e3b93126ea). The Site 1 mask follows [Frederik Lilani’s tracing](https://github.com/lilani-dk/mh370-open-search-map) via [MH370 Map](https://mh370map.com/data/search_areas.geojson), with reported georeferencing RMS about 1.2 km. Australian and traced map inputs are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Crops, comparisons and graphics derived here. Unsuitable for navigation.
