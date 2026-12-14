# What if the reported light marked the start of a single straight route?

Only a narrow set of crossings passes the looser radio timing check **under these assumptions**. This calculation assumes the point was the aircraft and prescribes a geodesic ending in level flight at 38,000 ft. Neither premise has been established. These are modeled crossings of a radio range contour. They cannot identify a crash location.

We used the [reported aircraft projection](../ulich36/README.md) at 18:55:37.18 UTC and solved for one airspeed or Mach number per crossing that reaches the specified final range at 00:19:29.416. No intermediate observations were used in that solution. Of 91 latitudes sampled at 0.05° intervals for each combination, none put all five intermediate timing residuals within 29 μs. The following passed a wider 58 μs screen.

| Speed held constant | NCEP R1 | NCEP R2 |
|---|---|---|
| Ground distance per second | None | None |
| True airspeed | 5 at 37.60–37.80°S | 6 at 37.55–37.80°S |
| Mach number | 3 at 37.70–37.80°S | 5 at 37.60–37.80°S |

The thresholds use one and two times the published [timing error scale](https://doi.org/10.1007/978-981-10-0379-0_5). They are descriptive checks, with no joint confidence interpretation. The two reanalyses share observations. Pressure and geometric altitude differ, wind fields are coarse, a descent would alter the final arc and the last Doppler offsets are not fitted. A [route with a bend](../lightbend/README.md) can reach quite different areas. How often does this procedure also accept nearby starting points?

Run `sh replay.sh` from here in the MH370 folder using the scientific Python environment. [Full table](wind.csv) reports speeds in knots or Mach, d0–4 in μs and f0–4 in Hz. 4,096 synthetic wind and geodesic inversions and mismatched controls passed. Quadrature at 240 and 960 intervals gave identical screen decisions. An independent 25-second midpoint integration of all 364 airspeed runs shared the weather fields and ephemeris and used a separate position transformation. Maximum endpoint discrepancy was 0.73 m and maximum timing discrepancy 0.0041 μs.
