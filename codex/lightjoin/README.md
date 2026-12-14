# Imposing the reported light on the route

**Fitting the reported light and the required arrival state together raised the worst hourly timing miss to 48.35–60.30 μs.** All 51 routes met both geographical requirements. The hourly discrepancy is about 1.67–2.08 times the assumed 29 μs standard deviation. This weakens the fit for this particular course history. It cannot rule out the aircraft or identify the light.

After comparing [routes calculated before seeing the report](../sumatra/README.md), we imposed an aircraft position of 5.35502°N 94.20606°E at 18:55:37 UTC. This is an approximate height adjustment of the [reported light](https://mh370map.com/news/mh370-satellite-light-1855-sumatra). The altitude, viewing angle and identity of the source are unconfirmed.

The assumed ground track starts at 18:28:06, changes direction over 240 seconds and bends again around 21:00. A separate change in cruise speed is centered on 21:40. The final 20-minute transition reaches a different predefined position and velocity at 00:10:59.928 for each scenario. We fitted the same five parameters as the [earlier timing comparison](../uniformfit/README.md). Four geographic requirements leave only one degree of freedom to reduce the timing errors. Giving the initial turn another 120 seconds to finish made no material difference. The original time bound was already slack.

* All four earlier hourly frequencies, 00:11 and the two [call epochs](../cbias/README.md) stayed within 6.23 Hz of the observed values. We also checked the 18:28:14.904 signal. The frequency offsets were excluded from this fit.
* With a fixed 21:00 bend, each trial exceeded 29 μs on at least one hourly reading. The original timing-only fit without the light reached all 51 arrival states with the largest miss under 27 μs.
* Independent numerical propagation placed both fitted positions within 2 cm. This measures solver accuracy against imposed coordinates. The first turn, later adjustment and altitude remain assumed, and no actual speed or altitude history was established.

Use `sh replay.sh` with Python 3.12, NumPy, SciPy and PyProj in a working copy with sumatra, earlierarc, dynamics, longwidth and uniformfit available as siblings. The route tests include 4,096 perturbed linear joins and scrambled controls, 24 nonlinear planted joins and a separate differential equation solution. The source checks the imported light module to prevent workspace path confusion. [Plan](PLAN.md) · [All fitted routes](fits.csv)
