# Private comparison of 19 image openings with the flight simulations

**None of the four additional regions passes the joint flight screen even with a 10 km continuation and double timing allowances.** That result is conditional on the same ten chart histories, interpolation, oscillator and clock assumptions as [the earlier radio study](../../markradio15/src/README.md). It supplies no evidence of wreckage. The sharp difference from the first 15 regions under relaxed assumptions is useful for deciding which flight tests to prioritize.

| Allowed continuation | Timing limits | Earlier 15 with possible intervals | Additional four |
|---|---|---:|---:|
| 2 km | nominal | 0 | 0 |
| 2 km | doubled | 4 | 0 |
| 10 km | nominal | 15 | 0 |
| 10 km | doubled | 15 | 0 |

[Initial protocol](PLAN.md) froze before seeing the expanded census. [Center results](screen.csv) test 19 primary witnesses with 120 m tolerance, within 60 s of the chart reference, both timing calibrations, common rotation and either handedness, separately under two satellite approximations. Zero intervals survived at nominal 2 km with either satellite. Of the 19 centers, 15 were over 2 km beyond four estimated 2018 and 2025–26 boundaries, and 11 over 5 km. Proximity to these maps is a proxy only. The four extra witnesses are 66.18, 66.97, 54.91 and −23.06 km from the nominal first arc. Only the last one, C4, survives the alternate DHJ convention. The large enclosure present only under the alternate rule was outside this primary test.

[Extension](EXTENSION.md) and [table](allcenters.csv). We extended the allowed translation by a WGS84 upper bound on the distance from each witness to every possible 120 m disk center in its component. The bound uses the entire bounding box of retained coarse blocks. It does not extend to every point near a gap edge. The two ephemeris calculations agree on the table. The surviving intervals are all case 4. Four locations 383, 384, 438 and 439 could not be rejected with doubled timing tolerance at 2 km. These are the earlier 723, 725, 931 and 935. The interval tests deliberately overapproximate reachability. Survivors do not establish a feasible flight.

The fixed phase and height conventions matter. See the [integer height sensitivity](../../markheight15/src/README.md), [smoothness check](../../markjerk15/src/README.md) and [possible trajectory extension](../../markvelocity15/src/README.md). The 2 km and 10 km allowances are tests of sensitivity. No absolute physical cap is implied. Results reuse existing coverage traces and the simulation archive. See [input provenance](../../markradio15/src/README.md) and [census](../../markwide/src/README.md).

Run sh replay.sh in a sibling clone. At 73bd424 a local clone reproduced the four saved output hashes and all input comparisons. Both satellite models preserved 4,096 injected measurement cases and rejected 8,157 and 8,160 of 8,192 shuffled individual frequencies respectively. These are computational tests without calibrated aircraft detection probabilities.
