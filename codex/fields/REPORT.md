# MH370 sonar fields between 33°S and 36°S

**FE0086 is the best additional request for an original sonar line. FD0078 deserves a records check, with little support from displayed imagery. No aircraft wreckage has been identified.** These conclusions concern the value of obtaining records. They cannot rank crash probabilities or establish what a survey crew failed to detect.

The [Geoscience Australia Phase 2 contact layer](https://services1.arcgis.com/wfNKYeHsOyaFyPw3/arcgis/rest/services/MH370_Phase_2_contacts/FeatureServer/0) has 43 features, 12 in this latitude band. The [ATSB operational report, pages 90–91](https://www.atsb.gov.au/sites/default/files/investigation-reports/operational-search-for-mh370_final_3oct2017.pdf#page=99) reports 41 level 2 and two level 1 contacts, plus 618 lower-priority contacts. Investigators excluded 82 contacts after further imaging. The smaller public layer cannot resolve which individual investigations occurred. A blank reacquisition field is inconclusive.

![All 12 contacts at original platform type](analysis/atlas.png)

## What the controls changed

**FE0086, 35.117771°S 92.310107°E.** The archived description places an unusual cluster near rocky outcrop. The [Phase 1 bathymetry](https://pid.geoscience.gov.au/dataset/ga/122551) gives 4.9 m of relief across 16 grid centers within 300 m, the flattest such sample among the 12. At 1 km the range reaches 122 m. The nominal two-burst arc is 12.33 nautical miles away on the inward side. No second displayed AUV or Dong Hai Jiu look is visible within 1 km. The points below are image patches. One rock or a mosaic edge can produce several.

- In the predeclared neighborhood comparison, six dark patches land within 100 m, against a maximum of four in eight comparison windows. Reducing the threshold from 3 to 2.5 noise units reverses that ranking. Bright patches and bright/dark pairs fail to distinguish the center.
- In a subsequent whole-block analysis with a shared noise estimate, five dark patches remain at 3, 4 and 5 units. On a 210 m lattice of 100 m circles, 6 of 97 other centers with at most 10 m local relief match or exceed five at 3 units. None does so at 4 or 5. On all terrain, 68 of 483 controls do so at 4 units.
- Sliding centers every 30 m and excluding the inner 500 m yields 261, 15 and zero matches respectively among 4,416 overlapping low-relief windows. Those are descriptive counts after selection. They do not measure statistical significance. At a looser 25 m relief ceiling, nine windows match at 5 units.
- The strongest nearby 4-unit control, 750 m east and 420 m south, has six peaks. All six lie within 11 m of the strongest fitted tonal transition. At FE0086 two of five lie within 15 m. The other three are 33–105 m away. Two other control windows also have three peaks off the fitted line. A straight edge test cannot exclude irregular seams, relief or outcrop. The raw line, opposite look and final review are decisive.

![Flat-terrain challenge](analysis/flat.png)

**FD0078, 35.555046°S 92.249590°E.** The ledger mentions several smaller contacts within 300 m. Deep Tow displays values over the circle. AUV has 311 of 11,236 pixel centers with positive values there, just 2.77%, confined to the northwest edge. The nearest is 258 m away. Dong Hai Jiu shows zeros throughout, an ambiguous value, and GoPhoenix is out of bounds. No independent repeat image of the center is available in these products.

The strongest dark residual within 100 m is a single pixel 7.3 m southwest of center. Its standardized contrast falls from 4.18 to 1.93 under 5 m Gaussian smoothing. Five of eight comparison circles show a stronger unsmoothed maximum. Over 300 m all eight have more individual 4-unit peaks. At the primary 3-unit threshold, there is no two-pixel patch of either sign inside 250 m. One dark patch appears at 298 m southwest, outside the AUV sliver. At 2.5 units there are seven dark patches within 300 m. Resolution, changed look angle or merging survey lines may erase genuine small returns.

The public row has no reacquisition code. The ROV symbol near this position in [ATSB Figure 66](https://www.atsb.gov.au/sites/default/files/investigation-reports/operational-search-for-mh370_final_3oct2017.pdf#page=100) cannot be assigned to FD0078. The chart is too coarse to separate a nearby ROV follow-up at wreck 4, 7.39 km away, from a second possible revisit. The intervening FD0146 record is 7.36 km away. A broad drift match cannot distinguish these records. Request the investigation and position logs before considering another survey.

![FD0078, nearby controls and sparse AUV overlap](analysis/fd0078.png)

## Other contacts and conflicts

| Contact | What changes the interpretation |
|---|---|
| FE0194 | A recorded 2017 AUV observation falls in a fully decoded 1 km circle with no positive display across all four products. The point lies 1.05 km inside one reconstructed 2018 outline and 2.20 km outside another. This is a clear data-reconciliation issue. |
| FE0196 | AUV display covers the inner 100 m and 80% of the 250 m circle. The reported feature was near the sonar nadir. No 3-unit compact patches in the inner circle. |
| FD0146 and FE0152 | The only pair within 2 km in the band, separated by 437 m. The former mentions the latter shipwreck. Proximity does not identify the same object. [Official higher-resolution image of wreck 4](https://mh370-storymap.ausseabed.gov.au/SHIPWRECK4_SSS.PNG). |
| FD0301 | Five dark patches inside 100 m versus at most one in seven matched controls. A prominent spot is roughly 30 m from center. The ledger references Contact_D_RMU_0047, absent from the public layer. The location lies 34.62 NM outward from the nominal arc and inside both approximate 2025–26 footprints. |
| FD0289 and FE0116 | Deep Tow and AUV have zero and one 15 m dark-patch coincidences respectively in 100 m at the 3-unit threshold. FE0116 has 15 m of relief within 300 m. Neither survives a field-level repeatability check. Both have reacquisition codes. |
| FS0056, FE0150 and GP-038 | Geological examples. FS0056 has three cross-platform matches at 15 m, more than either preceding contact. FE0150 beats all eight controls for paired bright/dark patches at both radii and at three thresholds. The known shipwreck fails to beat all controls at 100 m. The screen demonstrably lacks specificity. |

[Side-by-side controls](analysis/controls.png) · [Geographic comparisons](analysis/geometry.csv) · [Display support](analysis/support.csv) · [Counts](analysis/results.csv) · [Cross-platform repeatability](analysis/repeats.csv)

## Beyond the archived centers

I also swept nine non-overlapping Deep Tow blocks around these records, totaling about **258.5 km² of positive display**. The actual footprint eligible for a 300 m neighborhood, clear of edges, larger patches and archive centers, was smaller. At 4 units, 1,422 of 63,148 overlapping test windows had six or more compact dark patches. Dense scatter occurs frequently in the searched images.

Of 26 exploratory maxima and isolation checks selected from the Deep Tow scan, 12 had adequate AUV center coverage and three had adequate Dong Hai Jiu coverage, with one overlap. The [paired imagery](analysis/validation.png) shows several visually persuasive false leads.

- At 35.6763443°S, 92.2994706°E, 3.45 km from FE0116, six patches inside 100 m persist at 4 and 5 units. Three to six are in the surrounding ring of eight times the area. Four AUV patches are present at 4 units, with one, two and three unique matches within 15, 30 and 50 m respectively. Phase 1 shows **183 m of relief within 300 m** and 16° median slope. Both views show a nearby ridge. Natural scatter provides a strong explanation.
- At 35.0607277°S, 92.4673673°E, an even stronger repeat has five matches at 15 m and 14 at 30 m. Relief within 300 m is 244 m and median slope 27°. The imagery is consistent with rough terrain. Reproducible texture by itself has little identifying power.
- The strongest 5-unit concentration near FD0078, 24 patches in 100 m at 35.5618002°S 92.3185953°E, follows a broad band. At the validation threshold the AUV shows zero qualifying dark patches. No unlisted cluster justifies a new search operation.

[All displayed checks](analysis/montage.png) · [Search denominators](analysis/search.csv) · [Local maxima](analysis/sweep.csv) · [Second views](analysis/validation.csv) · [Terrain](analysis/terrain.csv)

## Records worth obtaining

| Priority | File and ping | Decisive comparison |
|---|---|---|
| FE0086 | `01095_13A_SSS_20150711_102721_Equator_Spero_GA4426_P_HAIN_compressed.xtf`, 40294 | Retrieve Contact_E_REP_0187 with original port/starboard strip, towfish positions, high-frequency repeat or opposite look, and final disposition. Check whether the three off-line peaks persist and cast independent shadows. |
| FE0194 | `8282_tM165_001_SSL_20170109_111438_Eq_HuginES7_GA4426_P_compressed.xtf`, 115900 | Reconcile mission 165 imagery, accepted coverage, 2018 swaths and the blank visualization. |
| FD0078 | `00017_14A_SSS_20141023_115645_Discovery_Dragon_GA4428_P_USBL_compressed.xtf`, 60481 | Request Contact_D_MED_0052, nearby picks within 300 m, ROV and AUV dive or exclusion logs, plus the disposition of each pick. |
| FD0301 | `02492_13A_SSS_20151114_054151_Discovery_Intrepid_GA4428_P_USBL_compressed.xtf`, 17465 | Link the `_0046` and `_0047` reports and the later accepted swath logs. |

## Method and reproduction

Run `cd analysis`, then `python3 -B replay.py` after unzipping. Python needs NumPy, SciPy, Matplotlib, pyproj and Shapely 2.1. Default replay uses the included lossless decoded blocks, TIFF header prefixes, terrain windows and geographic table. It recomputes imagery statistics, plots and terrain scores and checks numerical tables. `--test` runs numerical checks only. `--archive` re-reads about 368 MB via HTTP ranges and verifies native tile bytes. `--maps` fetches historical masks and recomputes geography. Online sources may change. To rebuild terrain from the original GeoTIFF, run `python3 fetch.py` from records, then regenerate the three NPZ crops with terrain.py and regional.py in analysis after moving their saved copies aside.

- The [GA Phase 2 release](https://www.ga.gov.au/news/news-archive/the-data-behind-the-search-for-mh370-phase-two-data-released) and [5 m visualization archive](https://files.ausseabed.gov.au/survey/MH370-Phase2-SOnarImagery-Backscatter-5m-2018.zip) are mosaics. Native TIFF blocks passed unique offset markers, byte counts, trailer and zlib checks. The containing pixel uses WGS84 area registration. Local meters use ellipsoidal spacing at the crop center. Zero, DHJ code 256 and undecoded secondary tiles are excluded from positive support. A value of −1 in support.csv indicates an undecoded secondary cell. All primary contact crops were decoded. Survey date and look direction cannot be assigned to each mosaic cell.
- [Initial design](analysis/PLAN.md) preceded imagery inspection. Gaussian background sigma 25 m, residual centered on its median and divided by 1.4826 times median absolute deviation. Count 8-connected 2–50 cell patches by strongest pixel with at least 20 m same-sign separation. A paired bright patch has a dark neighbor within 50 m. These are display contrasts, without physical intensity calibration. No object counts or Gaussian significance follow. A window requires 95% display support. Controls are 600 and 900 m in both directions along and across heading. The zero heading at GP-038 gives cardinal controls. Nearby windows overlap, especially at 250 m radius.
- The secondary cross-platform check matches peaks one-to-one. The optional shift maximizes correlation of local texture in a 450–950 m annulus. East and west fits disagree, so the unshifted comparisons remain primary. Post-inspection analyses include single-pixel responses, shared block thresholds, terrain matching and a seam test. The latter maximizes the median 10 m brightness jump along candidate lines at 38°–63.5°, using along-line distances 110–260 m outside center. The fitted line is a diagnostic approximation.
- The local sweep counts dark 2–24 cell components at 4 and 5 units. Centers are spaced ten pixels apart, at least 500 m from archived contacts, over 300 m from unsupported edges and over 150 m from larger dark components. Rank by inner count less one eighth of the 100–300 m annular count. Keep up to 15 per block and threshold, separated by 600 m. Inspect each block maximum and also 5-unit cases with at least five inner patches, at most eight in the ring and spatial minor/major axis ratio at least 0.35. These choices are exploratory.
- Signed distances to the first-epoch model in geometry.csv are in NM, inward negative. [Logged bursts](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf#page=41) use nominal 10 km altitude, southerly 473 kt, descent 14,400 ft/min and 8.027 s spacing. Columns minus and plus vary the paired timing residual by one assumed standard deviation. Low sets 5 km altitude. All are sensitivity scenarios. Other mask distances are meters, negative inside. Approximate polygons from [MH370 Map](https://mh370map.com/data/search_areas.geojson), [independent reconstructions](https://github.com/arniXIII/mh370/tree/56af9a46c34eb6349385c6e5fbec6ea43a856124/out) and [AusSeabed](https://ausseabed.gov.au/data) are repaired with zero-width buffer. Web Feature Service outlines can include large blank areas. These are not accepted swath records.
- Source imagery and derived crops credit the Governments of Australia, Malaysia and the People's Republic of China, Geoscience Australia / AusSeabed, 2017–2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Analysis, crops, annotations and comparison tables added. The package reuses the team's north decoder and timing calculation. For research only.
