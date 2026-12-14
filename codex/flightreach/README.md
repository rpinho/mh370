# Having enough fuel and running out on time are different tests

**All eight scenarios can reach 00:17:29 UTC under the earlier Boeing-based calibration. Only four fit the estimated exhaustion time within 30 seconds under the cubic model. None does under the smooth model.** The test assumes the last engine stopped from lack of usable fuel. Satellite records do not directly time an engine failure.

The [ATSB reconstruction, Figure 6](https://www.atsb.gov.au/sites/default/files/2022-12/AE-2014-054_MH370-Definition%20of%20Underwater%20Search%20Areas_3Dec2015.pdf#page=15) estimates about one minute for auxiliary power and another minute for the satellite unit before the 00:19:29 log-on. We center on 120 seconds before 00:19:29.416 and try 90–150 and 60–180 seconds. Both are illustrative tolerances. The [older 220-second estimate](https://www.atsb.gov.au/sites/default/files/media/5668327/ae2014054_mh370__search_areas_30jul2015.pdf#page=38) is a historical comparison only.

| Fuel deducted at 18:28 | Cubic within 30 s | Smooth within 30 s | Cubic within 60 s | Smooth within 60 s |
|---|---:|---:|---:|---:|
| 0 kg | 4 | 0 | 4 | 0 |
| 70 kg | 4 | 0 | 4 | 2 |
| 150 kg | 0 | 4 | 0 | 4 |

Across **all deductions from 0 to 150 kg**, the two models never agree on a route running out within 30 seconds. Widening the tolerance to 60 seconds allows all four R1 weather cases under both laws with a single 100 kg deduction. This additional continuous sensitivity check followed the three planned amounts. The shared interval spans 84.5–122.8 kg. R2 needs at least 539 kg, beyond the illustrative range. These amounts represent possible unmodeled costs or lower usable starting stock. Actual climb cost remains unknown.

The [linked-flow intervals](windows.csv) at zero deduction span only 0.210–0.216 percentage points of the baseline flow multiplier for the one-minute window. Holding starting fuel fixed widens them to 0.268–0.280 points. The [earlier calibration](../fuelanchor/README.md) has larger [extrapolation sensitivity](../anchor_ref/README.md). A calibrated multiplier is a model choice. No measured transfer factor establishes any route.

## The main physical problem

The [ATSB fuel discussion](https://www.atsb.gov.au/sites/default/files/2022-12/AE-2014-054_MH370-Definition%20of%20Underwater%20Search%20Areas_3Dec2015.pdf#page=12) allows the first engine to stop up to 15 minutes earlier. Figure 6 indicates a single engine could not maintain altitude above 29,000 ft. These calculations require constant FL380 until final power loss. A substantial interval with one engine, for instance five or fifteen minutes, would require changing that trajectory. At the 15-minute extreme first flameout would precede the 00:11 transmission by roughly 8½ minutes. A ceiling does not imply immediate descent to it. This timing calculation cannot establish what happened during a transient. A useful next test would re-fit a descending single-engine segment against the 00:11 and final radio data. Per-tank fuel, generator timing, auxiliary fuel and transient thrust are unresolved. No impact site follows.

## Reproduction

Run `sh run.sh` in this folder beside the remaining private flight studies with Python 3.12, NumPy, SciPy and pyproj. [Plan](PLAN.md) · [Multiplier windows](windows.csv) · [Continuous deduction test](penalties.csv). Each lead column gives the rate multiplier for depletion at that many seconds before the first final burst. Higher rates give earlier exhaustion. Required 18:28 fuel is integrated backward on a two-second grid and interpolated at five multipliers. Each of the 576 roots is verified by an independent forward mass iteration using the same rates and tracks. The largest numerical residual was below 0.000002 kg. The 96 central roots reproduced the previous thresholds within 0.0000001. In a simplified constant-flow calibration all 4,096 planted cases passed, 150 randomly paired rates passed and no rates shifted by 0.01 passed. These checks address numerical implementation only. The windows do not refit the final descent, so even passing cases need trajectory checks.
