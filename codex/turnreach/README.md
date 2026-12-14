# Can a longer turn put a blank contact within reach?

**No, under the tested assumptions.** All 50 modeled water contacts blank on the public overview remain beyond a single 3.665 kt vehicle returning to the same ship during the recorded period. Even with 76 hours of uninterrupted transit, zero inspection time and a ship allowed 50 km/h, the best of those 50 is short by at least **24.71 km**. Allowing 9 hours for other work raises the deficit to at least **85.80 km**. No inference about an actual deployment, wreckage or missed inspection follows. This is private counterexample research.

## What the maps say

I independently checked all 420 supplied coordinates against four unpacked Geoscience Australia overview masks and the reconstructed polygons. Of 420, 370 have displayed imagery, 13 are blank despite falling inside the ATSB reconstruction and 37 are blank outside it. None intersects either reconstructed Ocean Infinity search layer. Of the 37 outside, 36 also have no displayed return at all 136 supplied checks within 1 km, and 29 have neither that return nor any ATSB hits at those checks. These sparse checks come from warmturn. Only the center classifications were independently recomputed. Blank cases occur on left holds of 10–40 seconds and right holds of 70–110 seconds. These durations are scenarios from 14 selected states, with no frequency or probability interpretation.

All 420 lie south of 37.164°S. The supplied 2018 boundary ends at 35.646°S, and the southernmost reconstructed 2025–26 phase at 36.56°S. These latitude separations alone exceed 166 and 66 km, respectively. The 2025 proposal zone and vessel polylines were excluded from sonar outlines. The three phase polygons are reconstructions, not accepted swaths. The overview can omit narrow strips or conceal low quality data. Zero can be ambiguous. The layers share underlying material. None supplies accepted line navigation, discarded segments, acoustic shadows or inspection decisions. The separate [date and area audit](../oi_update/REPORT.md) documents mismatches between published totals and actual polygon dates.

## Which cases can pass?

Model assumptions follow [missionref](../missionref/README.md) for **one** hypothetical contact, with 6 hours for inspection and 3 hours for other nontransit needs. A vehicle travels both ways along shortest WGS84 surface distances at 3.665 kt over ground. The ship observes a speed ceiling everywhere and moves at ≤3 kt for the specified duration immediately before both launch and pickup. Recorded positions are assumed exact. Hidden changes of direction and speed can be instantaneous. The fastest observed half-hour displacement rate was only about 9 kt. High caps test mathematical limits.

| Lifetime | Nontransit | Ship cap | No slow requirement | 5 min | 10 min | 15 min | 30 min |
|---|---:|---:|---:|---:|---:|---:|---:|
| 60 or 65 h | 9 h | up to 50 km/h | 0 | 0 | 0 | 0 | 0 |
| 76 h | 9 h | 10 or 12.2 kt | 0 | 0 | 0 | 0 | 0 |
| 76 h | 9 h | 17 kt | 2 | 0 | 0 | 0 | 0 |
| 76 h | 9 h | 50 km/h | 8 | 6 | 2 | 0 | 0 |
| 65 h | 0 h | 50 km/h | 4 | 0 | 0 | 0 | 0 |
| 76 h | 0 h | 10 kt | 62 | 62 | 62 | 62 | 62 |
| 76 h | 0 h | 12.2 kt | 65 | 64 | 62 | 62 | 62 |
| 76 h | 0 h | 17 kt | 70 | 69 | 66 | 62 | 62 |
| 76 h | 0 h | 50 km/h | 76 | 73 | 71 | 69 | 62 |

Every success is a **left turn over visible imagery**. In the 76 h, 9 h, 50 km/h case with no slow requirement, four TAS and four Mach examples survive. Two use 100 s, four 110 s and two 120 s. With a 10-minute handling window only the 110-second cases from states 0 and 132 survive. A constructive example for 132 starts December 8 at 02:49:13.66 UTC and ends December 11 at 06:49:13.66, leaving 2.64 km spare. This requires extreme excursions between public positions, including a departure and return near almost identical consecutive fixes. The timestamps specify the calculation only. At 12.2 kt with full overhead the most optimistic margin across any endpoint is −3.27 km. Zero overhead permits no inspection and is a stress test. Earth model changes some counts in this stress case, e.g. at 12.2 kt and 5 minutes from 64 to 62. It changes none of the full-overhead counts.

## Why the upper and lower counts coincide

1. The [early screen](summary.csv) bounds distance to each endpoint within each half hour by half the sum of its distances from both fixes, less half the ship's maximum travel in that interval. A sliding window couples launch and return with the maximum possible elapsed time. [Per-contact bounds](constraints.csv) are optimistic. At 50 km/h, 76 h and 9 h overhead the screen allows nine possibilities.
2. For a time x hours after an interval begins, the before and after ship budgets are Ux−(U−S)min(m,x) and U(0.5−x), with cap U, slow speed S and slow duration m. Subtract each budget from its corresponding distance to the target and take the larger residual. This lower bound permits arbitrary detours. Minimizing it can require an interval endpoint if the cone crossing falls outside the cell. For surviving pairs, maximize timed slack over the vertices split by cone crossings, handling boundaries and the lifetime constraint. This removes the ninth case. A separate linear program confirms the exclusion of that row (index 374, zero-based). These bounds relax any slow overlap into the preceding segment, which is tested explicitly on witnesses.
3. Fixed-position examples use [fix_witness.csv](fix_witness.csv). Between fixes, travel outward from the segment midpoint toward the target until both ship budgets saturate, retreating as needed to obey the lifetime constraint. Verify the entire previous segment and both event legs. [Witnesses](offgrid.csv) and [additional zero-overhead witnesses](extra.csv) specify positions and UTC offsets from recorded fixes. [Handling](handling.csv) and [zero-overhead](zero.csv) counts have matching upper bounds and constructive lower bounds. Every case is a separate alternative. They cannot be combined into one schedule.
4. A separate script verifies all 333 off-grid examples and checks 48 synthetic small optimizations against linear programming. Other checks include 8,192 injected routes with scrambled destinations, 128 exhaustive small series and 8,192 cone checks including the out-of-cell crossover regression. A spherical earth uses 6,371,008.8 m. The most discriminating new evidence would be short-cadence original ship and vehicle navigation, actual transit limits and accepted sonar records around the 50 blank cases.

Run `sh replay.sh` using Python 3.12, NumPy, SciPy, Shapely and pyproj. [Frozen protocol](PLAN.md) preceded calculations. [Checks](checks.txt) and SHA256SUMS include copied inputs and regenerated outputs. The 373 half-hour positions from December 6 00:00 through December 13 18:00 UTC 2026 are from fix18 via missionref (source.txt), the 420 alternatives from warmturn/mapped.csv, display.npz from southmask, and the two GeoJSON files from the sibling mh370 archive. These tests do not constrain earlier or later trips, different platforms, actual vehicle physics or other trajectories.

Source: Governments of Australia, Malaysia and the People's Republic of China, 2018. [MH370 Phase 2](https://doi.org/10.4225/25/5b0cd3b139def), Geoscience Australia / AusSeabed, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), derived binary masks. [Coverage reconstructions](https://github.com/arniXIII/mh370/tree/56af9a46c34eb6349385c6e5fbec6ea43a856124) and [MH370-CAPTION](https://www.mh370-caption.net/index.php/armada-tracking/). See [survey context](../southmask/README.md).
