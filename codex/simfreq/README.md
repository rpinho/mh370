# Timing matters more than the size of the drop

Five of ten archived simulator traces can produce a change at least as large as the 184 Hz observed drop. **Only three satisfy both absolute frequency and timing checks anywhere on our broad grid.** All the passing examples have less than 37 seconds from the second message to the last recorded point. We aligned each pair freely anywhere in each record. The records end above sea level, and the actual seventh arc corresponds to a particular event in the simulation. These are deliberately generous tests of compatibility.

| Case | Allowed first time in simulation file, s | Most recorded time left after second signal, s | Passes tighter comparison |
|---|---:|---:|---|
| 3 | 543.50–550.375 | 25.473 | No |
| 4 | 408.25–409.25 | 36.723 | No |
| 5 | 1866.375–1873.875 | 16.598 | Yes, with restart offset |

The endpoints bound sampled matches. Intermediate times need not pass. Case 5 fits the tighter test across all 16 sampled latitudes under some settings. A fit alone cannot choose a latitude. None of the models provides support for the extra 557 seconds of flight required by the [selected scenarios](../edgeprior/README.md). Neither these simulations nor their truncated ends establish an impact time.

## Checks

The [satellite observations](../warmref/raw.txt) are 182 Hz and −2 Hz, 8.027 seconds apart. I used the earlierarc link model and the [two timing calibrations](../terminalpressure/screen.py) with a common −38 Hz correction. With independent ±13 Hz errors, the modeled drop must be 158–210 Hz if no restart occurred. Allowing a restart excess of 17–130 Hz at acknowledgement and 0–6 Hz more at request widens the minimum to 152 Hz. This is only a necessary condition. The tighter test halves the noise and time tolerances.

* In the [nominal comparison](main.txt) at 37.75°S with the first timing fixed to 18,400 μs, no rotation or bias change, cases 3 and 5 pass with restart. The same two cases pass using two- or four-second centered differences or a cubic spline. No tight case passes there. Columns are case, tested starts, maximum drop, starts within 152–210 Hz, then counts passing ordinary cold, ordinary restart, tight cold and tight restart. Cold denotes zero additional drift.
* The [expanded grid](rotations.csv) rotates the X-east, Y-north local displacements and velocities every 30°. It samples integer latitudes 25–39°S plus 37.75°S, initial timing 18,360–18,440 μs by 20, common bias −10/0/+10 Hz and clocks every 0.125 s. Only the two-second centered velocity version was used across the full grid. We take the recorded altitude literally as geometric height and approximate displacement by WGS84 surface travel. Repositioning and rotating traces does not preserve the original wind and airspeed conditions. These samples are correlated fits, with no selection probabilities.
* An initial optimization applied the nominal frequency gate before changing timing. This lost 73 of 574 selected witness examples, including two whole parameter rows. The [revised sweep](sweep.py) recomputes the gate at every timing. The [regression](test.py) checks those witnesses, all case counts via file hashes, and verifies the three-dimensional frequency calculation at 4,096 points per epoch to within 0.00001 Hz with a different coordinate transform and satellite derivative. Identical link assumptions remain. All 8,192 injected positives passed. All 16,384 reversed and displaced pairs failed. Random swaps retain compatible corrections frequently, so passing pairs alone are weak evidence.

Run `sh replay.sh` offline with Python, NumPy, SciPy and pyproj. [Plan](PLAN.md) · [Correction](EXTEND.md) · [Controls](test.txt) · [Simulator archive via Victor Iannello](https://mh370.radiantphysics.com/2018/08/19/end-of-flight-simulations-of-mh370/) · [ATSB search and debris update](https://www.atsb.gov.au/sites/default/files/media/5773389/ae-2014-054_mh370-search-and-debris-update_aug2017.pdf#page=11). Private research only.
