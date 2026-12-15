# What changes at a constant pressure altitude?

At FL380, **the two fuel models disagree by 901–1,170 kg on the same track**. Holding geometric height fixed in the [earlier calculation](../southfuel/README.md) concealed how much the answer depends on the model. These eight tracks pass the later 58 μs timing screen for an assumed crossing at 37.75°S. The early timing and fuel screens together are sensitive to tiny changes in assumptions.

| Assumed end of powered cruise UTC | Smooth fit deficit, kg | Local interpolation deficit, kg |
|---|---:|---:|
| 00:13:29 | 564–1,153 | 1,448–2,293 |
| 00:15:29 | 776–1,369 | 1,671–2,519 |
| 00:17:29 | 987–1,585 | 1,896–2,745 |
| 00:19:29 | 1,195–1,800 | 2,120–2,971 |

At 00:17:29, reducing fuel flow by 3% allows the four R2 weather cases under the smooth fit and none under local interpolation. A 6% reduction admits all eight under the smooth fit and the four R2 cases under both methods. The [early timing check](../pressureearly/README.md) keeps the four R1 cases and rejects R2 by less than 0.005 μs on the first reading. Moving that limit from 29 to 29.01 μs would admit all four R2 cases. Neither the atmosphere nor the assumed starting position warrants that precision. These calculations give no basis for identifying an aircraft or excluding a crossing.

The [pressure reconstruction](../pressureheight/README.md) adjusts the sightline to the height of the 206 hPa surface in each weather field. We refit both turn shapes to meet the outgoing speed and direction, account for vertical motion, and integrate fuel backward at each cutoff. The [shared Boeing table](../fuelrange/REPORT.md) spans the 443–486 kt equivalent speeds. Its FL400 high-speed row has particularly steep curvature and the smooth fit underestimates fuel flow there by up to 5.75%. Neither method resolves this ambiguity. The assumed initial 33,524 kg is uncertain. The 3% and 6% changes are stresses, with no probability attached. Truncating powered flight leaves the final unpowered or partial-power path unmodeled. Earlier cutoffs have no independent observational support here.

Run `sh replay.sh` here with Python 3.12, NumPy, SciPy, pyproj and adjacent packages including pressureearly. [Signed margins](cost.csv) are negative for deficits. Columns 94, 97 and 103 denote percent fuel flow. Controls check 4,096 synthetic altitude, wind, speed, geometry and mass cases and mismatched pairs. The first coarse distance grid exceeded the 0.005 m/s speed tolerance. Quadrupling its density reduces maximum error to 0.0017 m/s, with the original assertion retained. Reducing the ten-second integration step to two seconds changes margins by less than 0.17 kg.
