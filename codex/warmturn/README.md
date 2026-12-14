# The timing of an assumed turn can reverse the coverage result

![Endpoint shifts on either side of the survey](turns.png)

The [earlier 399 simulations](../hotwater/README.md) all ended on visible sonar imagery. Vary only the hold time in a 25° bank after recovery, keeping the flight through the final satellite transmission unchanged. **50 of the 420 new endpoints fall outside the public imagery.** Of those 50, 37 also fall outside a reconstruction of the earlier search. Of those 37, 29 remain outside both in all 136 samples within or on a one-kilometre circle. None of those counts measures the probability of finding an aircraft.

A left bank held for 10–40 seconds produced all 24 blank cases on that side. A right bank held for 70–110 seconds produced the other 26. At 59, 60 and 61 seconds every case was on imagery. The 0 to 120 second range moved the endpoint by 118–141 km. Even the zero-hold case includes a 12-second roll in and another 12 seconds out.

[Selection](PLAN.md) uses 14 of 133 accepted starting states after already knowing that changing bank duration influenced the [previous model](../terminalfootprint/README.md). Ten of the 14 contributed at least one blank endpoint. The two sets of seven are ordered by height within their speed model. They share weather, starting assumptions, prescribed pullout and a hypothetical radio correction. Turns are unobserved and chosen for sensitivity testing. These points do not establish a location, pilot action, a gap in the actual survey or wreckage.

## Replay

Run `sh run.sh` with Python 3.12, NumPy, SciPy, pyproj and Shapely beside the other MH370 studies. To regenerate the figure, source setup.sh and run `python3 -B plot.py` with Matplotlib. [Every endpoint](mapped.csv) records the source row i in the zero-indexed [start table](../hotwater/starts.csv), duration in seconds, aircraft screens, public-layer flags, and nearby sample counts. The last two Ocean Infinity layers are historical reconstructions. They cannot tell us what a newer mission has surveyed.

All 420 branches reached sea level within the sampled limits. The 28 reference cases reproduced previous endpoints within a centimetre. Reducing the maximum integration step from 4 s to 1 s at both extremes and the reference duration moved the 84 endpoints by at most 2.4 cm with no layer classification changes. The worst energy discrepancy was 0.025 m equivalent or less. The [tests](results.txt) check geographic indexing, synthetic roll profiles and displaced controls. Agreement on these numerical checks does not validate the assumed flight dynamics.
