# How much do the last two signals depend on receiver warm-up?

**None of the 39 tight trajectories from the earlier screen fits the assumed restart correction at ±13 Hz.** Reopening the full grid instead gives 262 tight matches with a restart correction, versus 39 without it. No trajectory belongs to both tight sets. The models share the same two starting states, weather and radio geometry. Neither identifies what the oscillator did or where the aircraft came down.

## Terminal comparison

The [ATSB log, p. 41](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf#page=41) gives 182 Hz at 00:19:29.416 and −2 Hz at 00:19:37.443 UTC. [Holland, pp. 7–9](https://arxiv.org/pdf/1702.02432#page=7) estimates positive startup offsets for an interruption of power. We require the acknowledgement offset to be 17–130 Hz and the request offset to exceed it by 0–6 Hz, inclusive. This pairs the two historical bounds. A brief outage could produce less drift or none. The historical restarts are sparse and followed much longer outages. These are conditional tests.

| Timing scale and allowed noise in Hz | No drift | Paired restart | Both | Paired with earlier flight acknowledgement amplitude |
|---|---:|---:|---:|---:|
| Original, ±13 | 255 | 912 | 30 | 0 |
| Half, ±6.5 | 39 | 262 | 0 | 0 |
| Original, −28 to +18 | 759 | 1,907 | 312 | 14 |

Of the [7,816 original grid trials](../poweredjoin/README.md), 5,169 passed the flight and timing screens and 3,524 also met the half timing tolerance. The restart column accepts **any** feasible pair per trajectory. It has freedom absent from the zero-drift test. More passing examples cannot favor a restart. Requiring an acknowledgement in the earlier 104.93–120.81 Hz range is a stress test, with no physical basis for transferring that amplitude from the much longer earlier outage. Under the wider noise bounds all 39 earlier tight cases pass with some warm-up. With original tolerances the 30 overlapping cases need not be tight. The [table of overlaps](overlap.csv) and [262 tighter cases with warm-up](profiles.csv) contain the input angles, grid indices and illustrative corrections. These are grid results before further adaptive verification.

The recorded fall is 184 Hz. The paired startup assumption only takes 0–6 Hz off that difference, leaving 178–184 Hz before measurement errors. Allowing each burst independent errors of −28 to +18 Hz expands this to 132–230 Hz. That is a difference in steady predicted frequency, not a direct acceleration. Less is known about the absolute descent rates than one would infer from a fixed correction. Motion, automatic frequency compensation, clock error and different channels can all contribute.

## Earlier flight check

We used [the seven early R-channel reports](raw.txt) directly. The first request sits 10.2–26.3 Hz below the connector’s steady prediction, followed just 7.040 seconds later by an acknowledgement 104.9–120.8 Hz above. None of 71 level paths permits positive monotone warm-up through that request within 7 Hz. Holland flags the first measurement because of low signal and bit errors. Excluding it, the results below use the [earlier ground-based exponential shape](../logonshift/README.md), with amplitude set by the flight acknowledgement.

| Frequency convention | ±5 Hz | ±7 Hz |
|---|---:|---:|
| Original connector approximation | 8 | 67 |
| Replace last two with pressure-route estimates | 53 | 67 |
| Aircraft horizontal velocity used directly in compensation | 55 | 66 |

The first two are the two separate width blocks in the earlier log. Both reproduce within 0.00001 Hz by independent adaptive integration, Hermite ephemeris evaluation and direct velocity projection. The last row changes a convention. The earlier connector projects velocity at the surface, scaled by Earth radius divided by radius plus height. Replacing this with horizontal velocity at flight altitude changes the count sharply. No equipment record here resolves that difference. Extending the fitted exponential backward from an acknowledgement 8.027 seconds after the final request, at the earlier amplitude, would predict 16.8–19.3 Hz extra. That exceeds the assumed historical 0–6 Hz. The exponential shape after acknowledgement cannot simply be applied before it.

## Reproduction

Run `sh replay.sh` beside logonshift, poweredjoin and their dependencies with Python 3.12, NumPy, SciPy and pyproj. The optional first argument sets the MH370 bundle directory, the second the logonshift folder. Run `python3 extract.py PATH_TO_ATSB_PDF` with PyMuPDF to regenerate raw.txt. The raw clock and frequency pairs were extracted from pp. 39–41. The [early](early.txt) and [terminal](final.txt) outputs are checked against [the preregistered comparison](PLAN.md).

Terminal frequencies retain the −38 Hz correction from the previous analysis before adding any warm-up offset. For each row add request_example to f0 and ack_example to f1. Compare measurement minus corrected prediction with the allowed interval. The earlier calculations share source data and parameterizations. The terminal evaluation deliberately reuses the grid’s flight equations. Independently checking paired residual intervals recovers all 4,096 synthetic pairs and rejects all 16,384 impossible or mismatched pairs. A separate construction agrees on 12,288 random interval checks. Fixed directory resolution and an end-to-end replay guard against a missing weather lookup encountered during development.
