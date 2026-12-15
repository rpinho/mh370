# What happens after the last radio signal?

**The same last aircraft state allowed modeled water contacts 138–168 km apart, depending on the direction of a later turn.** All 105 contacts passing the flight limits fall on visible Deep Tow imagery. All 136 comparison points within or at 1 km of each also have visible imagery. This test supplies no evidence of a gap in that display. A visible pixel cannot certify inspection, sonar quality or absence of debris.

The [39 starting states](starts.csv) come from a deliberately narrow scenario. They require a particular Sumatra light, the R1 weather, one minute on one engine, an adjusted starting fuel allowance, a further two minutes unpowered and a prescribed descent through the two final satellite bursts. They are the [primary examples meeting the tighter radio limits](../poweredjoin/README.md). Each continues from the second burst without changing position, velocity, descent angle or angular rate at the join.

## Five possible continuations

Of 195 [trajectories](flight.csv), 35 of 39 each passed in the straight recovery and in the two 25-degree bank variants. None passed holding the steep path or using the slower recovery. The same 35 states passed for all three successful modes. The [105 passing examples](mapped.csv) reach the water 477–576 seconds after the last signal. All remain airborne at the missed 00:21:06 connection. No observation requires the aircraft to turn, recover or keep flying that long. These are conditional examples, not a probability map.

The [earlier experiment](../terminalfootprint/README.md) with different power history and starting states gave 117–184 km between paired turns. Both studies prescribe post-burst control. Neither models breakup, pilot inputs, or autonomous response to failures. The power history narrows this particular simulated set without selecting a location.

## Verification

Run `sh replay.sh` beside the other private analysis folders using NumPy, pyproj, SciPy and the dependencies of terminalfootprint. The [plan](PLAN.md) fixes all five modes in advance. The test checks the incoming vertical speed, angle and angular rate. It recovered all 4,096 synthetic joins in each mode and rejected the rotated rates. The largest energy discrepancy was 0.016 m of equivalent height. A tighter integrator agreed on every eleventh case (18 checked), with positions at termination differing by at most 0.022 m. The survey comparison samples 72 directions on each circle and 64 random interior points. A filename collision initially broke the refinement script. Its execution and output are now part of the replay.
