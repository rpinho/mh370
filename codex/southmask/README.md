# Southern timing arc and public sonar

Private research, 13 December 2026. No wreckage identified.

**Every one of the 26 sampled points on this southern arc has visible Deep Tow survey imagery.** A second check retrieved 27 original tiles from the public 5 m visualization product. Each 101 × 101 pixel cutout centered on a sample had real image variation and zero blank pixels. No large unmapped gap emerges here at the resolution of the public overview. This does not establish inspection quality or exclude wreckage.

## Conditional geometry

The parent [geodesic test](../ulich36/README.md) considers a possible source of light near Sumatra. No flight identity is assumed here. I solved for longitude at 37.55°–37.80°S every 0.01° on the WGS84 18,400 μs curve at 00:19:29.416 UTC and an assumed ellipsoid height of 11,582.4 m. These sites run from 89.143350°E to 88.715612°E. They mark possible transmission positions. The aircraft may have continued moving. This survey test cannot establish that any particular trajectory was feasible.

| Nominal positions | Public imagery | Deep Tow | AUV | Deep Tow vector |
|---|---:|---:|---:|---:|
| 37.55°–37.80°S, n = 26 | 26 | 26 | 10 | 26 |
| 36°–39°S every 0.05°, n = 61 | 61 | 51 | 27 | 51 |

Six samples are common to both sets. In both sets the union of four public overviews covers all tested 25 m and 50 m lattice points within each 1 km disk. The broader controls show that coverage at these sites is unexceptional. A ray-crossing test on the original Deep Tow polygons agrees at all 87 positions with Shapely after its buffer(0) repair. These representations share source data. Extents for Dong Hai Jiu or GoPhoenix include all 26 core positions despite neither showing a positive overview return at those positions.

A further check examined the roughly 40 m Deep Tow **pixel centers** within 30 km of any nominal core point. There were 1,567 blank locations in three eight-connected groups. The nearest was 10.64 km away. AUV display pixels covered all 1,567 positions. This defeats an apparent gap from looking at Deep Tow alone. The lattices differ, so a visible AUV pixel at a Deep Tow cell center cannot guarantee anything about the rest of that cell. Overview resampling can also hide smaller omissions.

## Sensitivity to motion and height

Replacing 38,000 ft with sea level moves the computed longitude 15.69–15.95 km west along these fixed latitudes. A −63 μs change at 38,000 ft moves it 20.36–20.70 km west. Together they move it 36.22–36.83 km west. These fixed-latitude distances exceed the shortest perpendicular displacement of the arc.

I tested each of four heights (0, 2, 6 and 11.5824 km), three timing offsets (0, ±63 μs) and 46 illustrative displacements (stationary, then 5, 10, 20, 30 and 50 km along eight compass directions and 186° true). Altitude and motion were varied separately on purpose. Some combinations, such as flying 50 km after reaching sea level, are physically inconsistent. No statistical weights, descent model, drift correction or maximum travel distance are implied.

Of 14,352 core combinations, 14,222 have public imagery. The 130 absences all occur at −63 μs and 50 km displacement, northwest at any height or north at sea level. All 26 core samples retain imagery at every tested displacement with nominal height and timing. In the broader comparison 33,263 of 33,672 have imagery. These are dependent stress cases. The conditional counts cannot be interpreted as search probabilities.

## What the records establish

The nearest of 43 [catalogue](../contacts/catalog.csv) entries to any nominal core position is FD0151 at 9.785 km from the 37.56°S sample. It lists block 17A, Discovery Dragon, 24 December 2014, ping 202836. Proximity adds evidence of local survey activity only. The reconstructed 2018 and 2025–26 Ocean Infinity polygons do not intersect the sampled core cases. The 2018 model excludes earlier search areas by design, so this cannot establish an absence of subsequent activity.

**Next test** — Compare accepted line navigation and sonar footprints, vehicle altitude, along-track overlap, shadows, discarded lines, reacquisitions and analyst disposition records against these positions. In particular, verify the three Deep Tow blanks against original AUV files. A resolution or shadow problem could survive the display test. No outside request was sent.

## Replay

Run `sh replay.sh /path/to/outputs/mh370` with Python 3.12+, NumPy, SciPy, PyProj and Shapely 2. The sibling data in siblings.txt, 40 m masks and 5 m native cutouts are pinned. The run checks 4,096 random bit, polygon and geodesic cases including scrambled positions, plus 4,096 independent polygon cases with holes. It verifies output hashes. The motion file contains negligible floating point roundoff at the zero reference.

To reconstruct sources use a disposable copy of sibling north with the GeoTIFF prefixes produced by sibling seabed/replay.py. Run `python3 pack.py /path/to/copy` and `python3 native.py /path/to/copy` here. The first tests 4,096 random positions per product against unpacked overviews. The second retrieves twelve 5 MB ranges of the public archive, aligns each recovered stream via at least eight distinct compressed tile identifiers, verifies tile lengths, footer repetitions and zlib checksums, then saves just the native windows. Prefix and byte-range hashes are recorded in raw_hashes.txt and ranges.txt. Positive intensities other than 256 signify visible imagery. Deep Tow declares zero as no-data. Other mosaics can be ambiguous at zero.

[Centers](centres.csv) · [Native checks](checks.csv) · [Stress counts](summary.csv) · [Absent stress points](missing.csv) · [Shift sizes](motion.csv) · [Blank clusters](edges.csv)

Source: Governments of Australia, Malaysia and the People's Republic of China, 2018. [MH370 Phase 2 imagery](https://doi.org/10.4225/25/5b0cd3b139def), Geoscience Australia / [AusSeabed](https://warehouse.ausseabed.gov.au/geoserver/ausseabed/ows?service=WFS&request=GetCapabilities), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived masks, image cutouts and analysis here. Additional [coverage reconstructions](https://github.com/arniXIII/mh370/tree/56af9a46c34eb6349385c6e5fbec6ea43a856124) and [survey context](../seabed/REPORT.md).
