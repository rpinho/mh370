# The closest radar measurements came too late

Private check, 13 December 2026. Two ocean reconstructions carry a hypothetical floating object about 150 km apart by March 23. **The simulated separation was already 61 km by March 14, before the first retained altimeter measurement within 100 km of either moving position.** Sea surface height observations later favor BRAN in one comparison. They cannot determine which route was taken or whether anything at the surface originated at FD0078.

## Evidence and counterexamples

We checked [NOAA RADS](https://www.star.nesdis.noaa.gov/pub/sod/lsa/rads/data/) along-track radar altimeter records from Jason-2, SARAL and CryoSat-2 between March 8, 2014 at 00:20 and March 23 at 04:00 UTC. The [first retained close pass](inventory.csv) was Jason-2 on March 14 at 10:06, 69.5 km from FD0078 and 92.9 km from the contemporaneous BRAN particle. Nothing in this sample came within 100 km of the HYCOM particle until March 15. The closest single observation to FD0078 was [CryoSat-2 pass 747](https://www.star.nesdis.noaa.gov/pub/sod/lsa/rads/data/c2/a/c051/c2p0747c051.nc) on March 22 at 00:22:49, 6.81 km away. The March 16 SARAL pass approached within 12 km geometrically but the closest retained sample was 26.2 km away after quality cuts.

| Profile center and allowed offset | Passes | HYCOM height error | BRAN height error | BRAN wins |
|---|---:|---:|---:|---:|
| Fixed site, ≤200 km | 18 | 3.38 cm | 3.35 cm | 10 |
| Fixed site, ≤100 km | 8 | 3.86 cm | 3.87 cm | 5 |
| HYCOM path, ≤100 km | 9 | 4.87 cm | 3.40 cm | 7 |
| BRAN path, ≤100 km | 7 | 4.53 cm | 3.92 cm | 5 |
| HYCOM path, ≤100 km, maximum gap ≤30 km | 6 | 4.57 cm | 2.38 cm | 6 |

Values are simple means of per-pass centered height RMSE. Profiles extend up to 100 km each way along track and stay within 200 km of their reference. The same observation can enter several rows. At the fixed site, removing a single pass can reverse the mean comparison. Near HYCOM's path the advantage for BRAN survives dropping any one pass or one mission, across several choices of mean height reference, but the broadest 150 km window within 200 km gives BRAN only 7/20 wins. Near BRAN's path, shortening the window to 50 km within 100 km changes 5/7 to 1/6. All six low-gap comparisons near HYCOM in the last row occurred March 19–22. They describe a late patch of ocean.

**Shared inputs prevent an independent verdict.** [BRAN2023's official assimilation metadata](https://geonetwork.nci.org.au/geonetwork/srv/api/records/f3791_5322_2035_3330/formatters/xml) explicitly lists RADS4 for sea-level anomaly. [HYCOM's archive](https://www.hycom.org/dataserver/gofs-3pt1/reanalysis) describes assimilation of satellite altimeter observations. The later NOAA reprocessing is not proof of independence of the measurements themselves. Which passes were used is unresolved. Checking the [JASADCP shipboard velocity inventory](https://uhslc.soest.hawaii.edu/sadcp/INVNTORY/total.inv) found 15 overlapping ship/instrument entries and none here. That inventory is incomplete.

## Do height differences explain the model split?

Along the two separate simulated paths the projected difference in modeled currents integrates to 143.8 km, plus 6.5 km from sampling the same wind field at different locations. The endpoint gap is 150.06 km. A geostrophic velocity estimate from each model's sea level gives 157.3 km for the current term using a 30 km differencing radius. The estimate ranges from 160.4 to 86.9 km over radii 5–100 km. Slope differences are large enough to matter, but the choice of smoothing scale matters too. This accounting samples the original paths, without re-integrating a counterfactual model.

A radar pass measures only one slope component. The 18 fixed-site profiles imply average absolute geostrophic errors of 2.33 cm/s for HYCOM and 3.44 cm/s for BRAN. Substituting the actual model velocities for each model's geostrophic approximation reverses the ordering to 9.28 vs 4.95 cm/s. That comparison confounds ageostrophic physics and mismatch in depth, temporal filtering, dynamic atmospheric corrections and spatial sampling. The two Jason-2 repeat tracks split on centered height-change errors. The test does not validate either velocity model.

See [methods](METHODS.md), [score windows](score.csv), [timing](timing.csv), [track samples](inventory.csv), [profile results](profiles.csv), [slope attribution](breakdown.csv) and [repeat profiles](repeat.csv). No external publication.
