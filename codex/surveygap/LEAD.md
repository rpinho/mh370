# C7 is a mapped equipment gap. The map supplies its cause.

Private, 13 Dec 2026 UTC. No claim about aircraft location or subsequent infill.

The supplied C7 coordinate falls **149 m inside** a bounded zero-valued area on the public 5 m Go Phoenix image. The nearest other three public Phase 2 layers show no nonzero, non-sentinel samples across that component. Its center is within 38 m of C7. The quantitative result survives independent decoding, alternate connectivity, brightness thresholds and half-cell registration perturbations.

[Geoscience Australia's 2022 review, Figure 3, page 9](https://www.atsb.gov.au/sites/default/files/2024-02/mh370-data-review-2022-final-report-v2.pdf#page=9) marks this feature as an **equipment-failure holiday**, a gap recognized in the later review of earlier sonar. We have no basis to infer why that equipment failed, or whether any later mission filled the gap. The strongest information beyond the 5 m layer is this attribution. Coordinates supplied by request may derive from the very same data.

The 2022 review identified an aggregate 1.57 km² of additional holidays. These selected chart marks cannot be used to reconstruct that total. The [5 m product](https://researchdata.edu.au/the-search-flight-images-visualisation/3436437) is a reprojected visualization mosaic. Zero is not a declared NoData code in Go Phoenix. Some individual samples could be valid dark data. Bounded geometry paired with the review label makes prolonged equipment gaps a stronger explanation than ordinary isolated black pixels.

## What the two representations measure

| Measurement | C7 mark, index 5 | Nearby mark, index 4 |
|---|---:|---:|
| Go Phoenix four-connected zero cells | 5,187 | 5,238 |
| Grid area, hectares | 13.06 | 13.19 |
| Along principal axes, approximate m | 419 × 339 | 428 × 333 |
| Native centroid longitude | 94.8550934 | 94.8486212 |
| Native centroid latitude | −33.4149970 | −33.4097863 |
| Map centroid to native centroid | 13 m | 51 m |
| Thresholded map ink area, hectares | 26.23 | 21.46 |

The C7 mark covers 99.9% of the zero island at the selected registration but only 50% of the ink overlays that island. Intersection over union is 0.50, falling to 0.23–0.28 under a two-pixel cardinal shift. **Use the image grid for geometry.** Chart ink carries poor area information. In the ten selected marks, 0.766 km² of corresponding native zeros contrasts with 2.397 km² of ink. Neither equals the official actual missing-area estimate. Map drawing, projection, display-scale symbols, image compression, mosaic overlap and review criteria differ.

## Referee

The earlier independently calibrated map transform was fixed before native pairing. Its held-out frame-tick RMS was 58 m. No sonar-derived adjustment was made. Eight of ten chart centroids project directly into the corresponding zero components. The other two miss by 5 and 47 m. All ten remain within a map pixel, with centroid separations 12–81 m. Even excluding both C7 marks, six of eight unseen centroids land on a blank and all eight lie within 48 m. In 40,960 matched local displacements from 300–1,300 m, 790 hit a ≥300-cell zero component directly and 2,657 fell within 110 m. These displacements share the same data and neighborhoods and are diagnostic controls only.

The extended 2.5 km check found **two more bounded Go Phoenix blanks** of at least 300 cells without accepted 2022 map marks. Deep Tow has nonzero values over 658 of 658 and 405 of 405 of those selected cells. One layer alone would have produced two additional apparent holes. Absence of magenta does not exclude pre-existing gaps, unmarked small gaps or symbols suppressed by compression. The [regional comparison](regional.txt) excludes components touching extract borders and cannot census the entire area.

The remaining decisive test would be original high-resolution return and failure polygons, including any later overlapping quality-controlled swaths. This analysis has neither the raw sonar nor vehicle logs and does not establish the adequacy of any search.

[Centroids](centroids.csv) · [Full results](summary.txt) · [Shape tests](shapes.txt) · [Independent fill test](independent.txt) · [Scorecard](SCORECARD.md) · [Provenance and replay](LOG.md)
