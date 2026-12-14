# Could oscillator warm-up explain the 18:27 frequency gap?

**Yes, for some transient shapes. The available comparison cannot identify the right shape.** A decay curve based on a ground restart of this same aircraft brings 67 of 71 level paths within 7 Hz at every R1200 observation from 18:25:34 to 18:28:14. A straight interpolation of that history, rescaled in the same way, gives zero passes. Those 71 paths share radar, radio and endpoint inputs. These counts carry no probability interpretation.

The log-on request seven seconds earlier is incompatible with all 71 paths under positive, monotone warm-up. The measured first burst is 10–26 Hz **below** steady predictions. The acknowledgement is 105–121 Hz **above**. [Holland, pp. 5–6](https://arxiv.org/pdf/1702.02432#page=5) had already flagged this first reading for nonzero bit errors and weak signal. We show both treatments. The request used a different channel. The [next six readings](raw.txt) used the same R1200 channel, checked against the [ATSB communications log, pp. 39–40](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf#page=39).

## Same-aircraft comparison

[Holland Table II and Figure 8](https://arxiv.org/pdf/1702.02432#page=7) show six earlier 9M-MRO log-ons. Only the March 7 12:50 UTC restart, number 6, supplies nearby late-time measurements over several minutes. Its preceding outage lasted an estimated 228–288 min versus 20–78 min for 18:25. Figure 8 already accounts for the different Doppler compensation mode on the ground. We used the earlier ground history only. No earlier measurement in the 90-second region was available for it. Its apparent 61 Hz decline by about 156 seconds is much smaller than the required acknowledgement offset.

From the plotted point about 22 s after acknowledgement, the decline was about 20.5 Hz. An exponential through this and zero elapsed time, with 61 Hz initial offset, gives a time constant of 54.2 s. It matches the other selected ground points within 3 Hz. We retained this time constant but **set the amplitude from the observed flight acknowledgement minus each route’s predicted frequency**. Unscaled ground amplitudes cannot explain that acknowledgement. Extending this exponential backwards would imply 14.6–16.8 Hz extra in seven seconds, exceeding the 0–6 Hz reported early drop. Holding a short initial plateau or allowing a 0–6 Hz linear drop into the acknowledgement avoids this extrapolation, though neither restores the suspect first reading. A single smooth exponential over the entire sequence is unsupported.

| Diagnostic | Passing at ±7 Hz, out of 71 |
|---|---:|
| No warm-up after acknowledgement | 0 |
| Rescaled earlier ground history, straight interpolation | 0 |
| Rescaled ground history, shape-preserving cubic | 61 |
| Rescaled ground history, exponential | 67 |
| Fit acknowledgement and 18:27, then check 18:28 | 57 |
| Allow any positive exponential starting at acknowledgement, fitting all six | 71 |

Fitting only acknowledgement and 18:27 yields 41–62 s time constants. All fit those four observations. The final two were excluded from the frequency fit but previously known and used in flight modeling. Adopting the pressure-route frequency calculation instead of the connector approximation at 18:28 changes the 57 to 71. Tightening the exponential history comparison to ±5 Hz changes its 67 to eight. Across 4,096 illustrative marker and settling perturbations the pass counts span 8–67. Straight interpolation, shape-preserving cubic and exponential interpolation all fill the long gap between plotted measurements by assumption.

**No route is established.** The oscillator was not measured independently at these times. A maneuver, calibration or propagation error can also alter residuals. The comparison covers level paths only. The frequency tests leave all timing constraints unchanged. A decisive further test needs additional 9M-MRO restart records sampled around 90 seconds with independent motion and oscillator references.

## Replay

Run `sh replay.sh` using NumPy 2.5.5, SciPy 1.18.1 and pyproj 3.8.0. [Initial plan](PLAN.md), [template choices and pixel transcription](COMPARISON.md), [full results](results.txt) and [route details](routes.csv). The ground markers use the embedded 1200×900 image in the paper, SHA-256 of the source PDF c76dd9f1b6c341e99d95c68002202aad7ba6797eb1f1b343f00468235cd22821. The late ground points give an approximate reference level. No raw previous-flight files are in this analysis. The [input hashes](inputs.txt) reference the clocklink source and prepare.py filters level cases only. The optional raw.py requires PyMuPDF and the original ATSB file.

Exponential feasibility uses simultaneous bounds on log amplitude and inverse decay time. Pair inequalities agree with a separate linear program. All 4,096 synthetic histories passed and all cyclic shifts failed. Random permutations passed in 78 cases, as nearby readings can exchange positions. A namespace collision initially interrupted the CSV export. The replay now checks all 71 records and positive ordered limits.
