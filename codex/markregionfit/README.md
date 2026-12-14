# Flight mixture versus regional survey assumptions

Private sensitivity analysis. Neither region is a wreck location. The two 100 km circles are centered on previously selected conditional leaders (43,8) and (61,14), near 34.19°S and 32.64°S. Selection on these data precludes independent confirmation. The scores measure relative mass assigned by a model within the grid. They do not give calibrated search probabilities.

The 45–75 s matched glide calculation with 25% prior weight on the glide component gives the following conditional shares.

| Survey assumption | Southern | Northern | Glide weight at tie |
|---|---:|---:|---:|
| Original source grid | 14.09% | 26.46% | 13.28% |
| Full images, 2018 outline filled | 15.51% | 25.85% | 15.13% |
| Same outline, completely overlapping detection events within each subsample | 24.05% | 20.47% | 28.68% |
| Full images, 2018 strips | 24.15% | 20.38% | 28.93% |
| Same strips without recent credit | 25.60% | 19.67% | 31.44% |
| No search adjustment | 37.66% | 7.28% | 72.59% |

At the illustrative 25% and with traced strips, the southern circle wins at each of ten recovery times under all three matched seeds. Their tie weights span 26.07–31.77%. The source optimized glide grid, retaining the same strip mask, instead gives a near tie at 24.97%. Dropping all three transport factors together moves the short model's tie to 25.71%, with shares of 12.28% and 11.95%. These switches prevent a stable regional ranking.

## Reproduction and checks

Run sh replay.sh from a sibling clone. gen.py generates 6,215 matched paths across ten recovery times and verifies exact equality to both pooled reference grids. regions.py tests 50, 100 and 150 km WGS84 circles and three leave-one-out transport factors. Each flight component is normalized after transport as in the upstream mixture. With pre-search glide share c, the unnormalized difference is (1-c) diffA + c diffB. A common positive denominator cancels. The equal_at field is the exact interior root when signs oppose. The script checks 4,096 planted crossings and same-sign negatives and compares sums with the full grid implementation. The detection alternatives are sensitivity cases. No assumption of independent surveys or validation from map shading is warranted.
