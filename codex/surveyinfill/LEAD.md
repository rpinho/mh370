# Coverage near 93.20250324 E, 34.56129070 S

Private, 13 December 2026 UTC. **The 2018 maps favor the covered side of a boundary. No source examined establishes valid high-resolution sonar at this exact coordinate.** The closest subsequent ship activity was in February 2025, before the signed contract.

[Malaysia's Update 10, p. 2](https://web.archive.org/web/20210411182714id_/http://www.mh370.gov.my/en/mh370-underwater-search-2018?download=132:3-april-2018-english-version) describes the shaded completed portions of Site 1. [Update 18, p. 2](https://web.archive.org/web/20190920215828id_/http://mh370.gov.my/en/mh370-underwater-search-2018?download=150:29-may-2018-english-version) records completion of Site 1 by 27 May. Both are public archive copies of Government of Malaysia reports marked for official use. Keep these copies local.

I decoded both embedded Site 1 images and fit eight graticule crosses in each, excluding the obscured central cross. UTM 46S had the lowest leave-one-cross-out error of four fits. [Results](results/rawmap.txt) use zero-based pixels, x right and y down.

| Panel | km/px | Held-out RMS, km | Target pixel | Nearest non-fill at RGB tolerance 45 | Nearest strong blue at B−R>60 |
|---|---:|---:|---|---:|---:|
| April | 0.93 | 0.69 | 253.91, 327.37 | 0.93 km | 4.67 km |
| May | 1.26 | 0.65 | 191.91, 239.21 | 1.26 km | 4.56 km |

Both land on fill color within one pixel of dark edge ink. A one-pixel erosion removes both. At tolerance 20 the May pixel fails. Jittering graticule centers by up to one pixel per axis leaves 2,907 and 3,651 of 4,096 samples on fill. These sensitivities are not coverage probabilities. Ink can divide two filled areas too.

[Frederik Lilani’s traced polygons](https://github.com/lilani-dk/mh370-open-search-map/tree/ce76ce314641f8e6443112d59dfd003943b5605e) put the site 2.00 km inside the shaded outline and 3.12 km inside the indicative Site 1 plan. The [CAPTION legend](https://www.mh370-caption.net/index.php/armada-tracking/) defines the 2018 area between its red and orange outlines. The first pass used the outer outline alone, 40.85 km inside. Correcting for the earlier survey envelope places the site just 1.013 km inside the 2018 band. See [audit](results/audit.txt). The trace and this registration use the same two panels.

## Site-specific evidence after 2018

The [December 2024 announcement](https://www.thestar.com.my/news/nation/2024/12/20/breaking-cabinet-agrees-in-principle-to-resume-mh370-search-with-ocean-infinity) was an agreement in principle. No December 2024 track here. Two [CAPTION proposal bands](https://www.mh370-caption.net/index.php/2025-armada-78-06-paths/) are approximate presentation tracings, 73.46 and 43.82 km from the point. They cannot exclude February 2025 work. [Malaysia's March 2026 update](https://www.mot.gov.my/en/Kenyataan%20Media/Year%202026/MH370%20Search%20Operation%202025-2026%20-%20Update%20to%20Families.pdf?pubDate=20261206) distinguishes pre-contract activity from 7,571 km² surveyed during 25–28 March 2025 and 31 December 2025–23 January 2026. Its dates differ from CAPTION's file labels. [AP](https://apnews.com/article/1ba20b82f0414e09cc45005ec6c8473d) reports a new resumption on 6 December 2026.

WGS84 distances in km to [CAPTION archive](https://github.com/trise5631/trise5631.github.io/tree/7526b134208b6ef508f2b0b88752ab18f898e104) ship reports and interpolated segments. Dates UTC. Slow columns use numeric reported speed ≤3 knots or segment-average displacement ≤3 knots.

| Vessel window | Report | Direct segment | Slow report | Slow segment |
|---|---:|---:|---:|---:|
| Seabed Constructor 2018 | 6.44 Feb 22 | 5.38 Jan 30 | 6.44 | 6.44 |
| Armada 78-06 Feb–Mar 2025 | 5.15 Feb 24 | 1.19 | 10.53 | 9.07 |
| Armada 78-06 Mar–Apr 2025 | 70.75 Mar 28 | 70.34 | 85.00 | 82.94 |
| Armada 86-05 Dec 2025–Jan 2026 | 71.60 Jan 6 | 71.60 | 72.20 | 71.60 |
| Armada 86-05 Nov–Dec 2026 through Dec 13 20:30 UTC | 25.47 Dec 6 | 25.46 | 56.89 | 55.08 |

[Motion](results/motion.txt) on 24 February 2025 21–22 UTC. Sailing directly requires 10.082 knots. A two-leg path through the point requires 10.184, and one clearing it by 3.53 km takes 10.642. These geometric witnesses omit turn constraints. Global Fishing Watch event e78485a13f50aa2024412e681a80ba16 at 07:59–09:59 UTC lies 11.62 km away. [Iannello interpreted regional activity](https://mh370.radiantphysics.com/2025/03/04/new-mh370-search-continues/) as possible infill from ship tracks. He lacked robot tracks.

The [Lilani slow-track buffer](results/layers.txt) misses the site by 6.82 km. Its 2.5 km widening was chosen against a post-contract total yet includes February 2025. The area match cannot validate its shape. The newer 2026 product has five events from Dec 7–9 only.

For adjacent ship positions A,B bracketing time h hours, a vessel at P capped at 20 kt obeys d(A,Q)+d(B,Q) ≤ 37.04h + 2d(P,Q) by the triangle inequality. Assuming accurate samples and cap, it stayed at least 52.46, 53.38 and 16.48 km away in the last three regular JS windows. This says nothing about the robot’s distance.

The decisive records would be quality-controlled 2018 Site 1 northern leg sonar swaths or holiday masks, then February 23–28, 2025 AUV navigation, swath and data-quality masks. No such quality mask found here. No aircraft evidence, outside contact or publication.
