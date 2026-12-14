# Chart velocity consistency, fixed 1005 example

The planar velocity differs from the horizontal derivative of the projected motion. Correcting it changes predicted frequency by less than 0.016 Hz here. The example still passes its selected limits. The minimum frequency margin shrinks from 0.050 to 0.036 Hz. This modeling detail alone cannot rescue geographic precision given the much larger [sensitivity to the common offset](../../markarcctrl/src/README.md).

[Precommit](PLAN.md) c465dea. Use the frozen inputs from [the independent calculation](../../markaltref/src/README.md). The projected displacement is about 50 km. Differentiate the WGS84 geodesic mapping in the chart velocity direction at both epochs using ±0.01, ±0.05 and ±0.1 s. Use local ellipsoidal axes. Compare geodesic inverse and geocentric Cartesian differences, and test the spherical expression with radial parallel transport and transverse sinc scaling. These velocities assume the chart represents a tangent-plane map. If the chart velocities instead describe components in a moving local frame, the projection itself would have to change. Both satellite prescriptions share the same calibration. Apply each change consistently to the horizontal velocity and compensation, retaining the vertical component separately.

| Horizontal velocity convention | First frequency change (Hz) | Second change (Hz) | Minimum margin (Hz) |
|---|---:|---:|---:|
| Original chart | 0 | 0 | 0.0500 |
| Ellipsoid surface | −0.00876 | −0.00665 | 0.0412 |
| Ellipsoid including height | −0.01413 | −0.01588 | 0.0359 |
| Spherical diagnostic | −0.00878 | −0.00667 | 0.0412 |

[Checks](run.log) recovered all 4,096 injected changes within 0.001 m/s and rejected 4,094 shuffled velocities at a 1 m/s cutoff. Translated test disagreements were below 0.0000002 m/s. Central curvature check uses a locally linear input path and tests only map curvature. Clean sibling replay uses the frozen sources with sh replay.sh. The earlier shuffle failure and physical uncertainties remain. This is a private numerical check only.
