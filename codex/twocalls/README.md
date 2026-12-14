# A two-hertz change reverses the result of the voice-call check

**With the nominal assumptions, every one of 153 routes missed at least one voice reading by over 7 Hz. Subtracting 2 Hz from the predicted voice frequencies brings every reading inside tolerance on all 153.** This is a sensitivity test. There is no independent measurement here of a two-hertz calibration error. The calls alone cannot establish such an error or a location.

We took the timestamps and frequencies of all 80 received C-channel entries in the [ATSB communications log, PDF pages 40–47](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf#page=40). The early call has 29 readings on 3730 and 22 on 373E. The late call has 29 on 3737. We kept the same assumed oscillator and channel corrections as the [earlier route study](../earlierarc/REPORT.md) and used each actual timestamp. The earlier comparison used 88 Hz at a representative time and the late-call mean.

For each reading we found the constant shift to the predicted value that would keep its absolute discrepancy at most 7 Hz. Intersecting the 80 intervals per route and then intersecting across all 153 gives roughly **−2.94 to −1.33 Hz**. The −2 Hz example is inside that interval. Three different channel identifiers were involved. Their offsets could also differ or change with time. Keeping the two early channels and the late one on a single correction tests a more restrictive hypothesis than allowing separate corrections.

| Frozen fit | Routes passing other tests | All tests with nominal voice offsets | All tests with −2 Hz on voice only |
|---|---:|---:|---:|
| Least squares on timing | 29 | 0 | 29 |
| Minimize worst timing miss | 51 | 0 | 51 |
| Joint timing and frequency fit | 46 | 0 | 46 |

The other checks include route closure, the earlier hourly frequencies and timings, and the 18:28 timing. Changing a voice assumption leaves the failures there in place. Each family has 17 endpoints and three weather reconstructions. The families reuse data, and the joint fit used the earlier summary of the calls. In the timing-only family, this single assumption removes apparent geographic selectivity across the 80 km line.

## Checks and limits

We obtained the readings from the ATSB PDF text. The two appendices together contain 132 C-channel rows including transmissions and excluding the four received endpoints on the main pages. Every late value and timestamp matches the previous extract. Direct Doppler and independent differences of ranges agree to within 0.000002 Hz. They share satellite ephemeris and predicted aircraft motion. The results measure sensitivity to a voice-specific offset only. A bias affecting the other channels too requires a different test. No inference about actual calibration can be made from the intersection alone.

Run `sh replay.sh` using NumPy, SciPy, PyProj and Python 3.12 with the [full routes](../longwidth/README.md), [second fit](../uniformfit/README.md), earlierarc and dynamics beside this directory. Run in a working copy. Synthetic checks include 4,096 planted offsets with exact endpoint constraints, mismatched records, misordered times and impossible intervals. In the table of intervals, lower and upper refer to a correction added to the model prediction, in hertz.

[Plan](PLAN.md) · [Numerical log extract](calls.csv) · [Per-route intervals](intervals.csv)
