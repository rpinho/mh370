# FNCM underway transect and BRAN2023 collocation

Private independent audit, 2026-12-14 UTC. Plan frozen before collocation. Inputs limited to the assigned first-bin extract and eight DODS slices (manifest.sha256). All velocities in m/s. No external attribution of error or inference about debris trajectories.

**The local east component differs strongly. It cannot be attributed uniquely to the model.** The difference is present elsewhere along the same transect. A two-parameter instrument correction estimated outside the local segment nearly removes its mean, but the correction extrapolates poorly across the local turn. Without a reciprocal transect, calibrated heading and speed data or independent same-depth velocities, attribution is unresolved.

## Results

| Scope | Profiles | Observed E,N | Model E,N | Observed minus model E,N | E,N sign agreement | Vector RMSE |
| --- | ---: | --- | --- | --- | --- | ---: |
| Local strict wet | 154 | −0.117, +0.214 | +0.037, +0.176 | −0.154, +0.038 | 3/154, 149/154 | 0.195 |
| Rest | 734 | −0.126, +0.166 | +0.154, +0.146 | −0.279, +0.020 | 274/734, 665/734 | 0.415 |
| Local nearest wet | 173 | −0.118, +0.209 | +0.036, +0.160 | −0.154, +0.049 | 3/173, 168/173 | 0.198 |

154 of 173 local profiles have complete interpolation corners, Dec 3 03:30:47–10:14:53 UTC. The 19 rejected profiles are at the end nearest shore, starting 10:16:54. All eight hourly block means have opposite east signs and matching north signs. Averaging blocks equally yields residual −0.155,+0.046. Leaving out any one local hour gives east −0.160 to −0.147 and north +0.030 to +0.058. Removing immediately repeated velocities gives −0.154,+0.040. At a 0.02 absolute threshold on both observed and modeled components, east matches 2/147 and north 147/151. At 0.05 east has zero eligible local pairs. The east sign comparison is sensitive to the model's weak eastward velocity.

At 2.5 m the east residual on the same support becomes −0.191. Using only the 48.455 or 56.718 m model level gives −0.155 or −0.152. Holding the model at the calendar day's noon gives −0.164. Moving model time by −24, −12, +12 and +24 hours gives −0.109, −0.127, −0.166 and −0.169. At −24 h the modeled mean eastward component is −0.008, so the average sign switches while the residual persists. Nonlocal east residual spans −0.289 to −0.261 across the same four timing shifts. North is more variable between hours and can reverse its discrepancy in individual blocks. These are spatial transect pairs with serial dependence, not 154 independent replications.

Flipping the model east sign improves local hourly RMSE (0.178 to 0.120) but worsens nonlocal RMSE (0.400 to 0.453), and worsens nonlocal demeaned hourly RMSE (0.292 to 0.452). Hourly east/north correlations are approximately 0.00/0.33 local and 0.69/0.85 elsewhere. One of seven nonzero local cyclic hourly shifts even improves RMSE, compared with zero of forty nonlocal shifts. There is little evidence of resolved hourly variation in the short local segment. These data do not support a blanket sign change.

## Instrument sensitivity

Ground track S comes from centered adjacent WGS84 position differences using all available navigation fixes before screening. It is only a proxy for heading. The right-hand component of a vector (E,N) is (N,−E) in the rotated basis. A fixed along-only offset of −0.185 or right-only offset of −0.342 would zero the local mean east residual. ±0.10 on either axis alone cannot do so. Fitting both together to the local segment gives −0.118 along and −0.097 right, an in-sample diagnostic. Fitting a speed-proportional error to nonlocal profiles gives coefficients −0.0386 along and −0.0326 right. Applying those to local ground speeds leaves +0.012,+0.006 and reduces RMSE to 0.128. Fitting those coefficients on overlapping six-hour UTC training blocks instead yields corrected local east means from −0.150 to +0.169.

The more physical sensitivity equation is **O = S + K(T − S)** for observed O, true T, ground velocity S and gain times clockwise rotation K. Assuming the model P is true outside the local segment, fit O−P = (I−K)(S−P) by least squares. Invert K on the held-out segment to estimate T. An angle-only correction of +5.66° would zero the mean east error but leave north −0.255. A gain-only factor of 1.0533 would zero east but leave north +0.110. Both mean components can be zeroed locally with +1.766° and 1.03777. The all-nonlocal fit yields +1.888° and 1.03948, leaving local mean +0.008,−0.004 and RMSE 0.123. Its heading-only variant leaves −0.106,−0.061. Fitting on Dec 1, 2 or the Dec 3 nonlocal prefix separately gives gains 1.0090, 1.0650 and 0.9933 and corrected east −0.085, +0.080 and −0.126 respectively. These fits absorb true ocean differences, including subdaily variability absent from daily model fields. No instrument correction is recommended. In bias.csv, angles refer to the additive ground-motion sensitivity, distinct from K in transfer.csv.

## Exploratory check using the turn

The local ground course turns from about 55° to 115° around 09:30–09:42 UTC. In the 20 minutes immediately before and after that interval, group centres are 5.10 km and 31.45 minutes apart (9 and 10 profiles). The nonlocal K fit predicts a residual jump of +0.084,+0.134 if true-minus-model velocity is unchanged. The actual jump is +0.001,+0.009. This discrepancy would require a true-minus-model change of 0.145 m/s in the instrument-corrected frame. Using 10–30 minute windows and navigation half-windows of 1–6 minutes gives required changes of 0.114–0.168 m/s. In 138 overlapping local pseudo-turns with <5° course change, 18 adjusted jumps meet or exceed 0.145 m/s. Their median separation was 6.64 km. These are dependent diagnostics, not a calibrated probability. The uniform-discrepancy assumption is consequential. The turn does not rule out a combination of instrument bias and unresolved currents.

## Replay

The local flag is used exactly as supplied. All three QC fields must be 1, matching good=1. Require 52.34 m within 0.0001 m and Dec 1–3 UTC. BRAN2023 DODS arrays are big-endian sign-extended 16-bit packed values in 32-bit XDR words, repeated counts and 64-bit axes checked. Scale 0.0003051851, missing −32768 and origin 1979-01-01 were supplied; they are not independently encoded in these slices. November and December noon stamps, U/V coordinate equality and vertical brackets are checked. Four-dimensional interpolation is linear between times and depths and bilinear in lat/lon. No partial-corner renormalization. Nearest-wet sensitivity uses the nearest grid point valid across both levels, components and months in a local equirectangular metric.

Run from this folder against the original private inputs.

    git clone -q . ../check
    cd ../check
    ./replay.sh
    git status --porcelain

Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1, pyproj 3.8.0. Independent 16-corner interpolation agrees on 907 collocations and 8,192 random points. Controls cover affine fields, missing corners, 8,192 injected ship-frame errors and orientation scrambles plus 8,192 separate gain/rotation injections. paired.csv and blocks.csv contain raw paired values and block means. tests.csv includes timing and additive offset sensitivities. segments.csv and transfer.csv hold transfer fits. turn.csv and jump.csv record the turn checks. The input files give no independent absolute calibration or cross-track instrument metadata.
