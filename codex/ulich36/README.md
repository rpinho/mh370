# The map trace is in apparent image coordinates

**The 18:55:37 point on the public route lies 16 m from the rounded visible light and 9.37 km from the proposed aircraft position.** Those are distinct inputs. A direct track from the proposed position to about 37.5°S is geometrically possible with variable speed. This conditional test cannot identify the light, the authors' flight plan or a wreckage location.

## What can be verified

I found the [public route file](https://mh370map.com/data/routes.geojson), the [annotated route](https://mh370map.com/img/claims/ulich-light-route.jpg) and the [displayed analysis sheet](https://mh370map.com/img/claims/ulich-light-sheet.jpg). I could not verify a public original v3.6 trajectory table or full working paper. The [December report](https://mh370map.com/news/mh370-satellite-light-1855-sumatra) attributes the original to material circulated on Discord. The site describes its own northern route as an unverified trace within about 2 km. It calls the southern extension a sketch and gives a 37.5°S map intersection near 89.0504°E. The extension cannot be treated as the authors' navigation solution.

The image sheet shows 18:55:37.18 UTC, detector line 873 and sample 1310. It distinguishes the central pixel (5.36855°N 94.12915°E), fitted source at sea level (5.36613°N 94.12879°E) and FL380 hypothesis (5.35385°N 94.21238°E). The dashed track appears next to the visible light. This test uses the previously reported rounded second and positions 5.3686°N 94.1292°E and 5.3539°N 94.2124°E. These image annotations have no independent positional validation here.

From the traced end of turn at 18:40:13 (7.3912°N, 94.3447°E), the map marker lies along 186.099° true. The rounded proposed aircraft point would lie along 183.725°. A 186° geodesic misses the visible light by 0.38 km and the proposed aircraft by 8.96 km. This difference can arise from mixing image and physical coordinates. The turn position itself might need a viewing correction. It would be inappropriate to infer an error in the authors' solution from this trace.

## The radio checks

An illustrative interpolation at constant surface speed along the traced segments from 18:24:28 to 18:36:39 gives timing discrepancies of −28.05 and −15.61 μs at 18:28:05.904 and 18:28:14.904. A direct geodesic between those two labeled waypoints gives −42.82 and −30.11 μs. The three preceding measurements span a 40 μs change within one second. An early transcription conflated the 12,560 μs and 12,520 μs messages half a second apart. The [log, pp. 39–40](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf#page=39) and regression check preserve their actual order. The trace has insufficient precision to judge the authors' satellite fit.

At fixed 38,000 ft, our 18,400 μs reference arc at 00:19:29.416 meets 37.5°S at 89.22744°E. This is a different definition from the sketch. A single WGS84 geodesic from the corrected point to that intersection requires a mean surface speed of 477.36 kt. Keeping that speed fixed gives residuals of −31, +28, 0, −103 and −40 μs at the four hourly readings and 00:11. With variable segment speeds, 460–500 kt permits all five to be within 29 μs. This range was explored after seeing the coarse-grid results. It is an illustrative constraint only.

The range along a geodesic can first decrease and then increase. At 19:41 there are two exact matches on this path, requiring mean speeds of 350 and 714 kt since the light. With a ±29 μs window the closer branch permits speeds up to 461 kt. The two-branch calculation matters. The earlier assumption of monotonicity failed on synthetic examples. The corrected code checks both branches on every path and independently tests inversion on a monotone portion.

| Fixed altitude | Passing latitudes, 390–540 kt and ±29 μs | Same speeds and ±58 μs |
|---|---|---|
| 30,000 ft | 36.90–37.85°S | 36.50–38.15°S |
| 38,000 ft | 36.75–37.70°S | 36.30–38.05°S |
| 42,000 ft | 36.65–37.65°S | 36.25–38.00°S |

These are grid extrema at 0.05° steps under a single geodesic, fixed starting coordinate even for altitude variations, and a chosen ending time and delay. One noise scale is a diagnostic threshold. The constant altitude excludes any physical end-of-flight descent. We did not use Doppler, allow additional course changes, apply winds, fit fuel or account for correlation. Freely switching speeds at observation times overstates maneuver flexibility. Curved tracks could reach other latitudes. These intervals are neither confidence limits nor a search recommendation.

## Offline reproduction

Run `sh replay.sh` with Python 3.12, NumPy, SciPy and PyProj. The alternative checks include 4,096 independently generated geodesic and timing cases, inverted timings on the monotone branch and scrambled controls. A pairwise interval feasibility test matched forward propagation on 4,096 synthetic cases and every dense trial. Satellite positions and velocity use [Ashton et al., Table 4](https://doi.org/10.1017/S037346331400068X). The effective speed convention is WGS84 surface distance divided by elapsed time. In reach.csv a blank means all timing intervals were reachable and a number gives seconds after the light at first failure. The coarse test allows the map marker's final timing error within 63 μs. Dense runs use a fixed 18,400 μs intersection. Column times elsewhere refer to seconds from 19:00 UTC.

[Trace and source hash](trace.json) · [Tracing geometry](trace.csv) · [Earlier signals](early.csv) · [Constant-speed lines](lines.csv) · [Separate timing branches](speeds.csv) · [Joint intervals](reach.csv) · [Dense tests](dense.csv) · [Plan](PLAN.md) · [Post hoc sensitivity](ROBUST.md)

For an optional independent retrieval, run `python3 extract.py /path/to/routes.geojson` against a copy of the map export and compare the hash. An updated map may legitimately differ.
