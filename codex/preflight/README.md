# What the two predeparture calibration readings establish

**MH370's last two predeparture readings on channel 36ED were 87 and 89 Hz. Their mean of 88 Hz reproduces the published calibration.** These measurements supplied the calibration itself. They cannot independently decide whether a small shift occurred later in flight.

The six predeparture R1200 records in the [ATSB log, PDF pages 16–19](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf#page=16) came from three channel identifiers. Only the final two used 36ED and unit 4, the pairing found on all four hourly acknowledgements and at 00:11. Their message codes differ from the later acknowledgements. The handshakes at 00:19 used different identifiers. The two phone calls also used other identifiers.

[Ashton et al.](https://doi.org/10.1017/S037346331400068X) list these six timings in Table 3. Table 2 gives the geometry, correcting the table number in our initial plan. Table 5 combines a −6 Hz uplink, a −85 Hz downlink, a +29 Hz correction and a 150 Hz bias to obtain 88 Hz at 16:30. Using the Table 4 satellite state and three published representations of the airport location reproduces the rounded Dopplers and gives 88.26–88.32 Hz before rounding with the 150 Hz bias. The 16:30 state is a calibration approximation for readings 7.6 and 10.1 seconds earlier. The ±1.5 Hz arithmetic span from rounding three contributions is a worst-case bound under nearest-integer rounding, not evidence of a shift.

| Added offset to rounded prediction | Errors at 16:29:49.907 and 16:29:52.406 | RMS, Hz |
|---|---|---:|
| 0 Hz | +1, −1 | 1.00 |
| −1.5 Hz | −0.5, −2.5 | 1.80 |
| −2 Hz | −1, −3 | 2.24 |

The nominal value fits best on these two readings. A test on a [sister aircraft, printed page 21](https://www.atsb.gov.au/sites/default/files/2022-12/AE-2014-054_MH370-Definition%20of%20Underwater%20Search%20Areas_3Dec2015.pdf#page=25) supports using equivalent nominal voice and R-channel bias. [Davey et al., Chapter 5](https://doi.org/10.1007/978-981-10-0379-0_5) allow the in-flight bias to differ from the ground value. They use 7 Hz as a standard deviation. The hard pass limits in our earlier tests are sensitivity diagnostics.

Run `sh replay.sh` offline with Python, NumPy and PyProj. We tested 4,096 synthetic velocity projections per frequency, recovered injected shifts and rejected mismatched pairs. [Numerical extract](r.csv) · [Frozen comparisons](results.txt)
