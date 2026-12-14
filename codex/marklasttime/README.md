# Private Arc 7 timing audit

**At an assumed height of 10 km, every archived Arc 7 point passes the log-on request timing screen. The ordering within that set is fragile.** There is no basis here to infer an impact point. Positions may already be selected for timing fit. The counts describe archive rows, which are neither independent trials nor posterior samples.

The frozen protocol is commit 4db3a14. The runs use the two checksum-locked archives in `../../markgrid/src/seeds`. Only the Arc 7 coordinates and initial flight level are used as data. `./run.sh > rerun.log && cmp results.log rerun.log` uses uv, Python 3.14 and the pinned numerical dependencies. A local fresh clone of 27b88b9 reproduced results.log byte for byte with SHA-256 7152b5422aab56c3294bda06e8293aeda8c2bdca83b359e4cbc59d4dc179cad8.

## Measurement and calibration

The [updated ground logs, pp. 3 and 41](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf) supply the two log-on timings. [Ashton et al., Tables 1–4 and Eq. 1](https://doi.org/10.1017/S037346331400068X) give the channel correction and Earth-fixed geometry. We estimate one common bias by subtracting twice the sum of satellite-to-ground and satellite-to-aircraft distances divided by c from each of 17 KLIA readings. Their mean is −495679.070 µs, agreeing with the published −495679 µs. Sample SD is 31.09 µs. The 7.54 µs standard error assumes independent readings, questionable for clustered bursts. Omitting one of three time blocks at a time moves the estimate by −2.84 to +6.30 µs. The ±30 µs sweep is deliberately wide and has no assigned probability.

The 00:19:29.416 UTC R600 measurement gives 23000 − 4600 = 18400 µs and a target slant range of 37861.98 km. The primary 2σ screen uses 124 µs or 18.59 km of one-way range based on [DST Group §5.2](https://doi.org/10.1007/978-981-10-0379-0_5). The threshold describes measurement scatter, without a systematic error allowance. Hermite interpolation uses the published 00:10 and 00:20 states. Linear interpolation changes modeled times by under 0.054 µs, backward velocity extrapolation under 0.004 µs. This tests numerical sensitivity only. The calculations share the published ephemeris, assume geodetic coordinates and treat each epoch as instantaneous.

| Test | s0_0 | s0_1 |
|---|---:|---:|
| Archive rows | 2822 | 2907 |
| Request passes at 10 km | 2822 | 2907 |
| Median model minus observed, µs | +29.75 | +31.77 |
| 5th–95th percentiles, µs | −12.02 to +73.74 | −13.04 to +73.88 |
| Passes at sea level | 2748 | 2820 |
| Passes with initial flight level as altitude proxy | 2822 | 2907 |
| Passes throughout 0–12.5 km, ±30 µs and three interpolations | 2399 | 2459 |
| Top tenth retained at −10 µs | 32.6% | 39.0% |
| Top tenth retained at +10 µs | 61.4% | 58.3% |
| Top tenth retained at −30 µs | 0% | 0% |

Altitude and clock shifts can mimic range offsets. No row receives an individually adjusted clock. Initial flight level is a pressure altitude and serves only as a proxy. We assume the archived coordinates apply at request time. An epoch mismatch of up to 8.027 s at an assumed Earth-fixed speed up to 350 m/s adds at most 18.74 µs of aircraft motion. At 10 km, 2822 and 2904 rows still pass for every such displacement.

**Secondary check.** Ashton excludes the 00:19:37.443 acknowledgement. Applying the later DST Group anomaly model as a sensitivity test gives 49660 − 4 × 7820 = 18380 µs, σ = 43 µs. Four is the unique integer matching the earlier request to within a small fraction of a clock period. With position held fixed at 10 km, 2623 and 2691 rows pass. The motion bound gives 2303–2779 and 2333–2840 as conservative count bounds. Using the nominal interrupt period 7812.5 µs instead gives 2815 and 2898 stationary passes. The acknowledgement cannot be counted as an independent replication.

## Controls and additional stress tests

Three seeds of 10000 injections each recovered 95.25–95.79% at 2σ. Longitude shuffles passed 2.03–2.22% and random endpoint permutations passed 1.30–1.39%. A separate PROJ and scalar-distance calculation matched the vector implementation within 0.0000001 µs. These broad-domain controls test the implementation. They do not represent an appropriate null for preselected endpoints.

Two post-freeze tests are in stress.py. The same-channel R600 ground requests at 15:59:55.413 and 15:59:56.413 both logged 19380 µs. Extrapolating the first Table 2 segment back by under five seconds gives errors of +18.95 and +19.00 µs, within the expected 62 µs scatter. Replacing the common calibration by that near-duplicate pair shifts the clock −18.975 µs. All points still pass, yet the top tenths ranked by absolute request residual are disjoint from the primary selections in both archives. This pair provides a stress test, too little evidence to prefer that calibration. Separately, 10000 analytically constructed points on the same timing arc, spanning 15–39°S, match the request to within 1.2 × 10⁻¹⁰ µs. Across them, the fixed-position acknowledgement prediction varies by only 0.284 µs versus its 43 µs scatter. This demonstrates why precise agreement on timing alone cannot select a latitude.
