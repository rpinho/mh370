# How late would the two satellite messages have to be?

The nominal reconstruction places the first message about two minutes after the assumed loss of power. **None of the ten archived simulation records supports a delay of 90–150 seconds under the tested clock and radio models.** Even counting a second visit near the plotted alignment in case 5 as an alternative reference, the largest conservative bound on the frequency change in that window is 123.61 Hz. The observed change is 184 Hz. The most generous noise and oscillator allowance in this test still requires a modeled change of 132 Hz.

Extending the window to 180 seconds leaves case 4 unresolved at the 132 Hz threshold. A stronger 152 Hz requirement needs at least 210.37 seconds in the tested set. At the historical 220 s delay, case 6 passes the weak necessary tests. Neither of those cases demonstrates a simultaneous fit to the two measured frequencies. No engine or power log identifies the corresponding instant in the files.

| Reference placement | 90–150 s upper bound | 60–180 s upper bound | Earliest delay left open at 132 Hz |
|---|---:|---:|---:|
| Nominal placement | 71.34 Hz | 138.01 Hz | 167.10 s |
| All four main fits | 105.52 Hz | 138.01 Hz | 158.42 s |
| Including case 5 second pass | 123.61 Hz | 146.92 Hz | 158.42 s |

[Elapsed-time assumptions](../flightreach/README.md) come from the ATSB timing scenario. The clock origin is the nearest point to the [fitted common reference](../simclock/README.md) minus 120 seconds. Each alternative secondary visit within 40 chart pixels contributes its own nearest point. We allow a further 8.027 s either way, and count a whole interpolation cell if it even touches the window. Nonuniform shifts in time along the plotted curves, missing intervals or another restart mechanism could invalidate this inference. Counting the 704 combinations as observations would be inappropriate.

## Test design

Using the [simbound routines](../simbound/README.md), I screened the maximum allowed drop and the minimum possible second reading, over the same interpolation cell. The extrema need not occur simultaneously. The second-reading bound uses the 112 Hz net calibration and a nonnegative restart. The drop bound tolerates an arbitrary common frequency bias. Tighter error, clock and heading restrictions could remove possibilities. The test includes cubic, PCHIP and one-, two- and four-second centered differences under two ephemerides. Rounding stress is explicit for the three linear velocity versions. The analysis does not bound arbitrary physical motions between samples.

[Plan](PLAN.md) · [Table](all.csv) · [Summary](result.txt). Run `sh replay.sh` offline with NumPy and SciPy. The input traces are from the [Iannello archive](https://mh370.radiantphysics.com/2018/08/19/end-of-flight-simulations-of-mh370/). The test recovered 4,096 clock injections and distinguished positive and negative velocity changes. It reproduced all ten nominal clocks to 0.01 s. The placeholder 9999 indicates an absent time or lower bound, and −9999 an absent upper bound. This private test gives no wreckage location.
