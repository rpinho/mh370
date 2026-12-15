# Why the modeled eight passes can disappear

**Two of the five early legs exceed the highest tabulated speed at FL300.** At 502 and 510 knots they account for 53 minutes of the 81-minute calibration. Holding their modeled rates at the 500-knot edge changes the later result from eight passes to zero under both fuel laws. Extending the slope at that edge also changes the verdict. Neither treatment tells us actual fuel use above the table.

| Earlier calibration | Cubic factor | Passes / 8 | Smooth factor | Passes / 8 |
|---|---:|---:|---:|---:|
| Original continuations | 0.94417 | 8 | 0.95309 | 8 |
| Slope at 500 kt | 0.94465 | 7 | 0.95883 | 4 |
| Rate frozen at 500 kt | 0.96255 | 0 | 0.99940 | 0 |
| Only legs within table speeds | 0.96144 | 1 | 1.00989 | 0 |
| FL350 pair | 0.96700 | 0 | 1.01605 | 0 |
| FL300 supported leg alone | 0.94132 | 8 | 0.98765 | 0 |
| Only the two unsupported legs | 0.93669 | 8 | 0.92911 | 8 |
| Five-minute gross weight change | 1.00824 | 0 | 1.05197 | 0 |

A pass means the calibrated rate allows powered cruise to the specified cutoff with 73,908 lb of modeled fuel at 18:28 and zero climb allowance. The single supported-leg-fit cubic pass clears its threshold by 0.000003 in rate, far below credible precision. The table holds [downstream thresholds](inputs/roots.csv) fixed to isolate early calibration, including for gross weight. It does not independently validate those routes or model actual shutdown. Lower rates imply greater range. Only the full five-leg fits impose the entire modeled stock change by construction. Subset fits match total modeled burn over their own intervals, restarting each at its reported mass.

## What moves the result

* Scaling the excess rate above the 500-knot cap from zero to the original continuation, all eight need at least 97.46% of that excess for the cubic and 90.09% for the smooth law. A common −0.5 knot shift on all earlier speeds reduces the cubic count to four. Using each leg's printed Mach with standard temperature gives six. A common shift is a sensitivity test, without a probability attached.
* Starting at 96,563 lb in place of 43,800 kg adds 0.24 kg and keeps all eight. Increasing the assumed start by 50 kg while fixing the end requires more early burn and leaves four cubic and six smooth passes. Applied to the 17:06:43 record, 480,600 lb gross minus assumed 174,369 kg zero-fuel mass gives 43,627.49 kg. This is 172.51 kg below the fuel field. A constant zero-fuel mass cannot also reconcile the earlier record because the two reported falls disagree by 119.4 kg. No assumption of independent errors is warranted.
* For the *first* fixed-stock pass under the gross calibration the 1,280 lb reported fall would need to shrink by 59.4 lb for the cubic or 95.9 lb for the smooth law. Even helping by 10 lb at each end fails. The fuel field still fails with helpful 50 kg shifts at each end. These are hypothetical tolerances. Actual precision and any processing delays remain unknown.
* Changing the tabulated 1.355 hours to the elapsed 81 minutes 23 seconds by scaling every leg preserves eight passes. The joint tests combine opposing 0.5 kt, 50 kg and 0.007 hour shifts, an arbitrary stress, without assigning probabilities.

## Reproduction

Run `sh run.sh` with Python 3.10 or newer. The [tests](tests.csv) count passes at 0, 70 or 150 kg overhead. Values are rate multipliers except the rows beginning with fraction (necessary share of original excess) and gross_lb_each (pounds shifted at each endpoint). Case indices follow the fixed-zero-overhead rows for that law in roots.csv, starting at zero.

[Original inputs and provenance](../fuelrange/REPORT.md) and [calibration](../fuelanchor/README.md) supply the six frozen CSV inputs. This audit reuses the smooth coefficients and downstream thresholds. It rewrites the early flow laws with standard-library arithmetic. At constant conditions the cubic law has exponential mass decay. The smooth law has loss rate A + B × mass² so the arctangent of scaled mass declines linearly with time. Both exact integrations recover the published early model multipliers to within 0.000000012. The two gross multipliers agree within 0.000001. Fuel-field estimates here use fuel plus zero-fuel mass directly. These checks do not test transfer from FL300 or FL350 to FL380.

Before analysis, each law recovers 4,096 generated calibrations from independent Runge–Kutta integrations within 1e−9, with no matches to cyclically shifted values. A first attempt excluded roots below 0.1. The regression test now checks both sides of every threshold and the 0–0.1 interval is included. No location inference follows.
