# Private vertical consistency check

Run `python audit.py | diff -u results.txt -` in this directory. Tested with Python 3.12.13 and NumPy 2.5.4. The two input archives are copied byte for byte from the requested seeds. Only p is used. No filtering, weights, spatial inference or inference of probabilities. Five-number arrays denote min, 5th percentile, median, 95th percentile and max.

## Observations and inference

[Holland, sections IV, VI and Tables III–VII](https://arxiv.org/pdf/1702.02432#page=9) reports BFOs of 182 and −2 Hz at 00:19:29 and 00:19:37 UTC (A and B). The paper's descent estimates use approximately 1.7 Hz per 100 ft/min, level-flight expectations of 260–280 Hz and error bounds from other flights. The code reconstructs each interval from the author's corrected Hz ranges. A power interruption with warm-up gives 3,900–14,800 and 14,800–25,300 ft/min. The no-drift alternative gives 2,900–6,800 and 13,800–17,600. These are model bounds for groundspeeds up to about 500 kt, conditional on functioning compensation and no unmodeled errors. They are neither vertical-speed readings nor statistical confidence intervals. The [ATSB final search report](https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf#page=110) also discusses these bounds.

Taking matched low or high endpoints, or the illustrative midpoint of the combined ranges, gives about 0.68–0.71 g downward over eight seconds. This is a scenario comparison. Opposite extremes can depend on mutually inconsistent oscillator histories. No extrapolation of a fixed acceleration past B is justified.

## What the rows require

* A steady unpowered glide in still air at the supplied Mach and L/D gives sink = TAS / sqrt(1 + (L/D)^2). In branch 0, 502 of 2,822 intersect A and zero intersect B. Even at L/D 15 the minimum B sink would require about 2,049 kt TAS. A later glide following a transient remains a separate possibility.
* Branch 1 needs 7,549–17,583 ft of descent between its two FLs. This averages 10,065–23,444 ft/min over 45 s, median 17,003. FL × 100 is treated as geometric feet in an ideal standard atmosphere. Unknown actual altitude at A or B is consequential.
* Principal example starts at cruise altitude at A, uses the illustrative pair 8,850 and 19,550 ft/min and linear sink change between A and B, costing 1,893 ft. It then allows 37 s to reach a steady glide at each row's recovery FL, L/D and operating speed limit (2,310–3,007 ft/min). Alternative start B assumes cruise altitude at B and allows 45 s after B. Both are deliberate assumptions. Prior losses of 2,000–6,000 ft and different final sinks are tested independently.

| After B | Start A | Start B |
| --- | ---: | ---: |
| Immediately ease linearly to glide with adjustable duration at up to 1 g net upward, then glide | 35 | 28 |
| Allow delay before easing at up to 1 g, no faster sink than B | 1,453 | 1,777 |
| Allow up to 0.68 g down and 1 g up with sink capped at 30,000 ft/min | 2,883 | 2,907 |
| Same but only 0.5 g up | 1,726 | 2,792 |

These are counts out of 2,907 meeting **vertical kinematics alone**. There is no fitted pullout, control history or proof of aircraft feasibility. In SI units, for elapsed time x over T after B, B sink w, glide sink r, net acceleration magnitudes a up and b down, and cap c, allowable sink is bounded below by max(r, w − ax) and above by min(c, w + bx, r + a(T − x)). Both extrema are attainable for this model and convex mixtures cover all intermediate losses. The code integrates the envelopes exactly. The immediate linear model restricts the maximum to T(w + r)/2. The ideal monotone column allows arbitrarily fast easing. Sharp acceleration changes, no sink below r and no altitude undershoot are modeling choices. Net g is distinct from normal load.

## Independent energy requirement

The [NZ CAA report](https://www.aviation.govt.nz/assets/aircraft/type-acceptance-reports/Boeing_777.pdf#page=7) gives Mach 0.87 and 330 KCAS. Treat these as **operating** limits. Assume constant mass, still air, unpowered flight, ISA, cruise Mach and FL at the beginning of the 45 s, no dip below recovery altitude and conventional subsonic pitot conversion at recovery. The maximum path length is at most 45 times Mach 0.87 times local sound speed at recovery. Conservation of energy then requires a distance-averaged drag / weight of at least

    max(0, height lost + (initial TAS² − maximum final TAS²)/(2g)) / maximum path length.

The lower bound ranges from 0.182 to 0.451 with median 0.334. All 2,907 exceed 2.5/15. This rules out simultaneously keeping L/D ≥ 15 and lift / weight ≤ 2.5 throughout the transition under those assumptions. The latter is an illustrative ceiling, motivated by [14 CFR 25.337](https://www.law.cornell.edu/cfr/text/14/25.337), whose positive design requirement is a minimum. No hard physical limit is inferred. Applying glide L/D throughout a high-drag transient is particularly questionable. With 4,000 ft already lost and initial TAS 200 m/s, only 1,357 exceed that threshold. Overspeed, different weather, or non-glide drag can change the result. The supplied L/D can describe just the subsequent glide.

## Checks and limitations

Three seeds generated 12,288 random endpoint pairs and admissible speed histories. Trapezoidal quadrature of the pointwise bounds agreed with the exact integration to within 0.0061 m. All injections passed and all 12,288 deliberately impossible losses failed. Of 12,288 scrambled losses, 10,118 were admissible by both methods. This high overlap demonstrates why passing the vertical screen alone has little discriminating power. Tests include mixed zero and nonzero downward acceleration limits, a scalar monotone case, sea-level speed conversion, constant-speed energy equality and reconstructed Hz tables. These tests check implementation and expose permissive assumptions. They do not validate a Boeing 777 simulation. Horizontal movement, banking, attitude, aerodynamic polar, fuel state, whether controls were available and real terminal atmosphere remain unmodeled.
