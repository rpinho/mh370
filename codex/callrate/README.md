# The phone records give no reliable direction of turn

**Pooling all messages makes the measured frequency rise during both calls. Comparing messages of the same kind on the same channel reverses both signs.** The six comparable status reports in each call allow both increasing and decreasing trends when we leave out one report. A straight segment and turns in either direction fit the status reports under modest changes to the assumed calibration.

## Which measurements are comparable?

We independently extracted channel, message class, timestamp and received frequency from the [ATSB communications log, PDF pp. 40–47](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf#page=40). All 80 times, frequencies and channel IDs match the [previous extract](../twocalls/README.md). There are 51 early readings and 29 late. The early call has two overlapping channel identifiers, 3730 and 373E. All 13 distinct pairs within 100 ms differ by at most 1 Hz, including nine pairs with the same class. The 13 pairs arise under both ordered optimal matching and nearest-neighbor matching. A separate linear assignment solver confirms the count and total separation. The shared short-term motion makes independent-error assumptions questionable. The late call uses 3737 alone.

| Frequency slope in Hz per second | Early | Late |
|---|---:|---:|
| All received messages | +0.01074 | +0.03972 |
| Within channel | +0.00621 | +0.03972 |
| Within channel and message class | −0.01041 | −0.01712 |
| Six status reports alone | −0.01144 | −0.01714 |
| Median pairwise status slope | 0 | 0 |
| Omit one status report | −0.06994 to +0.05993 | −0.04054 to +0.02000 |

Test, acknowledgement and release records concentrate at the ends. Only the status reports span about 50 seconds within one class and channel. Of all 720 reorderings of the six status reports, 588 early and 444 late give a slope at least as large in absolute value. A time-dependent oscillator could invalidate exchangeability. These counts are diagnostics only. Message type and time are confounded, so we cannot assign the reversal to electronics or motion.

## What would a turn look like?

We kept the midpoint location, track, height and ground speed from the [timing-only worst-error fit](../uniformfit/README.md) at the 0 km ERA5 case. For each call we integrated backwards and forwards over its six status times at constant height, ground speed and ground-track rate. The rates range from −1 to +1°/s at 0.05°/s intervals. These local controlled comparisons do not connect to complete routes. Ground-track change need not equal heading change in wind.

| Net predicted frequency change over 50 seconds | Early | Late |
|---|---:|---:|
| Left at 0.25°/s | −0.77 Hz | +0.564 Hz |
| Straight | +0.33 Hz | +0.555 Hz |
| Right at 0.25°/s | +1.43 Hz | +0.545 Hz |

The late call is particularly weak for turn direction in this geometry. Different directions separated by 25° of total track change yield net frequency changes only 0.019 Hz apart. An instantaneous change in vertical motion of at most 6.3 ft/min would compensate the difference from straight flight at these six epochs. The corresponding early value is 35 ft/min. These vertical perturbations illustrate sensitivity and have not been integrated into a trajectory.

With a 7 Hz cutoff and nominal corrections, all 41 rates pass early and only the 21 rates between −0.5 and +0.5°/s pass late. Any one common correction between approximately −3.39 and −1.32 Hz makes every segment pass the six status reports, including the two extreme turns. That interval is derived from these trials. It establishes no actual calibration correction. The [published model](../cbias/README.md) treats 7 Hz as a noise standard deviation. The cutoff illustrates the dependence on the model.

## Replay and limits

Run `sh replay.sh` with Python 3.12, NumPy, SciPy and PyProj. Include earlierarc, twocalls, uniformfit, longwidth and dynamics beside this folder. The two control suites use 4,096 synthetic trials each, with injected slopes, type effects, wrongly paired observations, geometry and vertical-speed perturbations. Checks cover equivalent linear designs, a finite difference of the radio ranges and integration at two resolutions. The no-turn and turning examples share the same satellite trajectory, frequency model and oscillator corrections. We have no independent calibration of message-class errors or within-call dynamics.

[Plan](PLAN.md) · [Messages](classes.csv) · [Matched pairs, zero-based row numbers](pairs.csv) · [Trends](trends.csv) · [Local trial results](local.csv)
