# Sources and reproduction

The [review](README.md) uses the [Study 28](../../studies/28_unified_fork_a_targets/) geometry from hub commit `5e840b9`. The pinned GeoJSON includes corrected contact descriptions with unchanged coordinates and polygons. It is a retrospective check of selected regions. Cluster membership indicates proximity or overlap. The members share source data and must not be counted as independent confirmations. The tables include U-09 only as a control.

## Reading the tables

- [overlays.csv](overlays.csv) uses WGS84 longitude and latitude, then UTM 46S (EPSG:32746) for polygon area and boundary distances. The polygon area is the area of the actual GeoJSON geometry, which may differ from a reported full feature area. Reference coordinates come from the feature properties. The 2018 fraction uses the union of features labelled `covered` only. Positive `inside18_km` means inside the trace, negative outside. `to_L1_m` is distance to the closed polygon, zero anywhere inside. `in_L1_pct` uses the member as denominator. Contact distances are ellipsoidal point-to-point distances. `none` means no selected contact point within the polygon, including its boundary.
- [imagery.csv](imagery.csv) counts native pixel centres per polygon and layer separately using Rasterio's default centre rule. Visible means positive and different from 256. DHJ has 256 for all sampled polygon cells, so treating its zeros as visible changes nothing. For other layers, excluding zero is a display convention. Counts exclude locations outside the raster. A layer percentage divides by the cells inside both polygon and raster. Layer percentages cannot be added. The references for H01 pockets 1 and 5 use the rounded coordinates in [Study 28 §1](../../studies/28_unified_fork_a_targets/REPORT.md#L22-L25) and have point samples only. The FE0196 split partitions the 500 m comparison disk with the original fragmented L1 geometry. [The map](fe0196.png) uses nearest-neighbour AUV display values and closes sub-metre seams for drawing only.
- [surface.csv](surface.csv) reports the minimum WGS84 geodesic distance from each reference point to any archived position in the period, with no speed or dwell filter, interpolation or assumed sensor range. A report may be a reconstructed position. Rows and timestamps are correlated. No ship position certifies AUV deployment, altitude, navigation, swath quality or recovery. This measure differs from the sustained-dwell buffers in Study 28.
- No acceptance probability or detection probability is calculated. Dates are UTC. Figures are rounded for comparison, especially near cartographic edges.

## Inputs

1. **Geoscience Australia.** [Phase 2 5 m visualization metadata](https://ecat.ga.gov.au/geonetwork/srv/api/records/7c59b965-ec36-40dd-95da-ba54eb7cd777/formatters/xml) and [AusSeabed ZIP](https://files.ausseabed.gov.au/survey/MH370-Phase2-SOnarImagery-Backscatter-5m-2018.zip). For the full replay extract the TIFF in each nested archive. Use the GoPhoenix SAS 2014–15, DHJ SAS 2016, AUV side scan 2015–17 and Deep Tow side scan 2014–16 products in that order. The [contact catalog](https://www.arcgis.com/home/item.html?id=53b12c81b3024726936859b84fa6692a) has 43 published points. Four Class 3 records from [illustrative locations](https://www.arcgis.com/home/item.html?id=f9312a20add442558463677cd1e021ad) supplement those. This is a selection. Coordinates are indicative. The table does not assume that a return originated in any particular display pixel. Source for the adapted data and map: Governments of Australia, Malaysia and the People's Republic of China, 2018, MH370 Phase 2 data, © Commonwealth of Australia (Geoscience Australia) 2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
2. **2018 progress.** [Malaysian Update 10](https://web.archive.org/web/20210411182714id_/http://www.mh370.gov.my:80/en/mh370-underwater-search-2018?download=132:3-april-2018-english-version) and [Update 18](https://web.archive.org/web/20190920215828id_/http://mh370.gov.my/en/mh370-underwater-search-2018?download=150:29-may-2018-english-version), Diagram 2. The [in-repo trace](../../codex/marknewcoverage/oi-2018-coverage-traced.geojson) is by [Lilani, mh370-open-search-map](https://github.com/lilani-dk/mh370-open-search-map), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), reprojected and intersected here. Site 1 source maps resolve about 0.93–1.26 km per pixel. The trace metadata warn of fit and tracing errors on the kilometre scale. Credit also to Lilani for the S34–35 gap inventory.
3. **Surface observations.** [MH370-CAPTION](https://www.mh370-caption.net/index.php/armada-tracking/), [pinned snapshot](https://github.com/trise5631/trise5631.github.io/tree/a49d9ee72a1ea9f8f756ec59006a3470356ae319). No tracks are redistributed. The [official report](https://www.mot.gov.my/en/Kenyataan%20Media/Year%202026/MH370%20Search%20Operation%202025-2026%20-%20Update%20to%20Families.pdf) supplies search dates rather than track-file phase numbers. Grouping by UTC calendar day is an approximation around date boundaries.

| Period | Reports | Dates represented |
|---|---:|---|
| 2018 | 3,182 | Seabed Constructor, 19 Jan–9 Jun 2018, gaps between files |
| early_2025 | 1,008 | Armada 78 06, 8 Feb–24 Mar 2025 |
| contract_dates | 672 | 25–28 Mar 2025 and 31 Dec 2025–23 Jan 2026 |
| other_2025_jan26 | 531 | Remaining phase-file dates, 29 Mar–8 Apr and 23–30 Dec 2025, 24–28 Jan 2026 |
| late_2026 | 1,138 | Armada 86 05, 21 Nov–15 Dec 2026 14:00 UTC, kept separate from the earlier contract dates |

## Replay from this directory

Python 3.12 with NumPy 2.5.5, Rasterio 1.5.2, Shapely 2.2.0 and pyproj 3.8.0 was used. The optional plot uses Matplotlib 3.11.2. `check.py` reads the committed tables and repository geometry without downloads. It includes a second projection for the FE0196 distance and checks the native pixel partition.

```sh
python -B check.py
```

For a full recalculation, place the two GeoJSON responses and eight track files in an input directory. The following retrieves only the small public inputs. JavaScript files are parsed as text. Live services may change. [Checksums](inputs.sha256) pin every input, including the two files already in this repository. A mismatch stops the replay.

```sh
set -eu
mkdir -p inputs
base=https://services1.arcgis.com/wfNKYeHsOyaFyPw3/arcgis/rest/services
query='FeatureServer/0/query?where=1%3D1&outFields=*&outSR=4326&f=geojson'
curl -fsSL "$base/MH370_Phase_2_contacts/$query" -o inputs/contacts.geojson
curl -fsSL "$base/Contact_Locations/$query" -o inputs/examples.geojson
tracks=https://raw.githubusercontent.com/trise5631/trise5631.github.io/a49d9ee72a1ea9f8f756ec59006a3470356ae319
for name in sc1 sc2 sc3 sc4 phase1 phase2 phase3 tracking
do
    curl -fsSL "$tracks/$name.js" -o "inputs/$name.js"
done
python -B replay.py inputs regenerated
cmp overlays.csv regenerated/overlays.csv
cmp surface.csv regenerated/surface.csv
```

With the four separately extracted TIFFs named as below, add the pixel census and map.

```sh
python -B replay.py inputs regenerated --rasters gp.tif dhj.tif auv.tif deeptow.tif
cmp imagery.csv regenerated/imagery.csv
python -B plot.py auv.tif regenerated/fe0196.png
```

## Blind check and the FE0196 boundary

A second AI referee was given the geometry, target IDs, public data and the question about FE0196. The referee recorded the findings before seeing the PR's numbers, code, figure or interpretation. This checks the analysis independently using the same underlying observations. It is not external peer review.

The referee transformed [GA's original shapefile](https://www.arcgis.com/home/item.html?id=7b6fb4c4b44849cfaffcb4805513532e) from its declared WGS84 / UTM zone **45S**. Point 1280 agrees with the service position to within 1 mm. The **46S** projection in this analysis is for local area calculations. Using the contact-centred projection, the referee measured 133.914 m to the L1 edge and 33.932% overlap of the supplied FE0196 polygon with L1. The referee reproduced the native AUV counts on both sides and found no basis for a final survey quality decision.

The referee also found that projecting L1's 523 parts introduced overlapping slivers. The WGS84 geometry is valid, but transformed straight segments can cross at seams where vertex spacing differs. The replay now validates projected geometry and unions the individually valid parts when a multipolygon becomes invalid. This removed about 129 m² of double counting. The L1 area now rounds to 358.7954 km². The FE0196 distance and overlap, all reported progress percentages and the native WGS84 pixel counts are unchanged.

### Optional local reconstruction

[boundary.py](boundary.py) checks the boundary before polygon simplification. It uses the service point, the original [S34–35 grid and cell rule](https://github.com/rpinho/mh370-s34-35-sonar-gap-2026/blob/093ae904c3a189250a29b42d75fc1102f4f400f0/s34_35_coverage/src/export_patches.py#L8-L20) and one AusSeabed zoom-13 merged image tile. It reconstructs the eligible cells in a three-by-three neighbourhood. The source rule retains cells in the original mask with less than half their tile pixel centres visible. The contact cell (row 419, column 298, zero based) has 128/169 visible pixels. Its western neighbour has 8/156. The two measurements of the nearest edge agree at 133.91 m. The merged tile and the native AUV image share survey data.

Run after the small inputs above, with Pillow installed. The script checks hashes before use.

```sh
grid=https://raw.githubusercontent.com/rpinho/mh370-s34-35-sonar-gap-2026/093ae904c3a189250a29b42d75fc1102f4f400f0/s34_35_check
tiles=https://mh370-tiles.ausseabed.gov.au/MH370_Phase2_5m_WGS84
curl -fsSL "$grid/masks_S34_35.npz" -o inputs/masks_S34_35.npz
curl -fsSL "$tiles/L13R4940C6207.png" -o inputs/L13R4940C6207.png
python -B boundary.py inputs
```
