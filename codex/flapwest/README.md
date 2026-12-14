# Western Australian shoreline criterion

Private measurement, Dec 13 2026. No trajectories or aircraft claims.

## Which observation?

ATSB's [First Principles Review, PDF p18](https://www.atsb.gov.au/sites/default/files/media/5772107/ae2014054_final-first-principles-report.pdf#page=18) considered the lack of any identified MH370 wreckage along Australian shores at the time of that review. The March–April 2014 surface search was a separate observation.

[CSIRO Part I](https://www.atsb.gov.au/sites/default/files/media/5772119/mh370_ocean_driftv29.pdf#page=22), EP167888, 8 December 2016, §3.2 pp16–18, used a deliberately broad monthly proxy. The map header in Figure 3.2.1 specifies **110–200°E and 35–20°S**. Respect the original ocean domain when transferring this label to global tracks. An unrestricted rectangle would include areas well beyond WA. The analysis treated movement along the coast and stranding alike. Within each of 48 one-third degree release bands from 42°S to 26°S, the denominator was all trajectories started in the band. Stationary beached items kept contributing after beaching. Moving items could leave. The displayed months were August 2014 through May 2016. A cumulative first entry metric gives a different quantity. Sampling date within each month is not specified here.

[Figure 3.3.3a](https://www.atsb.gov.au/sites/default/files/media/5772119/mh370_ocean_driftv29.pdf#page=28) gives the clearest late-2014 comparison. The non-flaperon map used 1.2% downwind and the same WA bounds, centered on **14 November 2014 ±50 days** (25 September 2014 through 3 January 2015). The map title alone does not resolve whether the reduction used time-mean occupancy, any visit, or another aggregation. Preserve that uncertainty. The narrative on print p13 describes a concentration along the Perth–Shark Bay coast by December, with seasonal winds moving many items offshore again by March 2015. The authors inferred that sources near 33–35, 36–37 or 39–42°S would be less consistent with the WA observation. Those bands are approximate, model-dependent and share boundaries with adjacent preferred bands. They did not estimate the probability that a missing item would be reported given arrival. They explicitly flagged low observer density, assumed awareness and reporting, and dependence of WA and African outcomes. Avoid treating individual trajectories, months and alternative destinations as independent detection trials.

[CSIRO Part II](https://www.atsb.gov.au/csiro-mh370-drift-reports), EP172633, 13 April 2017, Figure 3.2 p14 has the same WA box and beached persistence for flaperon variants, through June 2016. Its p15 high-windage sensitivity used 3% downwind for items such as cushions and discussed possible loss to waterlogging. No 10, 50 or 100 km threshold is stated in these destination criteria.

Part I figures checked from the linked original via web and against a byte-pinned mirror of EP167888, ../raw/part1e.pdf. Direct ATSB requests timed out in the shell. The mirror's printed title, authors, report number, date, figure location, axes and captions match the ATSB rendering, without byte-identity assurance. Part II checked in ../raw/original2.pdf from the archived original PDF drift2.pdf. View PDF pages 24 and 28 in Part I, 20–21 in Part II. No inference about debris found after those reports.

## Reusable geometric sensitivity tests

Run `sh build.sh` in this folder first. The Python API broadcasts finite arrays limited to 110–124 E, −36 to −18 latitude inclusive. west.distance_km(lon,lat,mode='mainland') returns unsigned WGS84 shoreline kilometres, even inland. west.within(lon,lat,radius_km=50,mode='mainland') returns an inclusive threshold mask. Modes are 'mainland', 'islands' and 'all'. For floating objects use

```python
sea = ~west.on_land(lon,lat,mode='all')
near = sea & west.within(lon,lat,50,mode='mainland')
```

An independent beaching rule would be needed for land crossings, sparse fixes or stationary objects. This mask includes water on both sides of peninsulas and inside estuaries. Distances are straight-line proximity and ignore navigability, currents, exposure, accessible beaches and observer effort.

The [GSHHG 2.3.7 full-resolution Level 1](https://github.com/GenericMappingTools/gshhg-gmt/releases/tag/2.3.7) release supplies coastlines. See source.txt and LICENSE.txt. Complete mainland ring plus other selected Level 1 rings intersecting 105–131 E and 41–12 S, excluding small rings crossing north of 11 S. The geographic padding exceeds 100 km. No lakes, clipping edges or inter-ring joins enter nearest distances. Level 1 includes small islands and estuarine features. Features below mapping resolution and changes since acquisition remain uncertain. Classification of a feature as connected mainland or island follows source topology. Scope is the padded domain, including opposite shorelines where present. Only ring segments inside each reporting rectangle enter shore-length totals.

A C++ bounding-box tree finds closest points on WGS84 Earth-centered chords for the source vertices. The chosen closest point is projected to sea level and the ellipsoidal geodesic computed. The threshold shortcut near 10/50/100 km refines the chord test near the decision boundary. The geometry is an approximation to a polyline. Numerical checks do not represent real shoreline uncertainty. Land uses the planar source rings separately. The coordinate convention for strict tests directly on a boundary can therefore differ by small rounding or interpolation distances.

## Results and falsifiers

In the larger box, 7,472 km of mainland and 2,934 km of other shorelines, with 1,254 island rings crossing or inside the box. Approximate water area in square km follows.

|Radius|Mainland|Either|Additional from islands|
|---:|---:|---:|---:|
|10|46,804|74,440|27,635|
|50|195,790|250,363|54,573|
|100|373,987|444,475|70,488|

area.csv reports the smaller latitude subset as well. Equal angular cell centers weighted by exact ellipsoid cell area at 48, 96 and 192 samples per degree. The last two estimates for the larger box differ by at most 0.14% for the either-shore totals. This convergence test leaves geographic source error unconstrained. Within 20–35°S and 110–124°E only, 65,719 of 846,741 water km² are within 10 km of either shoreline. Geographic opportunity is very different from a debris probability.

verify.py checks seven known controls, invalid input, 100,000 land/union tests, 900,000 threshold decisions and 18,432 injections within 11 m of thresholds. A second implementation uses per-query azimuthal equidistant projections on 157,238 segments for 28 sites. A third samples geodesic segments every ≤50 m and checks 8,192 random points per class. A preliminary 16-candidate spherical nearest-neighbor reference missed the true ellipsoidal nearest feature by as much as 1,844 m for distant sites. We replaced that reference with a full 1.2% spherical neighborhood and exact geodesic checks. Maximum residual now 11.88 m or less, inside the 25 m sampling ceiling. Failure of checks, incorrect land treatment, or an undocumented eastward extension of the WA rectangle would invalidate direct comparisons.

Pinning and replay use the sibling raw/ and local/ and ../../env. Python 3.12.13, pyshp 3.1.14 in ../local, NumPy 2.5.5, SciPy 1.18.1, pyproj 3.8.0, Shapely 2.2.0. Run `sh replay.sh` from a fresh sibling clone. It re-extracts the source data, rebuilds the tree and repeats all geometric measurements and tests. fetch.py is an optional retrieval aid, separate from replay. benchmark.py measures one million points per mode. First run took 0.14–0.18 s for a 50 km mask and 0.92–1.20 s for unsigned distance, after warmup. Peak RSS with all three trees was 226 MiB. The library retains one index per mode for process lifetime.
