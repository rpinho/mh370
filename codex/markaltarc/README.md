# Alternative 1005 and the first nominal arc

**Timing alone allows a match. None of the ten inherited chart histories reaches the opening under the joint radio constraints, even allowing 10 km of additional travel, double timing tolerances and free chart phase.** This is conditional on the archived simulations and radio model. It does not establish the aircraft's endpoint or rule out a different history.

The [alternate component](../../markwide/src/README.md) closes only if DHJ zero counts as imagery. Under the primary convention it connects to the exterior. The calculation covers every 120 m disk center possible under the alternate convention. It concerns a display mask. Neither that convention nor any of the maps establishes accepted sonar coverage.

## Distance and later map overlap

All 1,220,191 possible cells combined lie **+45.421 to +56.850 km** from the first nominal sea-level contour. Positive means excess predicted delay. This is an outer interval over closed cell footprints, some of which may contain no valid center. The 1,202,534 guaranteed center points include one within 45.524 km and one at least 56.750 km away. The [geometric results](results.log) include all four outline comparisons, using the feature groups in [markradio15](../../markradio15/src/radio.py).

| Outline | Fraction of possible coordinate area inside | Guaranteed centers inside | Closest separation in km |
|---|---:|---:|---:|
| web18 | 94.12% | 1,137,939 | 0 |
| other18 | 0% | 0 | 22.83 |
| web25 | 0% | 0 | 2.57 |
| other25 | 0% | 0 | 2.64 |

Fractions use longitude-latitude area of the grid union. Separations use a local WGS84 azimuthal equidistant projection, segmentized at .001°. The 2018 outlines disagree substantially and may represent different extents. A 5 km map error would matter to both recent comparisons. These proxies give no proof of a surface visit, sensor deployment, data quality or accepted coverage.

## Travel and the radio test

Even at 14 km altitude, delay directly above any possible center exceeds 18,578 and 18,577 μs for the two bursts. Applying each individual and weighted joint constraint for both calibrations gives [necessary horizontal displacements](timing.log) of at least **30.207 km** nominal or **24.551 km** at doubled tolerance for at least one burst. These are lower limits on the larger of two horizontal distances. The estimate allows independent directions and heights at the two epochs. At 350 m/s these distances alone take at least 86 or 70 seconds respectively.

To check whether that travel could occur, [timing.py](timing.py) uses the archived charts, interval controls and coarse frequency gate in [masks.py](../../markradio15/src/masks.py). The frequency gate alone keeps 3,601 interpolation intervals in either satellite treatment. Of those, 157 intersect the ±60 s window, all in cases 4 and 10. The independent delay bound uses each interval's maximum chart height plus 1 m and maximum horizontal radius with 1% and 15 m padding. It also allows 120 m of position uncertainty and the inherited allowance for transporting the endpoint. With these generous radii even the lowest required continuation is 19.029 km nominal and 13.404 km at doubled tolerance. Both clock windows give the same minima. [Per-case floors](limits.csv) include results for each calibration alone. These are necessary bounds after the inherited coarse frequency screen. Only the 2 and 10 km continuation tests are used for rejection. A floor above the cap does not identify a viable longer path.

As a diagnostic after the main screen, [example.py](example.py) selected the guaranteed witness with the least first-burst delay and tested every integer degree and second offset in the near-clock window with 2-second secants and no reflection or extra travel. Cases 1, 2, 7, 8 and 9 give timing-only matches. At 92.4070625° E, 35.8235625° S, case 1 at 1135.69184 s and 266° rotation places both bursts about 44.8 km from the endpoint. Its worst normalized timing residual is 0.281 or less. The first-minus-second frequency difference before startup and noise is −4.87 or −4.80 Hz, well below the required 132 Hz. The same conflict occurs at each [illustrative timing optimum](example.log). This shows why proximity to an arc, even with timing tolerance, cannot settle the joint test.

## Bound construction and replay

[Protocol](PLAN.md) committed at 7848128 before measurement. [assess.py](assess.py) builds WGS84 Earth-centered coordinates and both satellite positions independently. For the 18,400 μs contour it solves the cosine equation by latitude. Over −39° to −33° the eastern branch increases monotonically in longitude. At fixed longitude the meridional distance derivative toward the satellite is negative because the Earth parallel radius increases northward, the satellite's projected radius exceeds it, and the satellite lies north. The west branch and latitudes outside the sampled interval are much farther away than any retained upper bound. Maximum half-step path along the contour is bounded by half the sum of the longitude and latitude increments at 96,000 and 112,000 m per degree respectively, plus 2 cm. Subtract that allowance from nearest sampled chord distance for a lower bound. The WGS84 surface distance to the same node plus 2 cm is an upper bound. Signed distance is 1-Lipschitz. Expand by a half-diagonal using the same scale bounds, first in groups of 16 columns and then at single cells for every possible extreme.

For a direct delay lower bound, start from the least sea-level delay in the cell union. The upward line-of-sight projection decreases with height. Use its maximum at sea level for the vertical correction. Allow variation in that projection along any displacement up to 60 km by bounding rotation of the local normal by distance over 6,300 km and sight-line rotation by total move over 35,000 km. The complementary horizontal projection times 1.003 bounds horizontal slant reduction at altitude. All retained test distances fit these limits. Interpolation, startup bounds and the frequency gate are inherited from [the earlier model](../../markradio15/src/README.md).

Run `sh replay.sh` with the two sibling source trees and the local scientific Python interpreter. A clean local clone of cc4973c reproduced all six output hashes and checked all inputs. [Geometry controls](controls.log) include 4,096 contour injections, off-arc placements, inside/outside map checks and 16,384 timing comparisons. [Displacement checks](check2.log) include 16,384 valid samples and timing negatives shifted by 1,000 μs. They verify the calculations within the chosen model. Private use only.
