# Paired gaps in four survey rasters

**A shared survey or image-processing pattern is plausible, especially at 205/206 and 931/935.** Two missing strips about 800 m apart have similar shapes, nearly parallel edges and a substantial band of recorded GP values between them. A simple outage wiping out the entire width of an otherwise uncovered pass would erase this middle band too. Bilateral omissions on one pass, overlap from other passes and systematic masking are all compatible with a mosaic. Identifying a particular pass requires line-level records. The results do not establish which seabed was effectively searched.

![GP footprints, north up](profiles.svg)

The figure is a contour rendering of the GP presence mask. Gaps smaller than plot resolution may disappear. Orange marks paired component centroids and their midpoint. The dashed line is estimated from surrounding image texture. All three measurements under each panel use that direction. A centered gap is a location with no surviving pixel under the stated rules, irrespective of cause.

## Frozen comparison

The 15 positive points are fixed inputs. Four pairs are mutual nearest neighbors within 1.5 km. All eight points have a missing component in the union of the four layers. In the table, separation joins the two area centroids. The proposed pass axis is perpendicular to that join, measured clockwise from north modulo 180°. The gap is the distance between opposing edges at matched along-axis sections. The range covers the 5th through 95th percentiles of those sections. Scores measure area overlap on a 0–1 scale after centering the components.

| Pair | Separation m | Axis | Median gap m (range) | Reflected Dice | Translated Dice |
|---|---:|---:|---:|---:|---:|
| 205/206 | 834 | 43.84° | 430 (423–437) | .978 | .976 |
| 671/674 | 827 | 46.55° | 441 (336–480) | .763 | .786 |
| 723/725 | 803 | 42.81° | 413 (365–425) | .883 | .900 |
| 931/935 | 780 | 42.95° | 321 (314–332) | .955 | .963 |

The first three pairs have component areas of 0.090–0.131 km² each. The last pair is larger, 0.399 and 0.428 km². Their long dimensions run nearly along the proposed pass, whereas the first three pairs are predominantly longer across it. The two components in 671/674 have a 0.768 area ratio and the weakest bilateral agreement. At 4 km the nearest-neighbor rule also admits 600/603 and 1606/1670. The former has a 0.128 area ratio and .179 reflected Dice. The latter reaches the edge of the primary window and is excluded from pair statistics. Enlarged windows recover full shapes for the two initially clipped components, 431 and 1606. Their respective estimated spans are 7.17 × 1.24 km and 4.13 × 2.81 km. See shape.csv and expanded.csv for the individual results.

The four mean-centered reflected scores average .895. Zero of 8,192 independent rotation combinations equaled or exceeded this mean, and only the original pairing out of 24 second-member permutations attained it. The latter test also rewards matching sizes and axis alignment. The axial resultant of the four joins was .99862, exceeded once in 8,192 isotropic trials. These are descriptive contrasts. The initial coordinates already showed the likely doublets, survey lines can share a direction, and the centers were selected for large gaps. A comparison with uniformly random directions is weak evidence for a unique cause.

**The apparent mirror is not specific.** Simple translation averages .906 and wins in three of four pairs. In a separate counterexample, 4,096 translated rectangles with a one-sided notch give median reflected Dice .876 and translated Dice 1.000. The real pattern supports parallel, similarly sized omissions. The mirror comparison does not distinguish port and starboard loss from other registered shapes.

## Additional diagnostics after freezing the main output

For each pair I sampled WGS84 geodesic profiles every 5 m using the centroid bisector. Where both centroids' cross positions are missing within ±600 m along this direction, GP values survive exactly on the midline in 64/64, 47/49, 58/58 and 180/180 rows, respectively. The uninterrupted recorded band through the middle has median widths of 425, 420, 410 and 320 m. This independently checks the matched-edge estimate, which can overlook internal interruptions. In the central ±100 m square, the GP layer contributes 97.26–100% presence and the other three layers 0%. In corresponding squares on both sides, all layers are absent. This distinction survives using GP alone. See material.csv and bridge.csv.

Using the centroid join to define a pass forces centroid alignment by construction. Two direction estimates test sensitivity.

| Pair | GP contour angle | Along offset m | Texture angle | Along offset m | Common length m | Common / union |
|---|---:|---:|---:|---:|---:|---:|
| 205/206 | 43.77° | −1 | 45.71° | 27 | 290 | .841 |
| 671/674 | 47.09° | 8 | 54.11° | 109 | 135 | .346 |
| 723/725 | 44.52° | 24 | 54.18° | 158 | 155 | .323 |
| 931/935 | 44.57° | 22 | 46.56° | 49 | 850 | .890 |

The last two columns use contiguous missing runs through the GP centroids along the texture estimate. In these runs, every simultaneous missing row has a recorded midpoint. Mean common / union is .600. Only 5 of 8,192 uniform relative-lag trials preserving cross distance and the 1.5 km ceiling score as high. This exploratory comparison does not simulate the selection of sites or correlated mapping artifacts. The contour angles use the length-weighted fourth angular moment of simplified edges, which treats perpendiculars equally and selects the NE–SW axis. Along that direction, full projected spans overlap by 85–99%. The texture angle uses the weakest gradient direction in a locally filtered image outside the central 500 m. Terrain and image processing may influence the angle. Neither estimator observes actual navigation. See edges.csv, aligned.csv and direction.txt.

## Audit and limitations

Plan commit 9662f65 preceded measurements. Commit d8995a6 froze the primary raster analysis. No markpair15 results or catalog interpretations were read. I had previously analyzed vessel timestamps in a separate task. This limits personal blinding. The current scripts use only the five hashed raw inputs and local outputs, with no timing information. No external publication or outreach.

Native samples use their containing pixel and exclude zero and 256. Zero is an analytic assumption where metadata lack a missing-value code. Treating zero inside DHJ as valid leaves all four results unchanged. The main analysis uses a 5 m local east/north grid in 4 km squares with a linear WGS84 scale at the center. Fine 2.5 m resampling shifts pair separation by at most 1.71 m and reflected Dice by under .005. It adds no native resolution. Eight-connectivity changes the shape of 671/674 most, even yielding a negative gap between full projections from a thin extension, while its median matched separation stays 439 m. Area estimates describe raster samples and can differ from exact footprint calculations.

Before reading the sites the pipeline recovered all 4,096 planted reflected shapes. Three of 4,096 unrelated shapes and zero wrong-axis examples exceeded .95. Tests include clipped and diagonal connections, gap formulas and 180 stripe angles. These synthetic mirror tests use a grid-aligned reflection and do not calibrate natural-image probabilities. Raster clipping and direction uncertainty matter more than synthetic precision.

Run sh clone.sh with PYTHON set to an absolute Python 3.12 interpreter with requirements.txt available. The fresh local clone links the existing private cache directories, checks input hashes, reruns controls and measurements, verifies all output hashes and requires a clean checkout. The two diagnostic scripts are extra.py and direction.py with edges.py and figure.py for the contour check and plot.
