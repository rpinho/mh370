# Independent weather and flight audit

**The numerical replay supports the corrected calculations. A timing fit alone still allows an impossible turn.** The clearest counterexample is the 250 hPa NCEP/NCAR constant true track to A. Fitting four later bursts gives 27.19 μs RMS. Extending that path back to 18:40 would require an average of at least 1,007 kt after allowing 10 nautical miles of radar uncertainty. Constraining the early connection raises the RMS to 212.83 μs, then 231.65 μs with the 18:28 waypoint. Even that last fit leaves too little room to turn.

All comparisons below hold the terminal examples fixed. The control name refers to the 36.0°S first-burst latitude. Its modeled landing is 36.325°S. Each calculation tests a particular history. None eliminates an impact location.

## Timing and early reach

| NCEP/NCAR 250 hPa | Four-burst RMS, μs | Minimum kt to 18:40 with 10 NM margin | RMS after enforcing radar, μs | RMS after also enforcing 18:28 timing, μs | Turn slack at 3°/s, NM |
|---|---:|---:|---:|---:|---:|
| A, fixed track | 27.19 | 1,007 | 212.83 | 231.65 | −2.57 |
| Control 36, fixed track | 32.00 | 654 | 56.11 | 58.30 | −3.19 |
| A, fixed heading | 75.06 | 463 | 75.06 | 75.06 | +10.21 |
| Control 36, fixed heading | 72.18 | 454 | 72.18 | 72.18 | +13.99 |

The radar-only limit uses 18:22:12 to 18:40:00, 1,068 s. The additional waypoint test splits 1,066 s at 18:28:14.904 and ends at the 18:39:58 reference call. It allows a 10 NM initial location offset and a 550 kt cap. Longitude and latitude are east and north positive. NM means 1,852 m.

**Negative turn slack** means even an optimistic upper bound on distance in the required direction comes up short. This stronger test assumes an instantaneous cap of 550 kt and an Earth-fixed direction-change cap of 3°/s. An average speed limit alone cannot impose that condition. At the fixed signal height of 11,470 m, the bound allows any substitute 18:28 waypoint within the initial speed and timing envelope. Positive slack is inconclusive. Dropping the altitude assumption and using the radar position alone leaves A’s track inconclusive at 3°/s and excludes the control track by 2.54 NM. With a 1°/s cap, radar alone gives shortfalls of 5.50 and 9.55 NM. See METHOD.md for the bound and alternate controls.

The published 12,500 μs observation nine seconds before the fitted 12,480 μs burst supplies another check. Both track examples above sit at −58 μs on the second burst. At fixed height, even moving the full nine seconds directly along the satellite line of sight bounds the first residual at **−61.17 μs or lower**. That fails the same ±58 μs rule by a small amount. This rule is a diagnostic, with correlated and quantized timing errors.

## A separate continuous-turn test

The later smooth trajectories refit the endpoints. An independent forward integration of their initial connecting legs reproduced all eight closure distances within 0.001 m. Following the reported 285° ground track and 516 kt from the radar point gives −152, −112, −116, −151 and −139 μs at the five R1200 bursts from 18:27:03.905 to 18:28:14.904. The turn starts later, so these residuals share a cause. Substituting the alternative 18:28:06 start gives −12.07 μs on the final burst and leaves the preceding leg untested. Connecting the two reported starts alone takes at least 49.09 NM in 354 s, or 499.25 kt.

## Audit limits and replay

The first transition sensitivity run repeatedly used 900 s because an imported function shadowed the module. The project corrected this before the frozen replay. The new A track RMS values are 212.53, 212.83 and 213.89 μs at 300, 900 and 1,800 seconds. Independent integration of 108 frozen histories reproduced RMS timing within 0.0002 μs and the modeled frequency summaries within 0.000002 Hz. The largest reach discrepancy was 39 m on an original coarse replay and 0.10 m on the constrained ones. Agreement checks arithmetic. Replaying the seven rounded [Ashton et al., Table 9](https://doi.org/10.1017/S037346331400068X) reference cases from 18:39 to 00:11 instead gave differences up to 1.33 Hz. An unmodeled vertical speed of 100 ft/min at the early call alone would contribute about 2.3 Hz. Weather levels are sensitivity proxies at fixed signal height. The two reanalyses share inputs. Fitting trajectories does not test fuel endurance or identify a unique route.

The [communications log, pp. 39–42](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf#page=39) gives the early signals. The assessment uses the project's rounded 18:39:58 call epoch and 88 Hz representative value and its 29 individual later call samples. Execute `shasum -a 256 -c SHA256SUMS`, then `python3 audit.py`, `python3 projection.py`, `python3 smooth.py` and `python3 verify.py` with NumPy and pyproj. The frozen inputs suffice offline. The optional freeze.py refreshes inputs only inside the original project.
