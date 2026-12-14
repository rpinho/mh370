# Why the 2018 outlines diverge at alternative component 1005

Private, retrospective, offline. All results concern one alternate DHJ mask, which treats zero as an image pixel in that layer. The component connects to the exterior under the primary convention. No navigational, search acceptance or aircraft inference. Retain the original source restrictions.

**The conflict comes from the outlines themselves. Both are labeled 2018. Malaysia already showed much of this vicinity as surveyed by 28 January.** No separate time cutoff is needed to explain the mismatch. For broad reported activity, use the dated progress maps and preserve edge uncertainty. For the timing example on the northeastern edge the actual survey status is unresolved.

## Exact reconstruction

The source labels come from [markradio15](../../markradio15/src/radio.py). [markaltarc](../../markaltarc/src/README.md) supplied the test definition. I matched vector features by metadata and used the same 1,220,191 possible grid cells (755.61 km²) and 1,202,534 guaranteed centers. Possible cells form an outer bound. The angular fraction weights projected longitude-latitude grid cells equally. EPSG 6933 supplies the equal-area sensitivity. Distances use WGS84 azimuthal equidistant projection centered near the component, with boundary nodes at most .001° apart.

| Source | Possible angular area inside | Equal-area fraction | Guaranteed centers inside | Separation km |
|---|---:|---:|---:|---:|
| web18, site boxes | 94.1174% | 94.2263% | 1,137,939 | 0 |
| other18, residual-map envelope | 0% | 0% | 0 | 22.828 |
| CAPTION outer red line alone | 0% | 0% | 0 | 21.191 |
| CAPTION band before simplification | 0% | 0% | 0 | 22.809 |
| Lilani's progress shading trace | 99.6794% | 99.6791% | 1,199,581 | 0 |

* **web18** uses the five [MH370 Map](https://mh370map.com/data/search_areas.geojson) site polygons derived from the [24 April 2018 Malaysian update](https://web.archive.org/web/20201109021509id_/http://mh370.gov.my/en/mh370-underwater-search-2018?download=139:24-april-2018-english-version), Diagram 1. Site 1 already exactly matches the [Frederik Lilani source](https://github.com/lilani-dk/mh370-open-search-map/tree/ce76ce314641f8e6443112d59dfd003943b5605e). Simplifying each site at .002° reproduces all five polygons. Other tolerances also work. The sites are indicative boxes.
* **other18** is the 2018 layer in the local [arniXIII reconstruction](https://github.com/arniXIII/mh370/tree/56af9a46c34eb6349385c6e5fbec6ea43a856124). The [previous analysis](../../control_coverage/verified/REPORT.md) already connected it to [CAPTION areas3.js](https://github.com/trise5631/trise5631.github.io/blob/7526b134208b6ef508f2b0b88752ab18f898e104/areas3.js). I recovered the entire feature exactly. Subtract the ATSB polygon from the OI2018 polygon after zero-distance buffer repairs, simplify at .01° preserving topology, then round coordinates to .001°. The result matches all 99 coordinates geometrically with zero symmetric difference. This transformation is an empirical reconstruction. The precise original processing history and any cutoff in the red outline are undocumented in the local payload. The geometry misses 1005 even before subtraction or simplification. Its southern edge stops at 35.646° S while the nearest latitude of 1005 is 35.76135° S.
* **Progress** uses the covered features in [Lilani's progress layer](../../surveyinfill/src/data/oi-2018-coverage-traced.geojson). Site 1 combines 1 April and 27 May panels. This adds 41.89 km² of possible-cell area beyond the site outline, while 0.29 km² inside the site lies outside that progress trace. Progress, site boxes and third-party outer boundaries represent different things.

See [geometry](geometry.csv), [pairwise differences](comparisons.csv), [simplification checks](lineage.csv) and [reference points](sentinels.csv). The simplification sweep was exploratory. One matching tolerance does not prove unique ancestry.

## Dated originals

These are direct readings of original embedded Diagram 2 JPEGs in archived Malaysian updates. Dates refer to work through the day shown. The fractions count pale-green pixels sampled at possible cell centers, including mixed edges. Map edges, legends, linework, and the lighter out-of-box tone affect those fractions. They need not increase with date. Update 8 explicitly identifies some shaded survey areas outside the indicative site.

| Update | Through | Positive | Inside site only | Chart pixels touched | Max held cross error km |
|---|---|---:|---:|---:|---:|
| 1, additional check | Jan 28 | 87.32% | 91.55% | 944 | 0.77 |
| 2 | Feb 4 | 92.31% | 97.12% | 1,032 | 1.57 |
| 5 | Feb 25 | 88.27% | 93.76% | 1,122 | 0.98 |
| 7 | Mar 11 | 91.17% | 94.15% | 1,286 | 0.84 |
| 8 | Mar 18 | 91.38% | 95.05% | 906 | 0.49 |
| 10 | Apr 1 | 93.58% | 96.34% | 986 | 1.16 |
| 18 | May 27 | 90.07% | 95.43% | 564 | 1.03 |

[Update 1](https://web.archive.org/web/20180222131011id_/https://oceaninfinity.com/wp-content/uploads/MH370-Search-Weekly-Report-1.pdf), p. 2 records the first AUV launch on January 22 and reports 4,500 km² covered by January 28. Update 4 repeats Update 2's exact JPEG. [Update 10](https://web.archive.org/web/20210411182714id_/http://www.mh370.gov.my/en/mh370-underwater-search-2018?download=132:3-april-2018-english-version) and [Update 18](https://web.archive.org/web/20190920215828id_/http://mh370.gov.my/en/mh370-underwater-search-2018?download=150:29-may-2018-english-version), p. 2 describe the shaded progress and Site 1 completion. [Early report URLs](../../markshipdays/src/reports.tsv). The pale-green survey strips are much coarser than a 120 m disk. These panels share material with each other and with the trace.

[Chart measurements](charts.csv) use separate UTM 46S horizontal and vertical scales fitted to 6–8 crosses from [prior early](../../markearlymaps/src/maps.py) and [late](../../surveyinfill/src/rawmap.py) registrations. For Update 1 I located the same crosses using a local intensity contrast. Primary RGB distance ≤30 from (170,208,195), center and ≥5 of 9 neighbors including self. Varying to 15 or 50 and refitting full affine gives a 69.59–97.69% span including primaries across the six planned panels. A common [3 km displacement](shifts.csv) in 16 directions retains at least 61.51% across those panels. At 6 km the lowest is 34.76%. The additional Update 1 minima are 61.59% and 35.59%. These are sensitivity tests, without an error distribution.

**The timing example needs separate treatment.** At 92.4070625° E, 35.8235625° S the point is 468 m outside the site and 240 m inside the traced progress boundary. It falls on no primary green pixel in any of seven maps, with nearest green center 0.68–1.78 km away. Only two relaxed affine readings are positive. This is roughly the scale of one or two chart pixels and the fit uncertainty. The [point test](example.csv) was added after measuring the area. No resolution of sensor activity at that point is justified.

## Operator and surface records

The [GEBCO 2019 operator graphic](https://www.gebco.net/sites/default/files/documents/gebco_sym19_hesling_oceaninfnty.pdf), p. 12, places 100% of possible centers on operator color under the frozen ETOPO1 calibration and 99.997% under GMT. The [earlier placement](../../markoperator/src/README.md) relies on terrain texture. Only 133–134 distinct graphic pixels are involved and the nearest registration check is about 79 graphic pixels away. [Tighter color thresholds](operator.csv) retain 90.68–92.85%. A common displacement over 16 directions on every twentieth center retains at least 90.84% at 3 km or 64.42% at 6 km across both calibrations. The [shift baseline](operator_shift.csv) agrees with full sampling within 0.001 fraction. In an exploratory [comparison annulus](annulus.csv) at 30–80 km from 92.25° E, 36° S on a 500 m grid, at least 3 km inside progress shading and outside other18, 88–94% have operator color, versus 9% at least 3 km outside progress. Shared mapping sources remain possible. No raw operator sonar is present.

Six of 3,182 [CAPTION reports](ship.csv) lie in the possible-cell union. Four fall on January 22, one February 18 and one March 13. Three have a numeric reported speed from zero through three knots. These are public surface-track samples, possibly interpolated or repeated upstream. I added no interpolation. They establish no vehicle location, survey width, pass acceptance or acoustic quality. If actual coverage matters, obtain Site 1 AUV navigation and quality masks beginning with the January 22–28 campaign week.

## Reproducibility

Protocol [PLAN.md](PLAN.md) at c0646dd preceded measurement. Counts are descriptive over dependent cells and pixels. Additional analyses are identified above. [Controls](controls.log) exercise coordinate, polygon subtraction, color, pixel inversion, graticule perturbation and permutation, plus 36 retrospective primary real-map sentinel checks. Run from this directory with the archived files in place.

```sh
PYTHON=$(cd ../../markoperator/src/.reg/bin && pwd)/python sh clone.sh
```

Python 3.12.13, NumPy 2.5.5, Shapely 2.2.0, SciPy 1.18.1, pyproj 3.8.0, PyMuPDF 1.26.7, Pillow 13.0.0 and OpenCV 5.1.0. The fresh clone links the listed archived inputs read-only in use. Source hashes and outputs are checked before requiring a clean Git status. No network calls. Credits include Government of Malaysia, Ocean Infinity, MH370-CAPTION.net, arniXIII and Frederik Lilani (CC BY 4.0 for traced layers). Keep local, including the official-use reports.
