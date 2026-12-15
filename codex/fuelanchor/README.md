# How the fuel calibration changes the verdict

**All eight southern routes cover the fuel needed for cruise when calibrated to Boeing's earlier modeled legs. None does when calibrated to five minutes of recorded gross-weight change.** Neither calibration establishes actual fuel flow during the subsequent six hours.

For [the eight FL380 cruise cases](../pressurefuel/README.md) ending at 00:17:29 UTC, we solved for the multiplier on fuel flow that exactly uses the estimated fuel. The same multiplier was applied before and after 18:28 UTC in the linked cases. Lower multipliers use less fuel.

| Flow approximation | Required multiplier with linked starting fuel | Earlier Boeing model | Recorded gross weight |
|---|---:|---:|---:|
| Cubic inverse endurance | 0.9445–0.9577 | 0.9442 | 1.0082 |
| Global smooth | 0.9565–0.9686 | 0.9531 | 1.0520 |

With the earlier Boeing calibration the cubic model leaves just 18–656 kg and the smooth one 163–733 kg. A 70 kg illustrative climb allowance reduces the cubic passes to four. A 150 kg allowance still leaves all eight smooth cases passing. Calibrating to gross weight instead leaves deficits of 2,467–3,156 kg and 3,959–4,589 kg respectively. These margins cover powered flight to the chosen cutoff, without determining why engines would have stopped at that time.

## Why the estimates disagree

Boeing's 33,524 kg at 18:28 is itself a model output. Matching it by adjusting the earlier legs reproduces the fixed starting stock by construction. That same correction need not transfer from FL300 and FL350 to FL380. Two FL300 legs exceed table support at 502 and 510 knots. The cubic law extrapolates those values and the global approximation also goes beyond the calibrated range. The individual [leg multipliers](anchors.csv) differ. The modeled legs span 1.355 hours in the tabulated durations. They simplify maneuvers, temperature and flight-level changes.

The [two reported ACARS records](../fuelrange/REPORT.md) imply a fall in gross weight of about 581 kg and a fuel-field fall of 700 kg over the same five minutes. Rounding and possible dependencies between fields preclude treating these as independent flow observations. Propagating the fuel-field estimate also leaves all eight cases short. Neither a brief measurement nor the modeled earlier legs identify a reliable single correction for the flight. No location follows from the choice.

Run `sh run.sh` beside the other analysis directories. The [96 cases](roots.csv) include starting stock held fixed or computed forward from 43,800 kg at the earlier record, and three climb allowances. The calculations check each unscaled prediction against the prior fuel estimates and 4,096 synthetic roots against independent inversions with shuffled controls.
