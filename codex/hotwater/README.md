# Changing the oscillator model changes the accepted descents

The [paired restart correction](../warmref/README.md) replaces all 39 of the earlier tight trajectories with 262 different ones. Yet every one of the 399 modeled water contacts in the new study lies within 1.87 km of at least one of the [105 earlier contacts](../powerwater/README.md). For a given descent, changing the later turn direction moves the endpoint between 142 and 164 km. The assumed controls after the satellite messages dominate this comparison.

**This is a comparison of two sets of simulations.** Both use the same two initial states, weather and maneuver choices. Distances are to the nearest member of the other set, without matching trajectories. Repeated close points do not establish a likely impact region.

## Radio and motion

All 262 [screened examples](profiles.csv) passed adaptive re-integration with an allowed offset pair. We kept the earlier frequency calculation and added between 17 and 130 Hz at acknowledgement, with the preceding request 0–6 Hz higher. For each [trajectory](checked.csv) we recomputed its interval allowing ±6.5 Hz of error. The interval can differ by trajectory. At a common 17 Hz value 58 examples pass. At 50 Hz 27 pass. At 80 Hz none passes. The fixed correction carried over from the earlier model is separate from this adjustment.

Of the 262 states, 133 met the flight checks through the water under all three of the original straight recovery, left and right bank continuations. No steep or slow-recovery case passed. The other 129 states had no passing example among these five choices. Only two of the 133 admit a 50 Hz offset, none admits 60 Hz. This is sensitive to the speed limits and the assumed post-burst motion. The largest discrepancy between the initial and refined two-burst calculations was 0.012 Hz. The height-equivalent energy residual stayed below 0.01 m before and 0.022 m after the last burst.

All 399 [modeled contacts](mapped.csv) and all 136 samples around each have visible overview imagery. Their times range from 487 to 564 seconds after the second burst. The [full comparison](results.txt) includes nearest distances by maneuver. These are illustrative paths through an assumed Sumatra starting point. No aircraft contact is identified.

Run `sh replay.sh` next to the other private studies. The [plan](PLAN.md) fixes the earlier selection. The integrated motion uses the adaptive equations of [poweredjoin](../poweredjoin/README.md) and the five [terminal controls](../terminalfootprint/README.md). The numerical tests share model assumptions. The counts cannot measure probabilities. [All flights](flight.csv)
