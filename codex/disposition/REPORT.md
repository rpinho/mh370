# What happened to the 41 Level 2 sonar contacts?

12 December 2026 · Independent audit of Geoscience Australia and ATSB records

**No contact in this set has been verified as aircraft wreckage.** Thirteen of the 41 Level 2 rows lack a recorded reacquisition in the public map layer. Eight of those also lie well clear of any secondary investigation symbol in the 2017 report. That narrows a records question. It establishes neither how many contacts remain open in the investigators’ files nor how many have since been scanned by Ocean Infinity.

## How the records fit together

The [ATSB operational report, pp. 90–91](https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf#page=99) counts 618 Level 3, 41 Level 2 and two Level 1 contacts. The ATSB says the 82 investigated contacts were eliminated as related to MH370. The report does not say those 82 included every Level 2 point. [ATSB’s classification guide](https://www.atsb.gov.au/publications/educational-fact-sheet/2022/aviation/mh370-sonar-contacts) describes Level 2 as low probability. The Fugro contractor says repeated desk reviews covered the data, including the final Equator AUV phase ([Appendix D, pp. 24–25](https://libraryonline.erau.edu/online-full-text/ntsb/miscellaneous-reports/Operational-Search-for-MH370-3-October-2017.pdf#page=235)). Repeated review of existing data and collecting a second image are different events.

I cross-checked all 43 records from [GA’s Phase 2 layer](https://www.arcgis.com/home/item.html?id=53b12c81b3024726936859b84fa6692a) against [GA’s illustrated examples](https://www.arcgis.com/home/item.html?id=f9312a20add442558463677cd1e021ad). Eight examples match by full contact ID. The other four are Level 3 controls. The map positions are indicative. [GA’s FAQ](https://www.ga.gov.au/scientific-topics/marine-and-coastal/showcase/mh370-data-release/faqs) points to a larger contacts database at NCI. I could not verify the full database or an exhaustive later disposition ledger. The results below apply to these public layers.

| Level 2 follow-up field | Rows | What can be inferred |
|---|---:|---|
| ROV only | 11 | Eight geological, one oil drum, one cable and shipwreck 4 |
| AUV and ROV | 2 | Shipwrecks 2 and 3 |
| AUV only | 15 | Secondary investigation indicated. No final physical identity inferred from the codes |
| Blank or literal null | 13 | No follow-up marker in the public layer |
| **Total** | **41** | **28 have follow-up codes** |

Both Level 1 rows have AUV codes. GA’s illustrated examples and the ATSB identify these as shipwreck 1 and rock. The Level 2 AUV-only entries are consistent with the ATSB’s aggregate elimination of investigated contacts. I would not count them as open leads. The codes 2R and 3R alone cannot establish a specific final identity. Phoenix’s [Appendix E, pp. 10–13](https://libraryonline.erau.edu/online-full-text/ntsb/miscellaneous-reports/Operational-Search-for-MH370-3-October-2017.pdf#page=284) mentions nine primary IDs including one A-suffix match. Some mentions describe transit or operational trouble. The identifications above derive from GA. The [row audit](audit.csv) includes exact PDF page matches and a separate A/B suffix check.

## Checking the thirteen records without a follow-up code

I registered the native 1,208 × 1,049 JPEG in [Figure 66](https://libraryonline.erau.edu/online-full-text/ntsb/miscellaneous-reports/Operational-Search-for-MH370-3-October-2017.pdf#page=100) using the labeled graticule. I measured each point’s distance to the nearest blue or green pixel in an investigation symbol. The legend distinguishes blue AUV/towfish and green ROV markers from purple original contacts. One pixel represents roughly 1.1 km in this region. Symbols have broad footprints and can overlap. Distances below are to symbol ink, **not** physical distances to a vehicle.

All 30 entries with a follow-up code landed within one pixel of an investigation color, including overlapping markers of different types. Eight blank entries were more than five pixels away and within one pixel of an ordinary purple mark. The five-pixel allowance is an exploratory rendering tolerance. Using one, five and ten pixels yields 10, 8 and 7 blank entries respectively outside the tolerance. The same eight clear the five-pixel test with the color thresholds tightened and relaxed by 10 RGB units. This checks internal consistency across two presentations of the original survey. The map is not an independent sonar survey.

| No follow-up code | Nearest investigation ink, px | Reason to retain or qualify the records question |
|---|---:|---|
| FD0177 | 58.23 | GA points to a second contact 370 m away |
| FD0301 | 33.50 | Check associated Contact_D_RMU_0047 and later survey logs |
| FE0194 | 25.27 | Late AUV acquisition, with clustered returns and shadows |
| FE0115 | 24.10 | Nearby outcrop offers a geological explanation |
| FD0309 | 23.68 | Bright return near smaller marks and a ridge |
| FE0196 | 17.82 | Distortion close to the track centerline, without clear bathymetric relief |
| FD0311 | 11.59 | Bright angular return on gentler terrain |
| FE0086 | 6.43 | Bright cluster among rocky terrain, threshold-sensitive |
| HH0023 | 4.57 | Near both the sonar centerline and a plotted investigation symbol |
| FD0006 | 2.80 | Small return near a symbol, FD0029 is 10.38 km away |
| FD0078 | 0.60 | ROV icon overlaps. Shipwreck 4 is 7.39 km away |
| HH0024 | 0.38 | FE0130/HH0022 AUV contact is only 0.70 km away |
| FD0146 | 0.14 | Shipwreck 4 is only 0.44 km away |

Distances to nearby named points use WGS84. An overlapping symbol cannot establish that two distinct contacts were investigated together.

## FE0194 and FE0196

The two positions are **8.96 km apart**. There is no basis here for treating them as one debris field. FE0194 has the more informative cluster description. FE0196’s reported morphology changes with the imaging mode and has no clear elevation signature. Its sonar footprint should not be interpreted as an aircraft dimension.

| Contact | Position | Original line and ping | Distance from 2022 center |
|---|---|---|---:|
| FE0194, Contact_E_REP_0316 | 34.68157°S 92.77102°E | 8282_tM165_001, 9 Jan 2017, 115900 | 155.11 NM |
| FE0196, Contact_E_REP_0323 | 34.76050°S 92.79154°E | 8377_M167_004, 12 Jan 2017, 87831 | 157.04 NM |

The acoustic filenames anchor the dates because the source TIME field mixes date formats. [Phoenix’s ROV operations ended 2 December 2016](https://libraryonline.erau.edu/online-full-text/ntsb/miscellaneous-reports/Operational-Search-for-MH370-3-October-2017.pdf#page=287), before either detection. The [last Equator AUV operations ended 17 January 2017](https://libraryonline.erau.edu/online-full-text/ntsb/miscellaneous-reports/Operational-Search-for-MH370-3-October-2017.pdf#page=86). Overlapping imagery and subsequent analysis remain possible.

## Subsequent searches and reviews

- [Geoscience Australia’s report](https://www.atsb.gov.au/sites/default/files/2024-02/mh370-data-review-2022-final-report-v2.pdf#page=5) is dated 8 March **2022**, despite the 2024 hosting path. The requested circle was 40 NM around 33.177°S 95.3°E. Only GP-038 of the 43 falls inside at 39.74 NM, previously identified as geology. The review covered about 4,900 km² and did not include Ocean Infinity data. The 11 additional contacts on p. 7 are a separate set. The [ATSB review page](https://www.atsb.gov.au/mh370-data-review) and [2024 anniversary statement](https://www.atsb.gov.au/news/2024/atsb-acknowledges-10th-anniversary-mh370-disappearance) supply no second named-contact clearance of FE0194 or FE0196.
- [Iannello’s independent review](https://mh370.radiantphysics.com/2023/) concerns 45 GO Phoenix reports, including a question about GP-046. Its list cannot be transferred to Fugro Equator contacts. It explains why isolated possible objects received lower priority than a main debris field. [Iannello’s 2026 reconstruction](https://mh370.radiantphysics.com/2026/01/01/the-search-for-mh370-continues-into-2026/) describes the 2024 proposed area and uncertainties in ship-based coverage estimates.
- [Malaysia’s 2018 report, p. 21](https://www.mot.gov.my/en/MH370%20Investigation%20Report/01-Report/MH370SafetyInvestigationReport.pdf#page=67), [2025–26 family update](https://www.mot.gov.my/en/Kenyataan%20Media/Year%202026/MH370%20Search%20Operation%202025-2026%20-%20Update%20to%20Families.pdf) and [Ocean Infinity’s March statement](https://oceaninfinity.com/news/conclusion-of-the-search-for-malaysian-airlines-flight-mh370/) report aggregate results. I found no swath-level disposition of either FE contact in them. [The search resumed on 6 December 2026](https://apnews.com/article/1ba20b82f0414e09cc45005ec6c8473d).

## Which records would settle the question?

The [track crosswalk](tracks.csv) uses [CAPTION’s historical ship tracks](https://www.mh370-caption.net/index.php/2025-armada-78-06-paths/) and a [December ship-track snapshot](https://mh370map.com/api/live) ending 12 December 2026 at 23:00 UTC. Below are nearest ship-segment distances in km, restricting mean segment speed to less than 8 km/h as an exploratory filter. Slow movement can reflect waiting, weather or ship handling. Neither ship movement nor a broad regional boundary establishes an AUV pass.

| Contact | 2018 Seabed Constructor | Feb–early Mar 2025 Armada | Mar–Apr 2025 Armada | Dec 2025–Jan 2026 Armada | 6–12 Dec 2026 Armada |
|---|---:|---:|---:|---:|---:|
| FE0194 | 6.87 | 5.11 | 92.44 | 94.13 | 16.58 |
| FE0196 | 11.52 | 5.68 | 85.03 | 87.61 | 23.05 |
| FD0301 | 10.51 | 54.07 | 3.74 | 48.81 | 101.48 |
| FE0086 | 13.09 | 52.93 | 87.06 | 117.87 | 14.61 |

For FE0194 and FE0196, the highest-value missing records are the original contact reports, accepted AUV sonar footprints, exclusions for shadows or poor quality, and any disposition log for missions around **29 January 2018**, **26 February 2025** and **6 December 2026**. On 26 February the slow segments nearest the contacts began at 07:00 and 05:00 UTC, respectively. For FD0301 the 22 March 2025 track is especially relevant. For FE0086 check 29 January 2018 and 6 December 2026. If no independent coverage exists, a different look angle with co-registered high-frequency imagery would help distinguish relief, rocky scatter and acquisition artifacts. A missing code alone is insufficient reason to send a vessel.

## Reproduction

Run `python audit.py` then `python tracks.py` here using Python 3.12, PyMuPDF, Pillow, NumPy, SciPy, pyproj and Shapely. [Source URLs and SHA-256 hashes](sources.csv) identify the PDF files, map layers and tracks. The archived CAPTION JS data are read as JSON from the same directory or the adjacent seabed folder. The live endpoint changes over time. Use the saved `ais-snapshot.json` for exact December replay. [Checks](checks.log) include the sensitivity counts. The scripts measure straight segments in point-centered azimuthal equidistant coordinates, using one-hour steps in the historical files and steps up to an hour in December. The 50 km/h columns include ordinary transit. Map-layer positions are from Commonwealth of Australia (Geoscience Australia), 2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), transformed and annotated here. The operational map and third-party data retain their own terms.

The portable archive includes analysis code, derived tables and GA map layers. Run `python replay.py --fetch` in its extracted directory to download missing static inputs, verify hashes, and compare both tables without overwriting the originals. The rolling December ship feed is excluded from the archive. Its derived distances are retained in tracks.csv and skipped in replay unless the original local snapshot is available. The complete local replay passed for both 43-row tables.
