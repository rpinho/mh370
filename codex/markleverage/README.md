# Which 2018 survey records could change the regional ranking?

**Start with the disputed portion of a 22 NM square centered at 34.26257°S, 93.98211°E.** Use feature `full_common` in [queries.geojson](queries.geojson), which clips the window to the 2018 outline-only disagreement. The window runs from s=60 to 82 and d=−4 to 18 NM in the source arc frame. The 1,593 km² disputed subset is the smallest moving-square case that can favor north across all five full-transport designs at 25% RAT and 25% short B, even under the most unfavorable remaining dispute signs. The square is selected on a 2 NM grid. It is a **records-review area**, with no implication that the aircraft is there.

The decisive records would be Seabed Constructor Site 1 AUV dive navigation, sonar acquisition on/off times and accepted swaths from the 2018 campaign. Check the swath footprints, gaps, rejected lines and reacquisitions against older survey coverage. Vessel transit or a site outline alone cannot establish that a separate sonar pass was acquired or how much additional detection it provided. No such records were requested or obtained. The published chart supports the traced gap inside this window.

## What drives the change

The primary case is the 150 paired RAT draws, bank signs weighted equally, 25% RAT in A, 25% short B, all transport factors, with terrain and older and later coverage held fixed. The same 100 km disks are centered near 34.192°S 94.011°E and 32.639°S 97.348°E. Using the traced strip, the normalized north-minus-south mass is **−1.610 percentage points**. Replacing it with the filled outline gives **+12.676 points**.

| Disagreement | Approximate km² | Contribution to change, pp |
|---|---:|---:|
| South, outline only | 8,705 | +14.535 |
| South, trace only | 27 | −0.005 |
| North, outline only | 129 | −0.061 |
| North, trace only | 62 | +0.012 |
| Outside, outline only | 17,365 | −0.200 |
| Outside, trace only | 3,555 | +0.005 |

The outside changes affect normalization only. The decomposition is exact with the strip as the reference. For each signed change in remaining mass dz, use dz × (disk code − initial gap) / final remaining mass. Disk codes are +1 north, −1 south, zero elsewhere. The full change is +14.286 points. The southern outline-only samples with older mosaic imagery and no recent-fix flag alone contribute +13.988 points. Switching all disputes without another coverage flag still leaves south ahead by 1.419 points. A flag is a model input and does not certify independent detection.

## Minimum reversals in the primary case

[Plan](PLAN.md) was frozen before the leverage calculations at f2c5efd. Each of 217,526 differing quadrature samples carries a nominal (0.2 × 1.852)² km². Of those, 65,041 fall within the disks. The arbitrary-sample figure is a favorable mathematical bound at the model sampling scale. It is much finer than the underlying chart.

| Permitted change | Strip to north | Outline to south |
|---|---:|---:|
| Arbitrary samples | 2,695 / 370 km² | 37,612 / 5,160 km² |
| Share of all differing samples | 1.24% | 17.29% |
| Whole 2 NM cells | 45 / 617 km² | 397 / 5,445 km² |
| Whole fixed 10 NM blocks | 3 / 1,029 km² | 22 / 6,322 km² |
| Smallest moving square | 16 NM / 878 km² | 88 NM / 7,196 km² |
| Square sufficient with unfavorable remainder | 16 NM / 878 km² | 90 NM / 7,367 km² |

Areas count the disputed subset switched. The grouped tests minimize unit count and the square tests minimize side on the original grid, rather than optimizing disputed area within tied solutions. [Windows](windows.csv) includes WGS84 areas of the entire footprints. Uniformly interpolating all disagreements from strip toward outline reaches a tie at 13.878% of the way. That fraction measures detection weight, not geographic area.

The gap sign is the sign of its unnormalized numerator, since the denominator stays positive. Sorting helpful increments and summing the largest k maximizes gain over every k-unit subset. [Minimum](minimum.csv) verifies that k−1 is insufficient. Opposing contributions within a whole cell or block are included before sorting. For moving squares the script searches all positions for each smaller side. For a guaranteed sign it charges all unfavorable changes everywhere, then credits favorable changes in the proposed window. The adverse gaps are examples achieving the adverse **numerator**, with neutral outside-disk choices unchanged. Their sign is guaranteed under all remaining choices. Their normalized magnitude need not be minimal.

The most helpful three 10 NM blocks are (43,8), (42,8), (45,8). The first two together supply 93.6% of the required change. Only 38 of 43,569 placements at side 16 NM suffice for a favorable flip. A fixed 16 NM window at 34.26254°S 93.95363°E increases the gap to +0.188 points. Its 6,400 samples are all outline-only, 6,398 have an older-image flag and none has the recent flag. It needs more than 89.7% of its modeled incremental detection weight if all else stays as traced.

## Stability and source check

* The fixed 16 NM window flips 5 of 27 scenario rows with opposite endpoint rankings in the 108-row original grid. With positive banks only it leaves the gap at −0.804 points, with negative banks +1.020, with barnacle weighting omitted −1.392, and in the crossed and local designs −0.194 and −0.164. Without transport, both masks already favor north at the default mix.
* A further exploratory search asks for a common square at the default mixes. The 22 NM result above spans the both-sign, positive, negative, crossed and local designs. Including the same five without barnacle weighting requires a 32 NM square (`broad_common`), with 2,318 km² disputed. Each result assumes the outlined portion really earns the modeled additional 2018 detection. A negative finding inside the small window alone cannot settle the reverse direction.
* A 4,096-repeat bootstrap resamples the 150 matched inputs and keeps each selected window fixed. The switched 16 NM gap interval is [−0.140,+0.539] points. For 22 NM it is [+0.801,+1.442]. These intervals cover Monte Carlo variability only, excluding selection and mask uncertainty.
* The [original local chart](../../marknewcoverage/src/u18.pdf), Malaysian Operational Search Update 18, page 2, Diagram 2, Site 1, is the source for the pixel check. The 445 × 447 native JPEG is PDF image 30. Eight graticule intersections give 302 m fit RMS and 480 m leave-one-out RMS. Coordinates use a zero-based upper-left origin. The 16 NM witness lies near (247,214), enclosed by x=230–265, y=197–230. None of 546 centers falls within RGB distance 40 of the green reference. This holds after ±3 pixel shifts in either axis. In the 22 NM square the disputed polygon has 0 of 992 centers matching the shading. The 32 NM square has 0 of 1,446 inside its disputed polygon. The source chart and trace share data, so this is a transcription check.
* An exploratory [chart screen](chart_bounds.csv) treats southern outline-only samples as uncovered in 2018 when their nearest pixel is farther than three pixels in square distance from any matching shade. Even assigning every other disagreement against south leaves the sign southern across RGB tolerances 20, 40 and 60. At four pixels the guarantee fails for tolerances 40 and 60. A chart cannot rule out unmapped operations, small holes or rendering differences.

## Reproduction

[WGS84 review footprints](witnesses.geojson), [clipped queries](queries.geojson), [ranked blocks](blocks.csv), [disputed-only pixel counts](query_pixels.csv), [sensitivity](sensitivity.csv), [bootstrap](bootstrap.csv), [decomposition](decomposition.csv) and [common windows](common.csv) are local. In decomposition, rows marked any already include all other-coverage subgroups. The trace source is the local oi-2018-coverage-traced layer, credited there to Government of Malaysia publications and marked CC BY 4.0.

Run the checkout two levels under the shared work folder. The original flaphold environment runs the numerical model. For the PDF checks use `uv venv .chart --python 3.12` and `uv pip install --python .chart/bin/python -r chart-requirements.txt`. Run `sh run.sh`, `shasum -a 256 -c OUTPUTS.sha256` and `git diff --exit-code`. The script pins the input hashes, checks disagreements directly against both polygon sources, matches pre-existing regional masses, and tests 4,096 exhaustive toy problems, 4,096 known placements and shifted and inverted controls. No external data service is queried.
