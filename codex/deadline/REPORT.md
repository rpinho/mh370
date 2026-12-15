# MH370 | What if the missing message meant impact?

The [ATSB timeline, December 2015, PDF page 14](https://www.atsb.gov.au/sites/default/files/2022-12/AE-2014-054_MH370-Definition%20of%20Underwater%20Search%20Areas_3Dec2015.pdf#page=14) anticipates a connection from the in-flight entertainment system at about 00:21:06 UTC. No connection appeared. All of our long-glide examples still have the aircraft airborne then. If impact prevented the connection, **all those examples fail**.

The report also describes other possibilities, including the entertainment system already being off, loss of power and an interruption to satellite visibility. The absence of this message cannot establish an impact time. The expected connection time is itself approximate.

## A conditional stress test

Suppose impact really did occur before 00:21:06. From the last recorded burst at 00:19:37.443, there would be at most 88.557 seconds. At an illustrative 500 knots of average ground speed, that allows 12.30 nautical miles on a straight path. We searched for the nearest possible starting point to each probe anywhere on the second-burst locus from the [two-burst model](../timing/REPORT.md). This is favorable to reaching each site because it ignores heading, turn cost and vertical motion. The common reference motion starts at 10 km altitude, 473 knots due south. It loses about 587 m between the bursts. To reach sea level by the assumed deadline would require an average descent after the second burst of at least 20,923 feet per minute.

| Probe | Nearest distance, NM | Minimum average speed, knots | At a −1σ timing shift, knots |
|---|---:|---:|---:|
| A | 13.93 | 566 | 416 |
| B | 13.24 | 538 | 388 |
| C | 17.38 | 706 | 556 |
| West | 21.70 | 882 | 732 |
| Southeast | 24.50 | 996 | 1,146 |

A and B exceed that illustrative speed ceiling under the nominal reconstruction. Moving the timing fit by one conditional noise scale reverses the straight-line result for both. Reaching a point could still require a large turn. No conclusion about actual aircraft capability follows. The point estimates do not rule entire areas in or out.

The deadline case uses the earlier paired-burst geometry, independently of the recovered glide examples. In the latter, a well-timed recovery is required and the missing connection would need some explanation other than an early impact. There is no probability assigned to either branch.

Run `python3 bounds.py` here for [135 combinations](minimum.csv) of five probes, three starting heights, three courses and three timing offsets. It imports timing.py from the neighboring directory. The time bound uses receive timestamps directly and ignores small signal travel and scheduling uncertainties.
