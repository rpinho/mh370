# A separate search for clustered sonar returns near the seventh arc

**No field reached the preset follow-up threshold.** One apparent match between two instruments looked promising until the images showed regularly spaced stripes crossing a mosaic edge. Seven of the eleven primary fields lacked a usable second view at center. This test cannot clear the area of wreckage. It also missed a known shipwreck in the control set.

The most actionable historical check is outside this sample. For the [CSIRO drift study's approximate reference area](https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf#page=122), the old Deep Tow display ends 5.55 km from the rounded coordinate, yet a later search ship passed within roughly 2.34 km. The key evidence is Ocean Infinity's **23 January 2018 AUV mission log, accepted swaths, and quality exclusions** around 35.6°S, 92.8°E.

![Independent sonar sample](flat_search/coverage.png)

## What was tested

The [CSIRO reports](https://www.atsb.gov.au/csiro-mh370-drift-reports) motivate the broad latitude range. This analysis tests one subset from 35°S to 36°S. I recorded the [screen and exclusion rules](flat_search/PLAN.md) before inspecting these native sonar and terrain samples. The [local hash record](flat_search/lock.txt) is provided for reproducibility. There was no external preregistration. The earlier FE0086 result informed the design and is excluded from the new sample.

| Filter | Remaining |
|---|---:|
| Candidate Deep Tow tiles in the chosen 26 rows | 700 |
| Tiles decoded and checked | 659 |
| Positions on an approximately 40 m grid | 1,582,259 |
| Complete positive Deep Tow display within 300 m | 1,561,591 |
| Adequate [Phase 1 bathymetry](https://pid.geoscience.gov.au/dataset/ga/122551) | 1,548,556 |
| At most 10 m relief inside 300 m | 65,356 |
| At least five compact dark peaks within 100 m | 135 |
| At least three peaks over 30 m from a fitted edge | 83 |
| Fields after 300 m spatial suppression | 11 |
| Adequate AUV display within 100 m | 4 |
| At least three one-to-one matches within 15 m | 1 |
| Passing the corrected orientation challenge | **0** |

The decoded footprints total 4,495 km², of which 4,464 km² have positive display. Eligible center positions represent only **about 109 km²** when each is weighted by its lattice cell. This is an approximate sampling area. Disks overlap heavily. Neither this nor the larger footprint measures accepted sonar coverage. [All tile choices](flat_search/coverage.csv) and [per-block attrition](flat_search/stats.csv) include blocks with zero results.

The nearest prior tile center was 6.55 km from a new Deep Tow center. The closest catalogued contact was 8.13 km away. The 41 unavailable tiles fell outside the decoded byte intervals in rows 102, 114 and 131. Analysis used 218 MB of additional range requests and reused prior archive ranges. No entire archive download was needed.

## How the strongest apparent match failed

![Deep Tow stripes and an AUV boundary at the top candidate](flat_search/strongest.png)

At **35.08846°S, 92.77114°E**, the model arc lies only 1.69 NM away. The two products give twelve accepted Deep Tow peaks and four AUV peaks. Three pairs align within 15 m and four within 30 m without any fitted position shift. Rotating the AUV pattern around the fixed center gives a match at least as strong in 28 of 3,600 orientations, including the original. Multiplying that fraction by all eleven primary fields gives **0.0856**, above the 0.05 threshold.

The images show why even a low orientation fraction could mislead. Deep Tow has a series of parallel stripes with dominant spacing about 20 m. A post-screen Fourier check places 72% of its 12–120 m spatial power inside one 20° sector. The AUV peaks sit on a sharp boundary. All four lie within 30 m of a locally fitted tonal step. The original detector fit only one straight edge using pixels outside the center. It could not capture several stripes or the intersection of partial swaths. A shared return from a physical object is unsubstantiated.

The [other ten primary fields](flat_search/atlas5.png) yielded only one further 15 m match in total. No positive Dong Hai Jiu display appeared within 1 km of any primary field. This visual absence cannot prove missing survey coverage. At the lower four-unit threshold, 33 distinct fields survived, nine with an adequate second display. Only the same striped location produced three matches. Its corrected orientation fraction increased to 0.5225. The lower threshold is a sensitivity check, with no separate opportunity to promote a location.

[Primary data](flat_search/challenge5.csv) · [Sensitivity cases](flat_search/challenge4.csv) · [Sensitivity images](flat_search/atlas4.png) · [Secondary coverage](flat_search/secondary.csv) · [Artifact checks](flat_search/artifacts.csv)

## A single-platform example worth retaining for a future archive query

![Deep Tow only at field 6](flat_search/field6.png)

Field 6 at **35.61921°S, 92.42734°E** is a useful test of how one uneven feature can fragment into several detected peaks. It lies 13.83 NM outward from the nominal arc. The count stays at five when the threshold rises from five to six units. The image shows a branching feature. Relief increases from 9.2 m inside 300 m to 37.8 m inside 500 m and 84.6 m inside 750 m. Shifting the terrain aperture by up to 60 m on each axis yields 6.7–18.9 m of local relief. No other platform provides a positive display within 1 km. On these data a natural feature is plausible and individual objects cannot be separated confidently. If historical strips become available, look for persistent separated shadows from another track angle at this location. No field operation is warranted by this test.

## What the controls show

![Reference contacts](flat_search/controls.png)

No reference contact passed all primary gates. The original FE0086 flat patch has four dark peaks at five units and five at four units, with three off the fitted edge in both cases. This differs from the earlier whole-block analysis because the noise scale depends on the image extent. [Known shipwreck 4](https://mh370-storymap.ausseabed.gov.au/SHIPWRECK4_SSS.PNG), FE0152, fails both the relief criterion and the peak count. Rock field FS0056 and geological FE0150 both meet the primary peak and edge criteria before the relief test rejects them. This is evidence of low specificity and uncertain sensitivity. The screen measures texture on a visual product, without reconstructing calibrated acoustic strength.

[Controls](flat_search/controls.csv) · [Terrain perturbations](flat_search/stress.csv) · [Historical boundaries around the eleven fields](flat_search/masks.csv)

## Separate check at the rounded CSIRO coordinate

The earlier 35.6°S, 92.8°E estimate lies **25.22 NM outward** of this timing model, beyond the 15 NM selection band. Its decimal rounding alone spans kilometers. It was excluded from detector counts and investigated separately with native [GA Phase 2 displays](https://doi.org/10.4225/25/5b0cd3b139def).

- The nearest positive Deep Tow pixel is 5,554 m away. The AUV and Dong Hai Jiu products have no positive display within at least 6.5 km. GoPhoenix is outside its raster bounds here.
- [MH370 Map](https://mh370map.com/data/search_areas.geojson) puts the point 5.46 km outside its ATSB footprint but 4.92 km inside its reconstructed 2018 Site 1 outline. The simplified outline is no assurance that the whole area was scanned.
- [CAPTION vessel tracks](https://www.mh370-caption.net/index.php/armada-tracking/) place a line between Seabed Constructor's 01:00 and 02:00 UTC fixes on 23 January 2018 within 2.34 km. The 14:00 and 15:00 UTC positions repeat 2.54 km away. The repeated coordinate cannot establish a stationary vessel or an AUV deployment. Obtain operating logs, swath polygons and any gap list before classifying the area.

[Decoded center checks](flat_search/csiro.csv) · [Historical estimates](flat_search/historical.csv)

## Reproduction and limits

After extraction, run `cd flat_search` and `python3 -B replay.py` with NumPy, SciPy, pyproj, Shapely 2.1 and Matplotlib. Use `--test` for numerical and hash checks only. Default offline replay recalculates all candidate-bearing blocks, controls, suppression, cross-platform tests, orientation scores and retrospective challenges from the included native blocks. It checks the stored full-sample denominators. Add `--figures` to redraw the maps and atlases.

Use `python3 -B replay.py --full` to fetch approximately 410 MB of [public GA imagery ranges](https://files.ausseabed.gov.au/survey/MH370-Phase2-SOnarImagery-Backscatter-5m-2018.zip) and rerun the 659-block analysis including blocks with no qualifying peaks. The larger byte count includes reused ranges from the original analysis. TIFF directory prefixes and compressed source hashes are bundled. Decoding verifies uncompressed alignment from at least eight unique TIFF length markers, then tile length, trailer and zlib checksum. To refresh historical records separately run `python3 -B records.py`. This uses [pinned CAPTION files](https://github.com/trise5631/trise5631.github.io/tree/3e88c149b2a5e3a6bc64f89bc598e380b1e4585f) and a mutable map whose digest is checked before recomputing tables. To rebuild local terrain crops from the 150 m Web Mercator source, run `python3 fetch.py` from records and then `python3 -B terrain.py` from flat_search after the full imagery download.

The population is a convenience sample of available tiles with nominal tile centers within 15 NM of the first-epoch paired timing curve. The curve uses the [recorded terminal bursts](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf#page=41) under a hypothetical 10 km altitude, 473 kt southerly track and 14,400 ft/min mean descent over 8.027 s. That track was never observed. All distance columns labeled NM use nautical miles. Negative values are toward the satellite ground point.

Each unit is 1.4826 times the median absolute deviation of the Gaussian high-pass residual, measured on each tile or control crop. The detector retains 2–50-cell dark components and suppresses peaks within 20 m of a stronger peak. The second platform is a different product with unknown acquisition dependencies. The orientation check conditions on the Deep Tow selection, using AUV rotations and one-to-one minimum-distance matches. Its exchangeability assumption is unreliable for directional terrain and seams. The correction covers the eleven selected primary tests. It cannot correct all earlier exploratory choices or justify impact probabilities. Positive displays and no-data masks cannot replace original lines, accepted survey polygons or review logs.

Source imagery and derived crops credit the Governments of Australia, Malaysia and the People's Republic of China, Geoscience Australia / AusSeabed, 2017–2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Crops, comparisons, analysis and annotations added. Historical map estimates credit MH370 Map and [Frederik Lilani](https://github.com/lilani-dk/mh370-open-search-map). Research only.
