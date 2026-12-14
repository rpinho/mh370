# One hertz changes which part of the arc passes

Private simulation check. A 13.235 km span on the sampled curve can look precise. Changing a shared correction by one hertz in either direction moves every passing sample at least 125 km from the original point. A tenth of a hertz is enough to exclude the original example. These are conditional fits to a curve already chosen to match the measurements.

| Added common correction (Hz) | Passing samples of 4,097 | Distance from original example (km) | Distance between extreme passing samples (km) |
|---:|---:|---:|---:|
|0|42|0–6.77|13.24|
|−0.1|41|7.11–20.07|12.96|
|+0.1|45|6.77–20.92|14.15|
|−1|23|136.87–144.26|7.39|
|+1|61|125.11–143.81|18.71|

[Plan](PLAN.md) 70154ba. Hold the first Hermite predicted delay at the example value. Solve the east branch for endpoint longitude on a latitude grid ±4° with 1/512° spacing. Keep the 145° turn of the local chart axes, displacement, velocities, first epoch 303.5 s, 8.027 s separation and [selected curve](../../markaltjoint/src/README.md) fixed. Use the same 71.1353163 Hz and additional 6 Hz on the first observation. Both timing calibrations and satellite models must pass. Timing alone accepts the entire chosen curve. Translating it 30 km east or west eliminates every timing match. An unmodified chart interpolator fails everywhere at these settings. Neither family passes the tighter ±13 Hz criterion.

The sampled end-to-end distances are geodesics. The 13.24 km result measures neither cross-arc width nor uncertainty in a flight location. The model assumes unchanged local trajectory orientation over the comparison and selects a favorable first time by construction. It leaves route history, physically possible forces, weather and coverage untested. The two ephemerides share source inputs. No independent measurement establishes the correction, startup behavior or interpolation. The prior frequency shuffle failure still applies. With no such measurement, using this apparent precision for site selection would be misleading.

[Results](run.log) and [distance check](validate.log). Both numerical roots agree, with direct WGS84 ECEF and velocity checks. The controls recovered all 4,096 synthetic locations and measurements, rejected 4,054 mismatched times, all reversed pairs, all disjoint time offsets and both sets of 4,096 transverse displacements. Those easy negatives give no rate for an already matched arc. Clean sibling replay reproduced all output hashes. Use sh replay.sh with pinned sibling inputs and the local environment. See [scan](scan.csv) for the full record. No aircraft identification or new survey evidence.
