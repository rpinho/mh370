# Which way did the test flaperon move?

Private MH370 methods check, 13 December 2026. The [original CSIRO deployment animation](https://web.archive.org/web/20221129122624id_/http://www.marine.csiro.au/~griffin/MH370/fieldwork/February08/d12p2map1.mp4) resolves one ambiguity. **In this field demonstration, only the extra velocity turns 20° left.** The resulting simulated total motion relative to the water turns about 10°. The measured flaperon moved differently from both simulated paths. There is no validated ranking of crash sites here.

## The filmed comparison

The [report](https://www.atsb.gov.au/sites/default/files/2024-02/mh370_ocean_driftii_final.pdf#page=17) tested a cut-down Boeing 777 flaperon, a replica and six buoys in coastal Tasmania. These were experiments with substitute hardware. On February 8, 2017 the second deployment had the strongest winds. In the linked animation computer-generated cyan points represent two predictions based on the same near-surface current. One adds 1.2% of the wind. The other also adds 10 cm/s. Actual buoy and flaperon positions appear in other colors.

For the 37.5 minutes with all six buoys and the genuine unit in color, subtracting the displacements of the two simulated points isolates a 9.53 cm/s contribution, 19.25° left of the wind inferred from the baseline prediction minus the average drogued velocity. The simulated combined leeway pointed 9.59° left. Integrating the independent wind arrows gave a mismatch of **0.18 cm/s** if only the increment turns, **3.17 cm/s** if the whole vector turns. Using just the inferred mean direction gave 0.48 vs 3.57. The earlier and later subwindows both favor an incremental turn. This supports the interpretation of the caption to Fig. 3.1 for the field demo. We have no ocean code to verify that its implementation was identical.

The simulated flaperon velocity missed the observed velocity by 5.74 cm/s, about 129 m over this short window. The baseline alone missed the average undrogued buoy velocity by 5.16 cm/s. Subtracting those two error vectors leaves only 2.20 cm/s. A poor baseline can easily overwhelm a useful correction. The real flaperon minus the undrogued group was 11.73 cm/s and 18.48° left of the inferred wind. That average conceals a 34.2° to 6.1° swing across subwindows. Leaving one of three red buoys and one of three drogued references out gives ranges 24.8–40.3° and −0.7–13.0°. Shared biases, timing, center errors, spatial gradients and wave memory remain. These two subwindows are descriptive.

## What the seven deployments support

Approximate digitization of [Fig. 2.3.1](https://www.atsb.gov.au/sites/default/files/2024-02/mh370_ocean_driftii_final.pdf#page=17) includes **14 half-deployments on just three days**. The 16° quoted by CSIRO describes the flaperon's total leeway angle relative to the undrogued buoys. The digitized bottom panel gives 16.28°. Neither this nor the 10 cm/s scalar speed difference alone specifies the extra velocity vector. The mean of the reconstructed differences between vectors is 8.08 cm/s at 25.32° left of downwind. Day means are 9.81 at 23.72°, 9.93 at 25.15°, 5.71 at 27.34°. That weak third day has all six low winds. No other day spans that wind range. Distinguishing a low-speed taper from a day effect is impossible with these observations alone.

| Assumed baseline and correction | Vector RMSE, cm/s | Excluding 4 ambiguous rows |
|---|---:|---:|
| Measured undrogued only | 8.92 | 9.55 |
| Measured, add 10 cm/s at 10° left of wind | 4.86 | 4.91 |
| Measured, add 10 cm/s at 20° left of wind | 4.31 | 4.46 |
| Measured + 10 cm/s downwind, turn both 20° | 4.98 | 5.23 |
| Measured magnitude + 10, turn 20° from buoy | 5.33 | 5.77 |
| 1.2% wind, add 10 cm/s at 10° | 4.71 | 5.19 |
| 1.2% wind, add 10 cm/s at 20° | 4.68 | 5.26 |
| 1.2% wind + 10 cm/s, turn both 20° | 5.58 | 6.25 |
| Simultaneous replica | 3.63 | 3.82 |

With a measured baseline, 20° beats 10° on 12 of 14 segments and every day. With a modeled wind baseline that becomes 7 of 14, and just a 5.22% decrease in the baseline multiplier flips the pooled ordering. Dropping four questionable rows also flips it. The replica matches well overall but fares poorly in the sole high-wind deployment (7.23 cm/s versus 3.45 for a 20° increment plus measured baseline). Neither the model comparison nor leave-day-out sensitivities are independent field validation. The coefficients came from this study, and several measurements share the same wind, water reference and object.

The highest-value test would use withheld simultaneous, time-tagged wave, current, wind and GPS records from multiple sites and days spanning similar winds, including other high-wind deployments and a flaperon with documented trim and buoyancy. Establish whether estimates of Stokes drift offshore can replace the measured buoy velocity before interpreting modeled origins. This test supplies no evidence of a debris contact or a new location.

See [methods](methods.md), [source and replay](sources.md), [panel scores](panels.txt), [animation scores](movie.txt).
