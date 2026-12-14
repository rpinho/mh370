# How much can the startup correction change in eight seconds?

**The historical 0–6 Hz decrease is useful as a sensitivity case. The sources do not establish a hard bound on the oscillator alone.** No historical pair in this comparison combines a trusted request with an independently timed short outage under airborne operating conditions. A larger decrease is possible within simple illustrative models. This audit cannot estimate its frequency or demonstrate that it occurred.

## Direct observations

Ground-station UTC and burst frequency offset (BFO) from the [released log](raw/log.pdf), pp. 1, 39 and 41. Each pair goes from R600 request 0x10 to R1200 acknowledgement 0x15. Drop means request minus acknowledgement. The other six acknowledgements lack a paired request in this log. The logged channel identifiers differ between the two events.

| Date in 2014 | Request | Ack | Separation | BFO in Hz | Total drop |
|---|---|---|---:|---:|---:|
| 7 March | 18:25:27.421 | 18:25:34.461 | 7.040 s | 142 to 273 | −131 Hz |
| 8 March | 00:19:29.416 | 00:19:37.443 | 8.027 s | 182 to −2 | 184 Hz |

These are reception log times. Neither difference measures oscillator drift by itself. The previous acknowledgement preceded the final request by 509.488 s. That interval does not measure how long power was lost. The public summary omits individual quality fields present in its example record.

[Ashton et al., The Search for MH370](raw/inmarsat.pdf), §5.3 pp. 15–16, initially retained both requests and recommended discounting the early subsequent measurements, including the final acknowledgement. [Holland, MH370 Burst Frequency Offset Analysis and Implications on Descent Rate at End-of-Flight](raw/holland.pdf), arXiv 1702.02432v3 pp. 5–6, later excluded the first request at 18:25 due to a nonzero bit error rate, unusually low received level and low carrier-to-noise density. The −131 Hz pair is not an oscillator counterexample. The older analysis supplies no independent 6 Hz cap.

## What supports the historical correction

- Holland pp. 5–7, Figs. 7–8 and Table II compare seven log-ons of the same aircraft. An internal multi-unit study [8] is reported to have found repeatability for a given unit and outage and similar behavior across outage durations. Different units differed. The article supplies neither the bench traces nor a derivative bound. Individual serial continuity and initial temperatures are unverified here.
- Outages were inferred from failed interrogations and subsequent aircraft log-ons. Table II assumes power loss throughout, subject to the line-of-sight caveat in footnote 10. The six ground events have lower duration limits of 381, 295, 35, 43, 35 and 228 minutes. Numbers 1 and 6 had some nonzero error rates and were retained. Number 7, airborne, was bracketed at 20–78 min and loses its request on quality grounds. The short records for 1–5 leave some steady levels uncertain, especially 1. Later readings help for 3 and 5.
- Holland assumed closed-loop self-Doppler compensation on the ground without navigation input. In that mode the receive-based correction and the transmit oscillator offset approximately double the thermal contribution. He halved the measured ground BFO changes and centered each series at acknowledgement. Open-loop compensation using navigation data was assigned to both airborne log-ons. The reported 0–6 Hz is from the data behind this adjusted plot, with at most six usable request comparisons. Halving a total change also halves any unremoved channel, tracking, motion and measurement differences. It cannot isolate the thermal component.
- Page 8 and footnote 13 consider about one minute without power under an auxiliary power restart, explicitly allowing less drift after that short interruption. A momentary interruption or another log-on cause was modeled with zero drift. A discrete choice of zero or at least 17 Hz does not cover intermediate nonzero amplitudes. The source does not directly test them.

## Timing check on the largest visible ground change

The six raw ground pair timestamps are unavailable in these files. The Fig. 8 raster has 1,200 by 900 pixels. Taking the top left as origin, x=156 to 931 spans 200 seconds, y=68 to 801 spans +20 to −140 Hz. With zero at row 159.5, the blue X at row about 132 gives about +6 Hz for ground event 2. The descending blue line has a five-pixel width and midpoint x=y+24 over rows 141–151. Extending that straight segment to zero gives **about 7.1 s**. At the overlapping acknowledgement symbols, direct per-event reading is unreliable. The separate event 7 blue plus gives 6.97 s and −130.86 Hz against known 7.040 s and −131 Hz.

Vary the two fitted center coordinates independently by half a pixel and axis anchors by half a pixel, and the inferred event 2 spacing spans 6.50–7.72 s. One pixel of center uncertainty gives 6.17–8.08 s. These are fit sensitivities. They do not establish confidence limits or rule out 8.027 s. At unchanged average slope, 6 Hz over the central estimate would be 6.79 Hz over 8.027 s. This scaling only illustrates the timing issue. Thermal curves need not have constant slopes.

## What changes numerically

Write each BFO as a baseline prediction including motion, plus a thermal offset, plus residual error. A shared additive offset cancels from the difference. If the two residuals can each range over −28 to +18 Hz (Holland pp. 2, 6, 8, empirical extrema of 2,501 accepted in-flight errors after removing an outlier), their difference can range over ±46 Hz absent a dependence constraint. These extrema do not establish an error distribution for a startup pair.

- The 184 Hz observation permits a baseline drop of 138–230 Hz given no thermal change and 132–230 Hz given a 0–6 Hz thermal drop. This is conditional interval arithmetic. The ground sample may already contain some residual noise, so treating it as a pure thermal prior plus independent fresh errors has no empirical calibration here.
- Holland's individual suggested offsets 17–136 Hz and 17–130 Hz give a difference of −113 to +119 Hz if combined freely. This deliberately loose calculation illustrates missing dependence. Such combinations need not correspond to a single restart. A shared 17–130 Hz offset with an extra 0–6 Hz on the request imposes that dependence as a modeling choice.
- An observed halved ground difference of 6 Hz is compatible with a 6 Hz thermal decrease and zero remaining error, or a 10 Hz decrease and −8 Hz of raw differential error. Even the sign needs an assumption about monotonicity or residuals. Smooth monotone examples with request offset 100 Hz and exponential time constants of 60 and 150 s yield drops 12.52 and 5.21 Hz, both within the suggested separate offset ranges. These are mathematical examples without fitted time constants.
- Even six exchangeable continuous draws with no ties would leave a one-in-seven chance of the next value exceeding their maximum by rank symmetry. The actual events are heterogeneous. This is a control, not a probability estimate for the final restart.

To discriminate, obtain the six timestamped raw pairs with receive quality and channel calibration, compensation mode flags and power timing. Most valuable would be repeated tests of the same unit or a characterized equivalent after brief interruptions around one minute, including warm and cold initial conditions, navigation mode, time from power restoration to first burst, and an independent frequency reference sampled through both transmissions. Use paired residuals from matched stable-operation channels to separate error covariance. A hard limit would also need a validated envelope over the relevant thermal and control states.

## Offline replay

The frozen [plan](PLAN.md) precedes source analysis. The three local source PDFs are pinned in SHA256SUMS. In a clean clone run `sh replay.sh` with Python 3.12, pypdf 6.21.4 and Pillow 13.0.0. Set PYTHON to the interpreter path if needed. [Audit output](audit.txt) includes all outage brackets, both log pairs, chart sensitivity and 16,384 seeded cancellation, confounding and rank controls. Assertions and the expected output digest guard replay. No other study results or flight paths enter the computation.
