# Seven frequency readings provide little separation over 80 km

**The largest frequency likelihood was only 1.20 times the smallest across 17 positions in each wind field.** That comparison holds the route family and weather reconstruction fixed and integrates over a common instrument bias. It supplies little reason to focus a search on one end of the line. It gives no probability for wreckage at any point.

The measurement model matters. The Australian team describes [uncertainty in frequency and bias](https://doi.org/10.1007/978-981-10-0379-0_5) and lists [two telephone epochs](https://doi.org/10.1007/978-981-10-0379-0_10). They use 7 Hz as a standard deviation. In our earlier stress test a single reading outside ±7 Hz could fail an entire route. An extreme value among 80 related readings is a poor way to judge a flight.

We used the 18:39:55.354 and 23:15:02.032 entries, four hourly acknowledgements and 00:10:59.928. The two telephone readings are those closest to the listed whole seconds. The [independent time selection test](../cbias/README.md) covers the other entries during that first second. We omitted the disputed 18:28 state and the two final frequencies. This is a partial comparison on existing routes. The satellite data already influenced their selection. The published search also considered other measurements and aircraft motion.

## Sensitivity of the primary comparison

We kept the [routes fitted to minimize the worst hourly timing error](../uniformfit/README.md). In each model the ends of the line give the two extreme likelihoods. The positive end is northeast. Ratios above one favor that end slightly.

| Frequency treatment | ERA5 | R1 | R2 |
|---|---:|---:|---:|
| Seven readings, uncertain bias | 1.197 | 1.201 | 1.201 |
| Same readings, fixed bias | 1.229 | 1.235 | 1.235 |
| One mean per call | 1.210 | 1.214 | 1.214 |
| Omit both calls | 1.095 | 1.096 | 1.097 |

Changing to least squares on the hourly timings gave 1.203–1.208 for the seven-reading comparison. A joint fit that already used the frequencies gave 1.209–1.248. The ratios compare selected tracks with a given point on the line as an input. The models share observations and the weather fields enter via the fitted arrival states. We did not integrate over possible flight paths or use any sonar observations here.

## Calculation and replay

For n errors with mean m, the integrated cost up to an additive constant is half the sum of two terms. The first is the sum of squared deviations from m divided by 49. The second is n times m squared divided by 49 + 625n. This follows from independent 7 Hz Gaussian errors conditional on one shared bias with a 25 Hz Gaussian prior centered on the tarmac calibration. The model assumes the same offset across channels. Time-varying drift could change the comparison.

Direct quadrature over the shared bias, a matrix factorization and that formula agree within 0.000000001 on all 153 routes. A separate reconstruction using a different frequency calculation agrees to within 0.000001 in cost. We tested 4,096 synthetic shared offsets per dimension and broke the pairing by permuting measurements. The method distinguishes disrupted pairing from the planted pattern. This checks the calculation and leaves the flight assumptions unverified.

Run `sh replay.sh` with the adjacent earlierarc, twocalls, allchannels, longwidth, dynamics and uniformfit folders and Python 3.12 with NumPy, SciPy and PyProj. Run `python3 validate.py ../cbias/results.csv` to compare the two implementations.

[Plan](PLAN.md) · [All route costs](cost.csv) · [Comparisons](summary.csv) · [Ground readings](../preflight/README.md)
