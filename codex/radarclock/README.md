# Which clock fits the radar segment?

**The first three rows of Boeing’s fuel table lead to 18:01:48.51 UTC.** The [Australian DST Group, chapter 4](https://www.atsb.gov.au/sites/default/files/media/5733804/Bayesian_Methods_MH370_Search_3Dec2015.pdf#page=33) gives 18:01:49 for the end of regular ten-second reports. [Boeing’s narrative, p. 1](https://www.mot.gov.my/my/Laporan%20Siasatan%20Mh370/02-Appendices/Appendices%20Set%201%20-%207%20Appendices%201.1A%20to1.9A/Appendix-1.6E-Aircraft-Performance-Analysis-MH370-%289M-MRO%29.pdf#page=1) gives 18:01:19 and explicitly describes the resulting 20 min 53 s gap. The match supports testing the Australian clock separately. It cannot establish a typo. The two analyses may have selected different endpoints from related data.

## Reconstructing the times

Starting at the recorded sample time of 17:06:43, we divided each Boeing Table 3 distance by its true airspeed plus tailwind. The first three end at 18:01:37.87–18:01:59.19 if each printed quantity varies by half its last digit. These bounds assume along-track addition, no omitted interval, constant representative speed and the same definition of distance throughout. They cover printing precision only. Accumulating rounded decimal hours instead gives 18:02:05.80 and loses precision.

| Leg | Clock interval, seconds | Printed distance, NM | Implied mean ground speed, kt | Airspeed plus tailwind, kt | Distance excess at that speed, NM |
|---|---:|---:|---:|---:|---:|
| 4, Boeing | 1253 | 173.5 | 498.48 | 516 | 6.10 |
| 4, DST | 1223 | 173.5 | 510.71 | 516 | 1.80 |
| 5, either | 353.9 | 46.4 | 472.00 | 503 | 3.05 |

Only 1223 seconds rounds to the reported 0.34 hours among the two segment 4 choices. Even this is outside the 1207.78–1213.17 seconds implied by distance and speed under rounding. [Malaysia’s investigation](https://www.mot.gov.my/en/MH370%20Investigation%20Report/01-Report/MH370SafetyInvestigationReport.pdf#page=50) associates 516 kt with the final radar return and describes additional intermittent blips. It supplies no independent 516 kt average over this gap. A single speed cannot establish a leg average. The final 18:22:12 return and first satellite arc at 18:28:05.90 (Boeing Table 1) also cannot reproduce 0.092 h. All five speed-derived intervals combined end at 18:27:31.06. A shift to the internal boundary cannot repair the total.

## Mapped positions

We aligned 3,203 [Natural Earth coastline vertices](https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_coastline.zip) with yellow pixels in Boeing Figure 2, starting with an approximate local map scale. Around (337,421) and (144,350) beneath the pins in the 945×697 source, the affine, quadratic and cubic fits give **169.90, 171.93 and 172.08 NM** of WGS84 surface displacement. A ±2 pixel perturbation of each coordinate includes 173.5 NM within all three sampled ranges. The 90th percentile distances to nearby yellow pixels are 4.7–5.1 pixels. Some pixels are labels or tracks. The nearest-pixel fit can converge on a local minimum. These spread tests are illustrative. Pin positions and ground displacement cannot determine air distance, turns, or time.

As a separate stress test, a [secondary transcription](https://www.mh370search.com/2021/12/31/mh370-flight-path/comment-page-1/) puts a civil contact at 5.582566°N, 99.183389°E at 18:00:51. Advancing it at 480–540 knots on 275–305° bearings for 28 or 58 seconds, the WGS84 distances to the [working last-point proxy](../early_check/REPORT.md) span 175.70–176.30 and 171.20–172.44 NM respectively. Moving the proxy by up to five nautical miles permits examples on both sides of 173.5 in either case. The transcription and proxy are unverified here. No matching raw radar series was obtained. The result does not locate the aircraft.

## Replay

Run `sh replay.sh` with NumPy 2.5.5, SciPy 1.18.1 and pyproj 3.8.0. [Registered assumptions](PLAN.md) and [added comparison](POSITION.md). The [numerical output](result.txt) includes 4,096 synthetic timing recoveries, no matches for cyclic permutations or a 30-second injected timing error, and 4,096 simulated pin pairs per map with round-trip projection and shuffled comparisons. Synthetic controls test arithmetic. The optional extract.py records source hashes and regenerates points.npz from local copies of the appendix and coastline archive using PyMuPDF and PyShp. The replay only needs the derived points. Revisiting [earlier fuel calculations](../endurance/README.md) should propagate both clocks and vary the final leg separately.
