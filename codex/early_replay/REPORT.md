# Can the early timing sequence reach the alternative 18:28 position?

**Yes, if the course changes.** A path built from the two endpoint positions and velocities alone reaches the proposed point with zero shift to the radar start. Its seven R-channel timing residuals are all within 1.01 working error widths at 29,500 ft. The same construction misses several frequency readings. This is a timing feasibility result. The aircraft's actual route remains unresolved.

## A test without fitting the burst times

We started at 6.5770°N, 96.3423°E at 18:22:12 UTC on March 7, 2014. We treated the [reported radar vector](https://www.mot.gov.my/en/MH370%20Investigation%20Report/01-Report/MH370SafetyInvestigationReport.pdf#page=50) of 285° and 516 kt as ground track and ground speed. Both this starting coordinate and the [CAPTION trajectory’s](https://www.mh370-caption.net/wp-content/uploads/MH370-PlausibleTrajectory-3.4.pdf#page=4) proposed endpoint at 7.1558°N, 95.7581°E, 296° and 498 kt at 18:28:06 are working hypotheses. [DST Group, chapter 4](https://www.atsb.gov.au/sites/default/files/media/5733804/Bayesian_Methods_MH370_Search_3Dec2015.pdf#page=32) cautions about accuracy at the final radar range.

The WGS84 geodesic is 49.09 nautical miles (NM) over 354 seconds, requiring at least 499.25 kt on the surface. At 29,500 ft a pair of smooth 63.37 s turns with a 319.96° middle track closes this gap. The peak track rate is 0.83°/s. Speed falls from 516 to 498 kt. Only the middle course and equal turn duration were solved for, using the endpoint coordinates. Independent numerical replay agreed to within 0.01 m. The precision describes the calculation.

| Fixed height | Straight 285°/516 kt miss | Straight peak timing error in widths | Two-turn middle course | Two-turn peak error in widths |
|---|---:|---:|---:|---:|
| 29,500 ft | 25.64 NM | 4.78 | 319.96° | 1.01 |
| 32,800 ft | 25.64 NM | 4.96 | 319.90° | 1.19 |
| 11,470 m | 25.64 NM | 5.23 | 319.80° | 1.47 |

The 29,500 ft path also works as a geometric approximation if height increases smoothly to 32,800 ft over the leg. The miss becomes 7.2 m and peak timing error 1.18 widths. We simulated timing only for the climb.

| UTC | Compared timing, μs | Two-turn residual at 29,500 ft, μs |
|---|---:|---:|
| 18:25:27.421 | 12,520 | +61.4 |
| 18:25:34.461 | 12,600 | −22.4 |
| 18:27:03.905 | 12,560 | −29.2 |
| 18:27:04.405 | 12,520 | +10.6 |
| 18:27:08.404 | 12,520 | +8.5 |
| 18:28:05.904 | 12,500 | −11.4 |
| 18:28:10.260, separate T check | 12,540 | −55.0 |
| 18:28:14.904 | 12,480 | +1.2 |

The [original log, pp. 39–40](https://www.mot.gov.my/en/Laporan%20MH%20370/MH370%20Data%20Communication%20Logs.pdf#page=39) puts 12,500 μs and 144 Hz at 18:28:05.904. The CAPTION table pairs its 18:28:06 point with 12,480 μs and 143 Hz. That pair belongs nine seconds later. We used both observations at the logged times.

## How much freedom matters?

- **Straight flight.** With no starting shift, 15,736 constant course and speed combinations per height span 270°–340° by 0.25° and 440–550 kt by 2 kt. At 29,500 ft, 3,610 fall within two widths for every R value, including 299 passing within 2 NM of the endpoint. The latter range over 312.5°–317.0° and 480–520 kt. None pass both the distance and single-width screens at any tested height. The counts describe a grid.
- **Moving the start.** Holding 285° and 516 kt at 29,500 ft, local minimization finds a 10.89 NM shift to enter the two-width timing envelope, still missing the endpoint by 20.20 NM. Exact geographic closure needs a 25.67 NM shift. Holding 296° and 498 kt throughout instead needs 15.97 NM to close. The 10 NM margin tested separately is an assumption.
- **More turns.** With six course and speed knots, exact endpoints and at most 1°/s of track change, the best example found at 29,500 ft has a 0.76-width peak. It reaches the 550 kt speed bound. Allowing up to 10 NM starting displacement improves this example only to 0.74 widths. Multiple fitted parameters make these examples weak evidence.
- **Frequency check.** The two-turn calculation misses the 18:27 frequency cluster by about −19, −18 and −15 Hz. Prescribing CAPTION's 296°→360°→296° values with our own cubic interpolation after the radar vector reduces these to −9, −8 and −5 Hz at 32,800 ft. That alternative requires a 7.91 NM radar shift to close, turns at up to 1.63°/s and reaches 1.95 timing widths. Neither path uses frequency to select its parameters. [The investigation report](https://www.mot.gov.my/en/MH370%20Investigation%20Report/01-Report/MH370SafetyInvestigationReport.pdf#page=434) discusses the post-log-on frequency transient. We cannot assign its unknown contribution to aircraft motion.

## Interpreting the scales

A width is 63 μs for R600 after subtracting 4,600 μs, 43 μs for the anomalous acknowledgement after subtracting 5 × 7,820 μs, and 29 μs for ordinary R1200. These are working scales informed by [DST Group §§5.2 and 10](https://www.atsb.gov.au/sites/default/files/media/5733804/Bayesian_Methods_MH370_Search_3Dec2015.pdf#page=99) and [ATSB's correction discussion](https://www.atsb.gov.au/sites/default/files/2022-12/AE-2014-054_MH370-Definition%20of%20Underwater%20Search%20Areas_3Dec2015.pdf#page=24). We include the three 18:27 rows as a stress test. The 29,500 ft bridge's peak rises to 1.39 widths with 7,812.5 μs per slot. Adding +20 or −20 μs common prediction bias gives 1.29 or 1.70 widths. These alternatives are separate.

The [ATSB timing study](https://www.atsb.gov.au/publications/educational-fact-sheet/2022/aviation/mh370-burst-timing-offset-bto-characteristics) identifies 20 μs reporting resolution and other timing errors. Related repeats share both geometry and calibration. We assign no joint probabilities. Six T-channel rows of 7,540 μs span 0.794 s and include five continuation units. We count them as one optional check, using the [Independent Group’s 5,000 μs correction](https://tmfassociates.com/blog/wp-content/uploads/2014/09/MH370-IG-Further-Progress-Report.pdf#page=2). Interpolating adjacent R bursts around seven predeparture T bursts gives a median offset of 5,000 μs and range of 4,931–5,031 μs. The 18:28 interpolation gives 4,950 μs. This local difference cannot independently verify a path.

These runs assume smooth horizontal ground vectors and approximate ellipsoidal heights. They do not test fuel, wind, bank limits or other flight dynamics. An endpoint supplied to the solver cannot serve as independent evidence for where the aircraft flew next.

## Reproduce

Run `shasum -a 256 -c SHA256SUMS` then `python3 geometry.py`, `python3 early.py`, `python3 straight.py`, `python3 external.py` and `python3 verify.py` here with NumPy, SciPy and pyproj. The optional fit.py reruns SLSQP and replaces the frozen optimization examples. The optional extract_log.py checks the source hash and re-extracts observations with PyMuPDF. No network is needed for the ordinary replay.

The two-turn path and the separate CAPTION-vector interpolation were added after the initial controls. The course and speed curves join knots using 3u²−2u³. In the two-turn case the four speed knots lie on a line from 516 to 498 kt, with an eased change between knots. We propagate WGS84 curvature at height, interpolate satellite states at reception time using [Ashton et al.](https://doi.org/10.1017/S037346331400068X) and subtract 495,679 μs from the two-way light time. Level-flight frequency diagnostics use interpolated Table 9 satellite and ground corrections. All residuals are model minus observation. Column t0–t7 follows the table above. Results for the optimization appear in summary.csv and predictions.csv. The group diagnostic gives equal weight to the 18:25, 18:27 and 18:28 R clusters.
