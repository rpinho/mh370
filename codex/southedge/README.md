# Where the southern public sonar image ends

The two selected positions have **multibeam depth information and no visible return in either public high-resolution mosaic at their coordinates**. The blank edge persists down to the nominal 5 m product. It lies only tens of metres from visible Deep Tow pixels. This checks the display product. No evidence here establishes missed inspection, detection performance or wreckage.

| Sample | Longitude E | Latitude S | Nearest Deep Tow image center | Visible Deep Tow centers within 100 m | Depth grid |
|---|---:|---:|---:|---:|---:|
| A | 89.90227771 | 38.02103634 | 16.66 m | 511 of 1,241 | −3,852 m |
| B | 89.91167246 | 38.01585545 | 23.94 m | 448 of 1,250 | −3,657 m |

The [Phase 2 display archive](https://files.ausseabed.gov.au/survey/MH370-Phase2-SOnarImagery-Backscatter-5m-2018.zip) provides processed imagery. In each Deep Tow and AUV overview cell containing either sample, all 64 native image centers beneath that cell are zero. All 1,292 AUV centers within 100 m of each sample are zero. The remaining two layers lie outside these coordinates. Zero is our display mask convention. The mosaics have no per-ping quality ledger. Even a visible pixel cannot establish usable side-scan detection at a point.

Of eleven [AusSeabed register](https://warehouse.ausseabed.gov.au/geoserver/ausseabed/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=ausseabed:MARINEDATAREGISTER_ACQUISITIONS_INDEX&outputFormat=application/json&bbox=89.895,-38.03,89.92,-38.01,EPSG:4326) records, only Fugro Equator GA 4421 covers either point under point-in-polygon tests. Its [150 m combined depth product](https://files.ausseabed.gov.au/survey/SouthernIndianOcean-MH370-Bathymetry-150m-2017.zip) has finite depth values at both. A compiled depth grid may interpolate among acoustic soundings. It cannot substitute for towfish navigation, accepted swaths, an assessment of sonar shadows or independent side-scan coverage.

The [GEBCO 2026 type grid](https://dap.ceda.ac.uk/bodc/gebco/global/gebco_2026/type_identifier_grid/netcdf/gebco_2026_tid.nc) assigns multibeam code 11 to every cell center within 1 km of each sample, 17 at A and 18 at B. These coarse cells may share the source above. Satellite inference does not explain their classification. The optional tid.py downloads the [recorded byte range](tid.txt) using the cached netCDF header.

## Reproduction

Run `sh replay.sh` here with Python 3.12, NumPy, PyProj and Shapely. The [audit log](CHECK.txt) includes 4,096 synthetic grid coordinate roundtrips and mismatches, center assignments by direct intervals and grid indices, and geodesic distances. An initial alignment check incorrectly rejected a vote table containing only the true byte offset. It now checks for exactly one repeated offset and includes a single-offset test.

Native tiles are in sample.npz with the original compressed streams. The [byte checks](ranges.txt) correspond to archive half-open intervals 492000000–500000000, 499000000–504500000, 3584500000–3590000000. Alignment used 71, 43 and 22 distinct matching tile lengths, with size headers and repeated trailers verified. Rebuilding the compact files uses the original work directories and a separate copy of the north helper scripts. Run `python3 pack.py ../../north` and `python3 depth.py ../../north ../../records/grid`. Metadata and extracts derived from Geoscience Australia, AusSeabed, the Australian, Malaysian and Chinese governments and GEBCO. Private analysis, unsuitable for navigation.
