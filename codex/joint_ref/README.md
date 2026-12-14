# Additional cruise radio check on 120-second cases

**All four prescribed cruise tracks miss a hard ±7 Hz screen at 19:41.** They also miss the opposite side of that screen on some 23:14 phone readings. This affects all 286 primary contacts and all 36 deliberately selected bank variants. Those are conditional examples. The 7 Hz scale describes scatter in the published model, so rejecting these examples at one standard deviation cannot exclude a route or establish a location.

| Weather and speed law | 19:41 error Hz | 23:15:02.032 error Hz | Least possible worst error, six readings | Least possible worst, all 34 |
| --- | ---: | ---: | ---: | ---: |
| R1 true airspeed | −7.785 | +6.627 | 7.206 | 8.365 |
| R1 Mach | −7.823 | +6.715 | 7.269 | 8.428 |
| R2 true airspeed | −7.650 | +6.507 | 7.079 | 8.233 |
| R2 Mach | −7.698 | +6.560 | 7.129 | 8.284 |

The six readings are four hourly frequencies, 00:11 and the final call record. Including all 29 late call entries raises the count to 34. The minimax residual after adding a shared frequency offset is half the unadjusted range. No common constant offset meets the hard screen. The nominal six-frequency RMS is only 4.37–4.49 Hz. A time-dependent bias, changing speed or a different flight history could change the result. A common bias is a constraint on this test. It does not describe a measured oscillator correction.

The observed 19:41 timing misses by 53.02–53.29 μs. This passes the relaxed 58 μs criterion and fails 29 μs. The ±7 Hz sensitivity is independent of that relaxed timing choice. The 00:11 timing errors are within 20 μs and its frequency errors are within 3.24 Hz. The 29 late-call readings are correlated. The last one alone drives the conservative six-reading comparison.

## What was reproduced

* Recomputed all 72 120-second count rows from raw sibling tables, independently of the original join code. Every row agrees exactly. All four fuel estimates at 6% lower flow and 29.01 μs early tolerance admit 146 primary and 36 selected examples before this additional Doppler check. At baseline flow none passes. Every two-profile decision agrees for this subset. The 286 primary examples begin at 93 different terminal states. The 36 variants begin at four R2 true-airspeed states and include their four original 60-second cases. They overlap the primary set.
* Verified terminal identity, height and sink for every row against the 143 narrow starting states. Recomputed the second burst's delay and frequency to within 0.001 μs and 0.001 Hz, respectively. The 120-second model starts unpowered descent from exactly horizontal flight, while the upstream pressure surface slopes down at 0.043–0.056 m/s. This is a small velocity discontinuity. The power loss itself, the prescribed pitch and roll responses and the putative light's identity remain unverified. Passing an estimated fuel limit establishes no specific power-loss epoch.
* Independently reconstructed the linear geodesic with NCEP pressure layers, velocity and gravity-radius adjustments. The same satellite ephemeris, correction constants and weather fields were retained. Timing differed from the sibling cruise table by under 0.0004 μs. An independent phase derivative and analytic relative velocity agree within 0.000001 Hz. Quadrupling the grid changes the reconstructed Doppler by under 0.00071 Hz. Those are numerical checks, separate from physical model uncertainty.
* A first accounting check confused terminal states with post-burst trajectories. Explicit unique-key assertions now distinguish both and separately track the bank variants. Two 2,048-case synthetic sets verify geometric inversion, deliberately broken associations, tolerance exits and interval boundaries.

## Reproduction and sources

Run sh verify.sh inside this folder with Python, NumPy, SciPy and pyproj. A clean clone of cbf861c reproduced RECEIPT.txt byte for byte. residuals.csv reports time in seconds relative to 19:00 UTC with model minus observation. Inputs include copies from pressureheight, pressureearly, pressurefuel, flowcurve, terminalpressure, terminalfootprint, routeweather and twocalls. The reference table contains the original 120-second rows for comparison after reconstruction. The fuel and water-contact calculations themselves were reused.

[The ATSB communications log](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf#page=40) supplies the late call records. The [published frequency model](https://phlconnect.ched.gov.ph/admin/uploads/add217938e07bb1fd8796e0315b88c10/2016BookBayesianMethodsInTheSearchForM.pdf#page=43) and the [call-epoch table](https://phlconnect.ched.gov.ph/admin/uploads/add217938e07bb1fd8796e0315b88c10/2016BookBayesianMethodsInTheSearchForM.pdf#page=101) motivate examining the final call epoch separately from the full burst sequence. See the adjacent [bias audit](../cbias/README.md) for the model limitations.
