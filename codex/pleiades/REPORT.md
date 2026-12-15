# Pléiades observations of 23 March 2014

**All 70 published locations are accounted for.** Twelve were graded probably human-made, including nine in the northeastern scene. Four of those nine are within 252 m of one another. None has been identified as MH370 debris. A location here describes a surface observation about 15 days after the disappearance.

![The four observation windows and the northeastern concentration](scenes.png)

## Data and times

[Geoscience Australia, Minchin et al., Record 2017/13](https://d28rz98at9flks.cloudfront.net/111041/Rec2017_013.pdf), printed pp. 6–9 and 12–19, gives observed WGS84 positions and qualitative grades. The PDF page counter is one higher than printed page numbers. [The GA catalogue](https://ecat.ga.gov.au/geonetwork/srv/api/records/96f5e354-8ed8-4ffe-a947-3a6c786a6d65) identifies the original source as French military intelligence and CNES.

[CSIRO, Griffin and Oke, Part III, §2.1, p. 3](https://www.atsb.gov.au/sites/default/files/media/5773371/mh370_csiro-ocean-drift-iiil.pdf#page=9) gives **approximately 04:00 UTC on 23 March 2014** for the four scenes. The timestamp column uses this common proxy. No separate times accurate to minutes or seconds were established. GA p. 8 mentions a separate HTML metadata file for each JPEG2000 image. Those files are absent from the public report and the [GA record](https://doi.org/10.11636/Record.2017.013) distributes a PDF. The March 2017 receipt date concerns the reanalysis. The 2014 date is the observation. Use timing sensitivity runs around 04:00, such as ±1 hour, as assumptions.

| Scene | Direction | GA table, printed pp. | 1 | 2 | 3 | 4 | 5 | Total |
|---|---|---|---:|---:|---:|---:|---:|---:|
| PHR1 | SW | [1, 13–14](https://d28rz98at9flks.cloudfront.net/111041/Rec2017_013.pdf#page=14) | 1 | 3 | 4 | 2 | 1 | 11 |
| PHR2 | SE | [2, 15](https://d28rz98at9flks.cloudfront.net/111041/Rec2017_013.pdf#page=16) | 1 | 4 | 1 | 6 | 0 | 12 |
| PHR3 | NW | [3, 16–17](https://d28rz98at9flks.cloudfront.net/111041/Rec2017_013.pdf#page=17) | 0 | 3 | 5 | 1 | 2 | 11 |
| PHR4 | NE | [4, 18–19](https://d28rz98at9flks.cloudfront.net/111041/Rec2017_013.pdf#page=19) | 0 | 2 | 7 | 18 | 9 | 36 |
| Total | | | **2** | **12** | **17** | **27** | **12** | **70** |

Grades 1 and 2 indicate probable and possible natural origin. Grade 3 is uncertain. Grades 4 and 5 indicate possible and probable human origin. These are visual judgments. [Raw table transcription](minchin.csv) preserves the coordinates and flags as printed. [Analysis table](objects.csv) gives corrected axes, point IDs, grades, source pages, polygon metrics and nominal time.

## Discrepancies

- **PHR2 point 12.** Table 2 prints 91.29775 in the latitude column and −35.275048 in the longitude column. Latitude cannot exceed 90°. Swapping the axes puts the point 38 m from its plotted star when the star is withheld from the fit to Figure 6. This is the only coordinate correction.
- **Counts.** Figure 2 on p. 10 labels PHR1 and PHR4 with 12 and 37 objects. The itemized rows and p. 12 count 11 and 36. The latter counts also agree with GA’s p. 24 conclusion. CSIRO p. 3 and [ATSB, p. 119](https://libraryonline.erau.edu/online-full-text/ntsb/miscellaneous-reports/Operational-Search-for-MH370-3-October-2017.pdf#page=128) describe 28 grade 4 objects. The 70 rows contain **27**. No synthetic row or reclassification was added.
- **Scale.** At 35°S the quoted 0.000004° sampling step corresponds to roughly 0.36 m by 0.44 m. The nominal 0.5 m spatial resolution and decimal coordinate precision provide no independent fix accuracy. Polygon area per pixel is inconsistent in some entries, particularly PHR2 point 11, with 199 pixels and 112 m². GA p. 8 warns that an outline can encompass a cluster. Avoid inferring individual part dimensions from area.
- **Confirmation.** Only PHR2 points 11 and 12 carry the French detection flag, with grades 2 and 4. The two readings share imagery. No grade 5 point has a French flag. This cannot determine what a second reader would have found under the same search protocol.

## Estimated observation windows

I used the crosshair centers on the four embedded browse images in [Figures 5–8](https://d28rz98at9flks.cloudfront.net/111041/Rec2017_013.pdf#page=14) as controls. A linear fit per axis maps pixel columns to longitude and rows to latitude. I digitized the visible outer corners, omitting 12 PHR4 marker centers obscured or crowded by labels. Marker 19 is the visible lower mark of the 18/19 pair. All 70 corrected locations lie inside the four resulting polygons.

| Scene | Figure, printed p. | Controls | Estimated km² | RMS, m | Largest held-out residual, m | Largest corner shift with affine fit, m |
|---|---|---:|---:|---:|---:|---:|
| PHR1 | 5, 13 | 11 | 457 | 17.6 | 34.5 | 43.3 |
| PHR2 | 6, 14 | 12 | 437 | 16.2 | 37.7 | 16.2 |
| PHR3 | 7, 16 | 11 | 413 | 8.8 | 21.2 | 2.2 |
| PHR4 | 8, 17 | 24 | 421 | 17.0 | 35.9 | 18.6 |

These residuals test consistency with the printed map. Absolute scene geolocation, edge cropping, cloud masking and the area actually searchable for debris remain unknown. The inferred quadrilaterals total about **1,728 km²**, against about 2,000 km² using the report’s rounded 25 × 20 km size per scene. Test both geometries. A 500 m outward buffer yields about 1,900 km². A 500 m inward margin excludes PHR3 point 1 and PHR4 point 1, both below grade 4. This margin is a sensitivity choice.

[Corner coordinates](footprints.csv) · [Estimated polygons](footprints.geojson) · [Control residuals](controls.csv) · [Edge checks](extent_checks.csv)

## Controls for later analyses

1. **Avoid multiplying evidence from neighboring points.** On p. 9 GA specifically allows proximity to similar objects to affect the grade. PHR4 points 2–5 span 251.3 m, and points 3–5 span 67.1 m. A test that randomly assigns grades to locations could mistake this grading rule for a physical effect. At a 500 m link distance, the 12 grade 5 entries form nine connected groups. At 2 km they form six. [Alternative weights](blocks.csv) give equal total weight to each connected group within a grade threshold and linking radius. They do not establish independence.
2. **Compare within the same observation windows.** Include grades 1–3 and random points restricted to the four windows. Report sensitivity to leaving out PHR4 or just points 2–5. A missing detection elsewhere has little meaning without a cloud, wave-glint and detectability mask. GA pp. 6–9 discuss glint and the lack of matched reference scenes.
3. **Seek independent ground truth.** The strongest upgrade would be the original four metadata files and valid-pixel masks, plus comparable same-sensor ocean scenes and an independent blinded interpretation. The published descriptions alone cannot distinguish ordinary marine debris and natural sea features from aircraft material.

## Reproduction

With Python 3.12, NumPy, SciPy, pyproj, Shapely 2.1+, Matplotlib and PyMuPDF installed, run `python build.py`, `python frames.py`, `python checks.py` and `python plot.py`. [Verification log](verification.log) records the checks. To repeat the source check, download the [original GA PDF](https://d28rz98at9flks.cloudfront.net/111041/Rec2017_013.pdf) as `GA.pdf`, then run `python verify.py`. The script validates the SHA-256 and compares all 70 records to embedded table text. The numeric data are adapted from Commonwealth of Australia (Geoscience Australia) 2017, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The archive excludes CNES imagery. The visualization plots only numbers.
