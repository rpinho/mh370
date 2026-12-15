# How far can we shift one modeled flight?

**Every kilometre sampled over 80 km along the local timing arc passed. At right angles, both 3 km offsets failed.** This says how much precision we can extract from one set of radio measurements under a fixed air-relative path. No underwater observations enter this test.

![Radio fit for displacements along two perpendicular geodesics](width.png)

Starting at sample 13102 we calculated the local direction of greatest timing change, rounded to 138° true. We then moved the assumed endpoint in 1 km steps along two WGS84 geodesics. The perpendicular line runs on bearings 48° and 228°. We integrated backwards to determine earlier positions separately for each endpoint and weather field. Each trial therefore has a different starting position. The test uses the same 275° heading, descent shape, 217 kt speed at the first final burst, 34 s bank hold and 200 s after the last signal in the [selected example](../flight13102/README.md).

The score is the largest absolute discrepancy divided by its tolerance across six measurements, a combined check on the last two timings, two timing conventions and three weather fields. At the center the score was 0.541. Along the line closest to the timing arc the largest was 0.664. Across it the ±2 km scores were 0.852 and 0.875. The ±3 km scores were 1.029 and 1.056. The margins here are small. With either different tolerances or a different path, passes and failures can change. We stopped at 40 km each way. The outer boundary along the arc is unknown.

Of 17 earlier reference samples, 15 passed, including 13102. Sample 11518, sample 12062 and a separate comparison A failed with this particular heading and path. Other trajectories fit A and 12062. These are post-selected examples. No location gets a probability, and no new search area follows from this. The frozen air motion omits adjustments that wind shear would impose on an unpowered aircraft.

## Reproduction

Run `sh replay.sh` in a working copy with the [flight test dependencies](../flight13102/METHODS.md). The local model, wind subset and C++ code match that test byte for byte. Set up Python with matplotlib and run `python3 chart.py` to redraw the chart. Input coordinates are in samples.csv. [Spokes](spokes.csv) and [fixed locations](fixed.csv) have skip=1 for full sampling and 8 for coarse sampling. All four main directions were rerun in full and agree in classification with the coarse pass. The eight compass directions use full sampling at the last pass and first failure where available.

The controls compare 4,096 random forward positions with projected displacements, scramble pairings, inject six bounded errors under each convention, reverse those fields and force one offset past its limit. They check geometry and scoring code. Shared physics errors remain possible. The sample count and unique IDs are checked to prevent counting 12062 twice. [Original plan](PLAN.md)
