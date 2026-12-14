# The published AUV edges fail the heading check

**Do not assign a survey direction to 13102 from the visible edges.** The nearest 5 km contain no AUV edges. At 10 km the three estimates are 47.3°, 49.8° and 47.2°. At 30 km they move to 95.1°, 93.8° and 94.5°. These angles describe a display that may combine many passes and processing boundaries.

At 10 km the methods agreed with just **two of eight** headings associated with HUGIN filenames in the [GA register](https://services1.arcgis.com/wfNKYeHsOyaFyPw3/arcgis/rest/services/MH370_Phase_2_contacts/FeatureServer/0). The required minimum was six. Across all five radii the best was four. Always guessing 50° would score six on these records. Thirty-two of 34 other nonzero headings are also within ten degrees of that constant guess. A catalogue dominated by one heading is a weak test for a method that predicts that direction. The visible edges failed even this comparison.

## What failed

At the 5, 10, 15, 20 and 30 km radii the HUGIN counts were 0, 2, 2, 2 and 4. For the 34 other nonzero headings the counts were 8, 12, 12, 16 and 13. Missing estimates count as misses. One zero heading was treated as uninformative, though it could mean due north. Two records lacked enough nearby edges in the largest window. We require at least 36 edge cells and agreement to ten degrees among all three methods and with the listed heading. These records can come from different vehicles and overlays. The failure concerns the proxy and gives no evidence for a coverage gap.

We average axial directions on the positive mask boundary of the 1:8 AUV overview using gradients smoothed at 80 and 240 m and the structure of the nearest 17 edge positions. Direction is modulo 180°. All three methods recovered 4,096 planted straight edges to within five degrees. Paired and independent random controls passed the preset tolerance. The first small synthetic images lacked enough interior points. Tests now cover empty edges and use a larger image. Integer arrays once failed to center, and the test retains integer coordinates. The first extraction silently omitted absent windows. We now require all 43 records and the model point at every radius.

Run `sh replay.sh` with Python 3, NumPy, SciPy, PyProj and shasum in a copy. [Results](fit.csv) · [Plan](PLAN.md) · [Mask extraction](../coverage_priority/extract.py) · [Obstruction sensitivity](../relief/README.md). Derived from Geoscience Australia, Australian, Malaysian and Chinese governments, Phase 2, 2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Private research only.
