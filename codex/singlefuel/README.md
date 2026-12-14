# Could an earlier engine failure reconcile the fuel clock?

**No tested descent met both the assumed thrust ceiling and the original 0–150 kg adjustment to starting fuel. The answer changes at 250 kg.** Six tested combinations then allow the nominal thrust screen and 18 allow the alternative. This larger allowance was tested after seeing the shortfall. A change of just 100 kg represents 0.3% of the assumed starting fuel. The estimates cannot rule out the aircraft’s path.

The [ATSB, Figure 6](https://www.atsb.gov.au/sites/default/files/2022-12/AE-2014-054_MH370-Definition%20of%20Underwater%20Search%20Areas_3Dec2015.pdf#page=15) describes a possible single-engine period of up to 15 minutes. One engine could not maintain flight above 29,000 ft. We kept the [hypothetical FL380 cruise](../pressurefuel/README.md) until the first shutdown, descended and required exhaustion at the [inferred final shutdown](../flightreach/README.md) at 00:17:29.416 UTC. Neither shutdown time was observed.

| Single-engine time | Cases | Nominal thrust and speed | Alternative thrust and speed | Fuel adjustment within 0–150 kg alone |
|---|---:|---:|---:|---:|
| 1 min | 480 | 12 | 36 | 0 |
| 5 min | 480 | 0 | 12 | 6 |
| 10 min | 480 | 0 | 0 | 32 |
| 15 min | 480 | 0 | 0 | 20 |

The lightest required deductions at 18:28 were 222.4 kg under nominal thrust and 203.1 kg under the alternative. These numbers represent unaccounted costs or less starting fuel than assumed. They depend on the [smooth model’s calibration](../fuelanchor/README.md). Fuel alone includes paths that violate force or speed limits and is provided for diagnosis only. The 1,920 cases reuse 320 trajectories across two drag choices and three assumed fuel efficiencies. Counts do not estimate probabilities.

## How the thrust assumption affects the result

A ceiling altitude does not give a thrust curve. We approximate the single-engine thrust limit at FL290 by the minimum level drag of each parabolic drag law. At other levels we scale that limit by pressure ratio or its square root. Both are deliberately simplified assumptions. Drag coefficients are (0.034, 0.051) and (0.024, 0.047). The aggregate smooth fuel law for level flight is multiplied by required thrust divided by level drag at the current airspeed, then by 0.8, 1 or 1.2. This extrapolation lacks direct single-engine validation. Negative thrust needs fail and are clipped to zero only for diagnostic fuel integration. Other screens require Mach at most 0.87 and calibrated airspeed at most 330 knots.

The initial 160 trajectories lose the first engine at full cruise speed and smoothly enter descent. All would require too much thrust at onset. An [additional 160](ADDENDUM.md) model initial slowing at 0.7 m/s² for six seconds then taper the deceleration to zero in the next six seconds. These supply every passing thrust case. Actual engine rundown, asymmetric flight, transient drag, separate tank levels, crossfeed, control response and idle fuel use remain unknown. A real aircraft might change its speed and trajectory very differently. This narrow family cannot establish impossibility.

The commanded pressure-altitude descent rates are 2, 4, 6, 8 or 10 m/s after 12 seconds of smooth onset. Descent tapers exponentially for the last 300 m above FL290. Horizontal velocity follows the previous ground profile or smoothly subtracts the initial airspeed excess over 420 knots over 180 seconds. No retargeting. Accelerations come from local east, north and vertical velocities with spatially interpolated winds, temperature and pressure levels. They approximate local flat-frame dynamics without rotation or curvature forces.

## Files

* [Plan](PLAN.md) and [additional deceleration](ADDENDUM.md). [Original states](states.csv) and [decelerating states](braking.csv) give position and local velocity in metres and seconds at 00:10:59.928 UTC. The 60 and 300 second trials still have both engines at that time. The rate column gives the commanded downward pressure-altitude speed.
* [Tests](tests.csv) join by id. d0 and d1 are required fuel deductions in kg for each early turn profile. Either suffices for the fuel flag. Peak and alternate are the largest ratios to the respective caps. Late and relaxed omit the first 12 seconds as a diagnostic. These trajectories still need a new terminal flight and radio test.
* Run `sh run.sh` next to the other private studies with Python 3.12, NumPy, SciPy and pyproj. The two-second pre-shutdown cruise matches the eight starting references within 0.0001 kg. Recalculating single-engine motion from one-second to half-second steps changes no classification and at most 0.079 kg in inferred deductions. Synthetic inversions recover 4,096 accelerations and 4,096 pressure heights with no shuffled matches. These checks cover numerical consistency only.
