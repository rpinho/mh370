# Which parts of the glide map survive the two final packets?

Private follow-up to [the grid reproduction](../../markgrid/src/README.md). The comparison rejects the **literal immediate transition** to the first modeled glide layer under the bounds below. It cannot exclude a later glide. The recovery model omits a trajectory between the two regimes. That omission makes a large difference to the rank of the leading square.

## Satellite observations

The [packet extract](../../../outputs/mh370/warmref/raw.txt) gives 182 and −2 Hz at 00:19:29.416 and 00:19:37.443 UTC. [Holland §V–VI and Tables III–VII](https://arxiv.org/pdf/1702.02432#page=7) estimated up to 6 Hz of differential startup and a historical noise range spanning 46 Hz. Within those allowances the modeled frequency must drop at least 132 Hz. Even assigning an extra 50 Hz differential error leaves 82 Hz. A common additive bias cancels. These are conditional bounds. Other mode changes or larger differences could invalidate them.

I used the upstream analytical satellite and horizontal compensation model with its own bias. I evaluated its first midpoint layer velocity from the same wind, temperature, 123.5 m/s reference speed, final heading and glide ratio. I advanced the position over 8.027 s at these rates. Across five optimizer runs totaling 14,248 immediate-glide rows, maintaining the glide produces less than 0.08 Hz of absolute change. Switching from the original level cruise state to the glide gives at most 49.79 Hz of drop. Neither fits. These are correlated model rows. The source cruise score omits these two frequencies. Comparing the packets adds a check outside that score.

For the second branch I solved the two Doppler equations for downward speeds, holding the horizontal cruise vector fixed and iterating the second altitude assuming a linear ramp. The no-restart medians are 19.97 and 73.43 m/s in the original run. A shared +74 Hz with 3 Hz extra on the first gives 42.32 and 94.91 m/s. The downward acceleration stays near 0.67 g. Neither pair independently determines the final latitude. See [statistics](stats.csv), [independent packet timing](../../marklasttime/src/README.md) and [independent altitude test](../../markvertical/src/README.md).

## Does the 45-second jump close?

I kept the modeled recovery displacement. In its local tangent plane, subtracting an assumed mean wind from the horizontal ground velocity and combining with mean sink gives a lower bound on maximum airspeed. With a constant wind set to the average of the two levels, the median bound is 266.38 m/s. A 270 m/s ceiling admits 2,142 of 2,907 cases. Using only recovery wind admits 1,821. Adding 15 m/s favorable wind to the mean admits all. No vertical wind was used.

With constant mass, uniform horizontal wind, no thrust, no shear work and flight level converted to geometric meters, the required drag work per unit weight is the height lost plus the decrease in squared airspeed divided by twice gravity. Divide by the maximum path length of 45 times the speed cap to get a lower bound on distance-averaged drag/weight. At 270 m/s the median is 0.445 and the smallest 0.296 using the first layer speed at handover. The reference energy assumes cruise total speed at the first instant, a conservative relaxation of the Doppler calculation that preserves horizontal velocity. The bound ignores the time needed to turn or change speed. This is a necessary screen in a simplified model. It is **not** a trajectory solution or an operating limit.

The timing screen takes the union of five paired frequency cases, with common offsets of 0, 74, 130, −38 and 158 Hz, plus 0, 3, 6, 0 and 6 Hz respectively on the first packet. The last two stress the historical noise and an additional 10 Hz bias. After the second packet I integrated an upper envelope for sink, with downward acceleration capped at g and recovery acceleration capped at g or 1.5 g. This permissive upper limit alone rejects no original rows. It allows transient steepening and does not enforce lift, turn, pointwise speed or minimum height loss. The relaxed energy check lowers initial speed by 10%, raises handover speed by 50 m/s and uses a 285 m/s cap and favorable wind. It is a sensitivity test, with the original spatial endpoints kept fixed even though later evolution would change.

## Map sensitivity

All nonempty glide subsets retain the same pre-search 25% weight, with the original nuisance factors and 3 NM smoothing. This is deliberate conditioning for a stress test. It can magnify a handful of correlated samples. The ceilings below are hypothetical average drag/weight limits and do not describe known aircraft capability. Joint tests combine the mean-wind 270 m/s chord, 1 g recovery time envelope and energy. The immediate-glide-only row is a counterfactual.

| Scenario | Original glide rows retained | Distinct source draws | Old leader rank | Peak displacement |
|---|---:|---:|---:|---:|
| Original | 5,729 | 38 | 1 | 0 km |
| Immediate only | 2,822 | 19 | 365 | 186 km |
| Recovery only | 2,907 | 19 | 1 | 0 km |
| Joint 0.2 | 0 | 0 | undefined | undefined |
| Joint 0.3 | 17 | 1 | 814 | 510 km |
| Joint 0.4 | 537 | 6 | 304 | 114 km |
| Joint 0.5 | 2,142 | 13 | 6 | 114 km |
| Relaxed 0.3 | 1,485 | 7 | 409 | 114 km |

Across the four new runs at 0.4 the original leader ranks 279, 53, 293 and 784. [Counts](counts.csv), [full map scores](scores.csv) and [row diagnostics](records.csv). Do not promote any replacement square. Next fit a continuous trajectory with wind, drag, speed and turn constraints, then regenerate the glide endpoints from those handovers with explicit sampling weights. Accepted underwater navigation remains a separate open issue.

## Replay

Run `sh replay.sh` from a sibling clone with the pinned local data and environment. The checks include 8,192 synthetic injections per packet, sign reversals, zero sinks, random trajectory chords, impossible chords and numerical integration of the acceleration envelope. These test calculations only. They cannot validate the aircraft model. The [plan](PLAN.md) preceded this computation and followed the other workers' summaries.
