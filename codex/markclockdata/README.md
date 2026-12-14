# Can predeparture bursts calibrate a common frequency correction?

**The released 9M-MRO log cannot establish 0.05 Hz precision for the final pair's common correction.** There are no predeparture R600 log-on requests, no predeparture R traffic on the final channel unit, and only one pre-pushback same-class R pair within 0.25 s of the final lag. Even before pushback, two otherwise similar 6.5 s pairs have means 2.5 Hz apart. This is a selected extreme within one short run. Its cause is unresolved. This check does not establish any oscillator error floor, a probability distribution or a corrected final reading.

## Direct comparison

The [signalling log](../../markstartup15/src/raw/log.pdf), pp. 8, 9, 11 and 12, shows four Eleven Octet User Data rows on IOR-R1200-0-36D3, unit 8. These come from the same 37 s run, with identical spacing between members of each pair.

| 7 March 2014 UTC | Second reception UTC | BFO, Hz | Mean, Hz |
|---|---|---:|---:|
| 16:06:46.906 | 16:06:53.406 | 86, 87 | 86.5 |
| 16:06:59.406 | 16:07:05.906 | 89, 89 | 89.0 |

This was the largest discrepancy among **62** comparisons of two nonoverlapping 6–10 s pairs with the same message class in that train. The comparisons reuse many records. The dedicated [contrast](CONTRAST.md) was added after the initial census identified the train, before computing the contrasts. All four records are [rows](messages.csv) 34, 38, 42, 47 counting from 1 after the header. Independent enumeration gave the same result. Dropping any one row leaves some same-class comparison differing by at least 1.5 Hz before detrending. This need not be the same comparison. [All contrasts](contrasts.csv) and [audit](audit.log).

Hold the aircraft at KLIA and subtract only nominal geometric uplink and downlink Doppler changes at the printed frequencies. Three illustrative smooth satellite trajectories give differences of 2.452, 2.423 and 2.433 Hz for those two means. Even allowing 0.5 Hz rounding per record in either direction leaves more than 1.42 Hz between the means in those calculations. Unknown network correction, unmodelled movement, thermal changes, channel behavior and receiver estimation remain in the differences. These are **observed repeatability checks conditional on geometry**. The release omits the independent frequency references, compensation state and per-row quality needed to allocate the differences to specific causes.

## How many usable pairs?

Use the earlier of 16:27:31 and 16:27:37 UTC for the pushback clearance request. Both appear in the [Malaysian investigation](../../flapregistry/raw/report.pdf), PDF pages 332 and 47, and give the same sample. This is a stationary proxy. It does not prove immobility or stable oscillator state. [Holland](../../markstartup15/src/raw/holland.pdf), p. 1, places departure at 16:41:43. No received rows occur between 16:29:52.406 and that time. Separate potentially moving observations after the request from the primary sample.

The stationary proxy contains 48 R1200 and 27 T1200 rows. Count unordered pairs separated by 6–10 s inclusive. Same channel requires the entire identifier and unit. Same class additionally requires the same SU type or leading message code. Nonoverlap means the second interval starts strictly after the first ends. It does not ensure independence. Absolute changes are between printed integers. The signed direction is later minus earlier.

| R1200 comparison | Pairs | Maximum nonoverlapping | Absolute change >1 Hz |
|---|---:|---:|---:|
| Before pushback, same channel | 57 | 11 | 16 |
| Also same class | 25 | 7 | 7 |
| Exclude first minute, same channel | 54 | 9 | 14 |
| Exclude first minute, also same class | 24 | 6 | 6 |
| From 16:06, also same class | 23 | 5 | 6 |
| Exclude first minute, same class, thin equal runs | 6 | 4 | 2 |

The first interval begins with an acknowledgement 0x15 whose preceding request is missing. Its 0x62 readings move 104 to 85 Hz over 9.5 s. Retain it, then show the effect of excluding that whole train. After the first minute the same-class 6–10 s changes run from −3 to +2 Hz, median absolute change 1 Hz, four ties. Restricting to 8.027 ±0.250 s leaves one such pair, 87 to 86 Hz at 16:01:20.906 and 16:01:28.906. One other 7.991 s pair crosses classes. The 27-record train supplies 49 of the 54 post-first-minute same-channel pairs, only five nonoverlapping. On p. 8, 86 to 88 Hz in 0.5 s occurs even within Eleven Octet messages. Across classes, 90 to 86 in 0.490 s requires at least 6.12 Hz/s somewhere if a continuous signal and nearest-integer rounding alone explain it. A discrete estimator change remains possible.

[All qualifying and shorter pairs](pairs.csv) include separate groups by phase, channel family and message class. [Summary](summaries.csv) uses inclusive same-channel counts, a nested same-code subset and separate changed-channel counts. A train splits after a gap greater than 30 s in that channel. No same-time same-channel duplicates were found. Two distinct voice channels at 18:39:57.360 share a timestamp. Dropping Subsequent Signalling Unit messages changes T counts and leaves the R sample unchanged. Thinning keeps only the first logged value of each consecutive equal-frequency run per channel train. Neither identifies actual burst boundaries.

After the first minute 20 of 36 adjacent same-channel R epochs have identical BFO. Shuffling BFOs within trains gives 14.09 on average, with 92 of 8,192 permutations at least as high. All pre-pushback T trains yield 18/23 ties versus 11.86 on average. The diagnostic can reflect smooth motion, shared estimation windows, grouped signalling or channel persistence. It precludes treating the printed sample size as independent replication without further evidence.

## Applicability and provenance

- Seven pre-pushback R contrasts cross the single change from 36D3 unit 8 to 36E3 unit 11 near 16:07. Every change is −3 or −4 Hz, but there is only one nonoverlapping comparison. Time and receiver change are confounded. Extending to 16:30 adds six R rows and one further changed-channel 8.000 s pair, 96 to 87 Hz. The possibly moving records cannot calibrate receiver offsets.
- The only in-flight R600 to R1200 matches are the two already examined in [the startup study](../../markstartup15/src/README.md). Unit 8 to 4 at 18:25 has a disputed request, and unit 10 to 10 at 00:19 is the target itself. The three other within-channel R pairs are in two groups around 16:56 and 18:28 with unknown dynamics. No independent restart calibration is available.
- [Ashton et al.](../../markstartup15/src/raw/inmarsat.pdf), Tables 2–5, provide the geometry and calibration example. All 17 Table 3 timings match the released R log by nearest second and BTO. The log contains 37 more R rows before 16:30, from 16:01 and 16:06–07. The timing subset does not document a frequency quality filter. Table 5's 88 Hz at nominal 16:30 equals the average of the last two R readings (87 and 89). No single 16:30 RX row exists. This equality does not identify the authors' averaging rule. Table 4 velocities reproduce −6.099 and −84.591 Hz, which round to the Table 5 Dopplers. Table 6's voice counts (51 and 29), ranges and rounded means are recovered independently.
- [Stationary sensitivity](contrast.log) uses quadratic and cubic least-squares fits to seven printed five-minute satellite positions, and constant acceleration back-extrapolated from 16:30 and 16:45 velocities. Maximum modeled geometric changes over tested same-channel short R pairs are 0.037, 0.075 and 0.052 Hz. Uniform independent ±50 m coordinate perturbations in 8,192 trials push tested maxima to 0.076 and 0.305 Hz for the polynomials. Neither sampling nor fitting bounds instantaneous motion. Using the paper's nominal link frequencies holds actual channel effects outside the calculation. Satellite and ground frequency-control corrections were not observed. The logged channel unit is a ground-system identifier, not a terminal serial number.

## What the integer values permit

With unrounded known baselines b and exactly one additive correction c, each printed y allows c between y − b − 0.5 and y − b + 0.5 Hz under conservative closed nearest-integer intervals. The largest lower endpoint and smallest upper endpoint delimit the intersection. If reversed, half the gap is the least symmetric extra slack. Equality at a half-Hz boundary may require incompatible rounding ties. The actual reporting rule is undocumented here. [Train intervals](trains.csv) assume a constant total level, [corrected intervals](corrected.csv) subtract nominal drift relative to 16:06:34.906. In pair rows the constant-level fields are arithmetic diagnostics only, especially for moving or changed-channel pairs. A common level could in principle be estimated more precisely than the reporting step with known baselines and sufficient calibrated replication.

Subtracting readings removes the common correction. With a second unknown shared bias u, replacing c by c + d and u by u − d leaves every predicted value unchanged. This is an identification problem even if rounding disappears. [Synthetic controls](controls.log) recover all 8,192 known common offsets within their intervals. All first-versus-second 3 Hz perturbations are rejected and all common 3 Hz shifts remain feasible. Only 51 randomly shuffled seconds remain feasible. These tests check interval arithmetic under the stated synthetic baselines. They do not estimate final-pair uncertainty.

## Private offline replay

[Initial plan](PLAN.md) at 5da3670. [Extraction notes and sensitivity choices](DETAIL.md) document what was inspected. Two PDF readers agree on all 597 RX rows across 596 distinct timestamps, including the two wrapped requests which originally broke one extractor. Regressions check this and selected rendered entries. The [inputs](INPUTS) remain in their original local directories. Use Python 3.12 with PyMuPDF 1.26.7, NumPy 2.5.5 and a separate PDFPY interpreter with pypdf 6.21.4. Run `PYTHON="$PWD/../../markoperator/src/.reg/bin/python" sh clone.sh`. The clean checkout at fab1656 reproduced all 11 [output hashes](OUTPUTS) and remained clean. No publication or external contact.
