# Can the five-minute fuel measurement decide the route?

**Simple rounding of the reported gross weights cannot rescue a route. Yet simple rounding also fails to reconcile those weights with the fuel readings.** The two fields may share inputs. Neither supplies a validated error bound on the other.

[Malaysia’s Table 1.9A](https://www.mot.gov.my/en/AAIB%20Statistic%20%20Accident%20Report%20Document/2014/8mac14.pdf#page=159) gives [six entries](acars.csv) in a single transmission at 17:07:29 UTC. Only the last two were within 100 ft of FL350. The preceding entry was at 28,938 ft. The aircraft [reported maintaining FL350](https://www.mot.gov.my/en/Laporan%20MH%20370/Factual%20Information%20Safety%20Investigation%20For%20MH370.pdf#page=21) 26 seconds before the penultimate sample. There is no longer comparable cruise interval in this series.

| Ending at 17:06:43 UTC | Gross loss, kg | Fuel loss, kg | Difference, kg |
|---|---:|---:|---:|
| Last 5 min | 580.60 | 700 | −119.40 |
| Last 10 min | 1,469.64 | 1,600 | −130.36 |
| Last 15 min | 2,558.26 | 2,700 | −141.74 |
| Last 20 min | 3,900.89 | 4,000 | −99.11 |
| Full 25 min | 5,406.82 | 5,400 | +6.82 |

The first five minutes alone have a discrepancy of +105.93 kg. Errors of opposite signs nearly cancel over the full record. Most of this interval covers takeoff and climb.

## What the numbers allow

Every gross weight is a multiple of 40 lb and every fuel weight a multiple of 100 kg. These are the largest fixed integer grids compatible with the respective values, even allowing a common offset. The actual encoding, update lag, bias and precision remain unknown. If rounding to the nearest grid point were the only error, two differences could disagree by at most 40 × 0.45359237 + 100 = 118.14 kg. The final discrepancy exceeds that limit by 1.26 kg. Across all six records, gross minus fuel varies by 148.56 kg, exceeding it by 30.42 kg. This test requires constant zero-fuel mass and simultaneous readings, but does not assume the value of that mass.

The [load sheet](https://www.mot.gov.my/en/Laporan%20MH%20370/Factual%20Information%20Safety%20Investigation%20For%20MH370.pdf#page=567) lists 174,369 kg zero-fuel weight. Gross minus fuel is 166–314 kg lower across the six entries. A constant bias can shift the level without removing the variation. [Two engine reports](https://www.mot.gov.my/my/Laporan%20Siasatan%20Mh370/02-Appendices/Appendices%20Set%201%20-%207%20Appendices%201.1A%20to1.9A/Appendix1.6B-Engine-Health-Monitoring-Decoded-Data.pdf#page=3) add [gross weights and instantaneous flow](ehm.csv) 15 and 38 seconds after earlier position entries. Holding their end rates constant gives 193 and 331 lb versus 200 and 360 lb gross decreases. Both are compatible with a 40 lb grid, but neither measures cruise accuracy.

## What would change the route count?

For the [first fixed-stock pass](../anchor_ref/README.md) the 1,280 lb fall must shrink by 59.41 or 95.95 lb under symmetric corrections, beyond 40 lb. This tests the specific imported [thresholds](thresholds.csv) for the two laws with 73,908 lb at the first arc and zero climb cost. No assurance follows about transferring that short calibration to six hours of later flying.

A counterexample allows a common offset of 241 kg in gross minus fuel, using 174,128 kg as its effective center. This is approximately the midpoint of its observed range. With no change to gross weight, residual fuel errors within ±76 kg fit all entries and neither model passes. Allow gross readings at the last two times to overstate the fall by 50 lb at each end and fuel errors up to ±92 kg, and the same six records allow eight cubic passes and four smooth ones. These extra errors are illustrative and include rounding. They have no assigned probability. No conclusion identifies a faulty field, a particular flight path or the aircraft.

## Reproduction

Run `sh run.sh` with Python 3.11 or later. [All 15 comparisons](results.txt) use exact scaled-integer mass differences. Interval intersection and pairwise tests agree. The test retained all 4,096 synthetic consistent records and rejected all corresponding scrambled and contaminated records. These simulations used widely spaced descending masses and deliberate 300 kg corruption. They check arithmetic, without estimating actual reporting errors. The primary source tables were manually transcribed from the web renderings. The [plan](PLAN.md) distinguishes the added engine and counterexample checks from the initial tests.
